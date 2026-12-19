"""Cleans whatever dataset Adaption exports into chat-format JSONL for training and release.

Accepts .jsonl or .csv with ANY of these shapes:
  {"messages": [...system/user/assistant...]}
  {"message"/"input"/"prompt"/"text": ..., "ideal_response"/"output"/"response"/"completion": ...}
Then:
  - drops rows whose answer breaks the VERDICT/TYPE format or uses an unknown label
  - drops rows whose message appears in the held-out test set (no leakage)
  - drops exact duplicates
  - writes data/train.jsonl and data/val.jsonl (95/5 split) and prints stats

Usage: python train/prepare_dataset.py data/adaption_dataset.jsonl [more files ...] [--add-seeds]
"""
import argparse, csv, json, pathlib, random, sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scamshield_common import SYSTEM_PROMPT, parse, detect_lang  # noqa: E402

IN_KEYS = ["message", "input", "prompt", "text", "user", "question"]
OUT_KEYS = ["ideal_response", "output", "response", "completion", "assistant", "answer"]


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

    seen, keep, drop = set(), [], Counter()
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
            if u in gold:
                drop["in held-out test set"] += 1; continue
            if u in seen:
                drop["duplicate"] += 1; continue
            seen.add(u)
            keep.append({"messages": [{"role": "system", "content": SYSTEM_PROMPT},
                                      {"role": "user", "content": u},
                                      {"role": "assistant", "content": ans}],
                         "type": p["type"], "lang": detect_lang(ans)})

    random.seed(42); random.shuffle(keep)
    nval = max(1, int(len(keep) * a.val_frac))
    for name, part in (("val", keep[:nval]), ("train", keep[nval:])):
        with (ROOT / f"data/{name}.jsonl").open("w", encoding="utf-8") as f:
            for r in part:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"kept {len(keep)} rows -> data/train.jsonl ({len(keep) - nval}) + data/val.jsonl ({nval})")
    print("dropped:", dict(drop))
    print("labels:", dict(Counter(r["type"] for r in keep)))
    print("languages:", dict(Counter(r["lang"] for r in keep)))


if __name__ == "__main__":
    main()
