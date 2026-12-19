"""ScamShield evaluation: base model vs. fine-tuned model on the held-out gold set.

Answer sources (pick one per run):
  --hf MODEL_ID_OR_PATH         run a Hugging Face model on your GPU (pip install -r requirements.txt)
  --api BASE_URL --model NAME   any OpenAI-compatible endpoint (API key in env OPENAI_API_KEY)
  --answers FILE.jsonl          answers collected by hand, one {"id":..., "answer":...} per line
                                (e.g. copied from the Adaption playground)

Run both, then build the report:
  python eval/evaluate.py --label baseline  --hf Qwen/Qwen2.5-1.5B-Instruct
  python eval/evaluate.py --label finetuned --hf ./outputs/scamshield-merged
  python eval/report.py --order baseline finetuned

Metrics (all on 64 held-out messages, 8 languages)
  format_ok        reply follows the VERDICT/TYPE/RED FLAGS/WHAT TO DO format
  verdict_acc      SCAM vs SAFE correct
  scam_recall      share of scams caught
  false_alarm      share of genuine messages wrongly flagged as SCAM (lower is better)
  type_acc         exact scam type correct (scams only)
  lang_ok          explanation written in the message's language
  pass             verdict correct AND (type correct for scams) AND language correct  <- headline
"""
import argparse, json, os, pathlib, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scamshield_common import SYSTEM_PROMPT, parse, detect_lang, load_model, chat_template  # noqa: E402

GOLD = ROOT / "eval" / "gold_eval.jsonl"
RESULTS = ROOT / "results"


def score(item: dict, answer: str) -> dict:
    p = parse(answer)
    verdict_ok = p["verdict"] == item["verdict"]
    type_ok = (p["type"] == item["type"]) if item["verdict"] == "SCAM" else (p["type"] in ("none", None))
    lang = detect_lang(answer)
    lang_ok = lang == item["lang"]
    return {"pred_verdict": p["verdict"], "pred_type": p["type"], "format_ok": p["verdict"] is not None and p["type"] is not None,
            "verdict_ok": verdict_ok, "type_ok": type_ok, "detected_lang": lang, "lang_ok": lang_ok,
            "pass": verdict_ok and type_ok and lang_ok}


def hf_backend(model_id: str, max_new_tokens: int, load_4bit: bool, load_8bit: bool = False):
    try:
        import torch
    except ImportError:
        sys.exit("Install first: pip install -r requirements.txt")
    kw = {"dtype": "auto", "device_map": "auto"}
    if load_8bit:
        from transformers import BitsAndBytesConfig
        kw["quantization_config"] = BitsAndBytesConfig(load_in_8bit=True)
    elif load_4bit:
        from transformers import BitsAndBytesConfig
        kw["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.float16)
    model, tok = load_model(model_id, **kw)
    model.eval()

    def ask(msg: str) -> str:
        chat = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": msg}]
        enc = chat_template(tok, chat, return_tensors="pt", return_dict=True).to(model.device)
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False,
                                 pad_token_id=tok.pad_token_id or tok.eos_token_id)
        return tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    return ask


def api_backend(base_url: str, model: str, max_new_tokens: int):
    import urllib.request
    key = os.environ.get("OPENAI_API_KEY", "")

    def ask(msg: str) -> str:
        body = json.dumps({"model": model, "temperature": 0, "max_tokens": max_new_tokens,
                           "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                                        {"role": "user", "content": msg}]}).encode()
        req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=body,
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    return json.load(r)["choices"][0]["message"]["content"].strip()
            except Exception as e:
                if attempt == 2:
                    return f"[ERROR] {e}"
                time.sleep(3)
    return ask


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--hf"); src.add_argument("--api"); src.add_argument("--answers")
    ap.add_argument("--model")
    ap.add_argument("--max-new-tokens", type=int, default=256)
    q = ap.add_mutually_exclusive_group()
    q.add_argument("--load-4bit", action="store_true", help="for GPUs with little VRAM")
    q.add_argument("--load-8bit", action="store_true", help="8-bit weights: closer to bf16 than 4-bit, needs ~2x the VRAM")
    a = ap.parse_args()

    gold = [json.loads(l) for l in GOLD.read_text(encoding="utf-8").splitlines() if l.strip()]
    given = None
    if a.answers:
        given = {}
        for l in pathlib.Path(a.answers).read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l); given[r["id"]] = r["answer"]
    elif a.hf:
        ask = hf_backend(a.hf, a.max_new_tokens, a.load_4bit, a.load_8bit)
    else:
        ask = api_backend(a.api, a.model, a.max_new_tokens)

    RESULTS.mkdir(exist_ok=True)
    rows = []
    for i, item in enumerate(gold, 1):
        ans = given.get(item["id"], "") if given is not None else ask(item["message"])
        s = score(item, ans)
        rows.append({**item, "answer": ans, **s})
        print(f"[{i:>2}/{len(gold)}] {item['id']:<7} gold={item['verdict']}/{item['type']:<20} "
              f"pred={s['pred_verdict']}/{s['pred_type']}  {'PASS' if s['pass'] else 'fail'}", flush=True)

    out = RESULTS / f"{a.label}.jsonl"
    with out.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    n = len(rows)
    print(f"\n{a.label}: pass {sum(r['pass'] for r in rows)}/{n} ({100 * sum(r['pass'] for r in rows) / n:.1f}%) -> {out}")


if __name__ == "__main__":
    main()
