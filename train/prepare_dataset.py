"""Cleans whatever dataset Adaption exports into chat-format JSONL for training and release.

Accepts .jsonl or .csv with ANY of these shapes:
  {"messages": [...system/user/assistant...]}
  {"message"/"input"/"prompt"/"text": ..., "ideal_response"/"output"/"response"/"completion": ...}
  Adaption exports: enhanced_prompt / enhanced_completion are used first when present.
Then:
  - drops rows whose answer breaks the VERDICT/TYPE format or uses an unknown label
  - drops rows whose message appears in the held-out test set (no leakage)
  - drops rows whose explanation is clearly in a different language than the message
    (e.g. an English message with Spanish bullet points, from the localize step)
  - drops exact duplicates
  - writes data/train.jsonl and data/val.jsonl (95/5 split) and prints stats

Usage: python train/prepare_dataset.py data/adaption_dataset.jsonl [more files ...] [--add-seeds]
  e.g. python train/prepare_dataset.py data/adaption_dataset.jsonl data/adaption_localized_fixed.jsonl --add-seeds
Prints label, language and SAFE/SCAM balance for the combined data, and rows kept per input file.
"""
import argparse, csv, json, pathlib, random, re, sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scamshield_common import SYSTEM_PROMPT, parse, detect_lang, bullets_text, STOP, HI, MR  # noqa: E402

IN_KEYS = ["enhanced_prompt", "message", "input", "prompt", "text", "user", "question"]
OUT_KEYS = ["enhanced_completion", "ideal_response", "output", "response", "completion", "assistant", "answer"]


def rows_from(path: pathlib.Path):
    if path.suffix == ".csv":
        with path.open(encoding="utf-8") as f:
            yield from csv.DictReader(f)
    else:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                yield json.loads(line)


def to_pair(r: dict):
    if "messages" in r:
        u = next((m["content"] for m in r["messages"] if m["role"] == "user"), None)
        a = next((m["content"] for m in r["messages"] if m["role"] == "assistant"), None)
        return u, a
    lower = {k.lower(): v for k, v in r.items()}
    u = next((lower[k] for k in IN_KEYS if lower.get(k)), None)
    a = next((lower[k] for k in OUT_KEYS if lower.get(k)), None)
    return u, a


DEVANAGARI = {"hi", "mr"}


def lang_scores(text: str) -> dict:
    """Per-language evidence counts, the same signals detect_lang() uses."""
    t = bullets_text(text)
    words = " " + re.sub(r"[^a-zà-ÿ]+", " ", t.lower()) + " "
    s = {lg: sum(words.count(f" {w} ") for w in sw.split()) for lg, sw in STOP.items()}
    s["hi"] = sum(t.count(m) for m in HI)
    s["mr"] = sum(t.count(m) for m in MR)
    return s


def lang_mismatch(message: str, answer: str) -> bool:
    """True only when the explanation is CLEARLY in another language than the message.

    detect_lang is less reliable on short messages (pt/fr SMS sometimes read as es), so a plain
    inequality would drop good rows. Drop when the scripts differ (Devanagari vs Latin), or when the
    message's language wins clearly (>= 3 hits and more than twice the answer language's score).
    Unknown languages (bn, ta, te, gu, ar, ...) are kept."""
    lm, la = detect_lang(message), detect_lang(answer)
    if "unknown" in (lm, la) or lm == la:
        return False
    if (lm in DEVANAGARI) != (la in DEVANAGARI):
        return True
    s = lang_scores(message)
    return s[lm] >= 3 and s[lm] > 2 * s[la]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--add-seeds", action="store_true")
    ap.add_argument("--val-frac", type=float, default=0.05)
    a = ap.parse_args()

    gold = {json.loads(l)["message"].strip() for l in (ROOT / "eval/gold_eval.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    files = [pathlib.Path(f) for f in a.files]
    if a.add_seeds:
        files.append(ROOT / "data/seed_examples.jsonl")

    seen, keep, drop, per_file = set(), [], Counter(), Counter()
    for fp in files:
        for r in rows_from(fp):
            u, ans = to_pair(r)
            if not u or not ans:
                drop["missing fields"] += 1; continue
            u, ans = u.strip(), ans.strip()
            p = parse(ans)
            if p["verdict"] is None or p["type"] is None:
                drop["bad format/label"] += 1; continue
            if (p["verdict"] == "SAFE") != (p["type"] == "none"):
                drop["verdict/type conflict"] += 1; continue
            if lang_mismatch(u, ans):
                drop["language mismatch"] += 1; continue
            if u in gold:
                drop["in held-out test set"] += 1; continue
            if u in seen:
                drop["duplicate"] += 1; continue
            seen.add(u); per_file[fp.name] += 1
            code = (r.get("target_language_code") or r.get("lang") or "").split("-")[0]
            lang = code if code and code != "original" else detect_lang(ans)  # detect_lang can't tell bn/ar
            keep.append({"messages": [{"role": "system", "content": SYSTEM_PROMPT},
                                      {"role": "user", "content": u},
                                      {"role": "assistant", "content": ans}],
                         "type": p["type"], "lang": lang})

    random.seed(42); random.shuffle(keep)
    nval = max(1, int(len(keep) * a.val_frac))
    for name, part in (("val", keep[:nval]), ("train", keep[nval:])):
        with (ROOT / f"data/{name}.jsonl").open("w", encoding="utf-8") as f:
            for r in part:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"kept {len(keep)} rows -> data/train.jsonl ({len(keep) - nval}) + data/val.jsonl ({nval})")
    print("kept per file:", dict(per_file))
    print("dropped:", dict(drop))
    report(keep)


def report(rows):
    n = len(rows)
    safe = sum(r["type"] == "none" for r in rows)
    print(f"\nSAFE/SCAM balance: SAFE {safe} ({100 * safe / max(1, n):.0f}%)  SCAM {n - safe} ({100 * (n - safe) / max(1, n):.0f}%)"
          "   (recipe target: about 40% SAFE)")
    print("\nlabels:")
    for lab, c in Counter(r["type"] for r in rows).most_common():
        flag = "   <- under 50 rows" if c < 50 else ""
        print(f"  {lab:<22} {c:>5}  {100 * c / n:>4.1f}%{flag}")
    print("\nlanguages:            rows   SAFE   SCAM")
    by = {}
    for r in rows:
        by.setdefault(r["lang"], Counter())[r["type"] == "none"] += 1
    for lang, c in sorted(by.items(), key=lambda kv: -sum(kv[1].values())):
        print(f"  {lang:<18} {sum(c.values()):>6} {c[True]:>6} {c[False]:>6}")


if __name__ == "__main__":
    main()
