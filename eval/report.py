"""Builds results/RESULTS.md and results/chart.png from results/<label>.jsonl.
Usage: python eval/report.py --order baseline finetuned
Paste RESULTS.md into the model card (release/MODEL_CARD.md) and use chart.png in your post."""
import argparse, json, pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
LANGS = {"en": "English", "hi": "Hindi", "mr": "Marathi", "es": "Spanish", "pt": "Portuguese",
         "fr": "French", "id": "Indonesian", "sw": "Swahili"}


def load(label):
    return [json.loads(l) for l in (RES / f"{label}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]


def pct(rows, key):
    return 100.0 * sum(bool(r[key]) for r in rows) / max(1, len(rows))


def metrics(rows):
    scams = [r for r in rows if r["verdict"] == "SCAM"]
    safe = [r for r in rows if r["verdict"] == "SAFE"]
    return {
        "Overall pass rate": pct(rows, "pass"),
        "Verdict accuracy (SCAM vs SAFE)": pct(rows, "verdict_ok"),
        "Scam recall (scams caught)": 100.0 * sum(r["pred_verdict"] == "SCAM" for r in scams) / max(1, len(scams)),
        "False-alarm rate (lower is better)": 100.0 * sum(r["pred_verdict"] == "SCAM" for r in safe) / max(1, len(safe)),
        "Scam-type accuracy": pct(scams, "type_ok"),
        "Replies in user's language": pct(rows, "lang_ok"),
        "Follows output format": pct(rows, "format_ok"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--order", nargs="*")
    a = ap.parse_args()
    labels = a.order or sorted(f.stem for f in RES.glob("*.jsonl"))
    data = {l: load(l) for l in labels}
    n = len(next(iter(data.values())))
    m = {l: metrics(data[l]) for l in labels}

    md = ["# ScamShield — evaluation results", "",
          f"Held-out test set: **{n} messages in {len(LANGS)} languages** (5 scams + 3 genuine messages per language). "
          "None of these messages were used for training. Greedy decoding, same system prompt for every model.", "",
          "| Metric | " + " | ".join(labels) + " |", "|---|" + "---|" * len(labels)]
    for k in m[labels[0]]:
        md.append(f"| {k} | " + " | ".join(f"{m[l][k]:.1f}%" for l in labels) + " |")
    if len(labels) >= 2:
        b, f = labels[0], labels[-1]
        d = m[f]["Overall pass rate"] - m[b]["Overall pass rate"]
        md += ["", f"**Overall pass rate: {m[b]['Overall pass rate']:.1f}% → {m[f]['Overall pass rate']:.1f}% ({d:+.1f} points)**"]
    md += ["", "## Pass rate by language", "", "| Language | " + " | ".join(labels) + " |", "|---|" + "---|" * len(labels)]
    for lg, name in LANGS.items():
        md.append(f"| {name} | " + " | ".join(f"{pct([r for r in data[l] if r['lang'] == lg], 'pass'):.0f}%" for l in labels) + " |")
    md += ["", "## Pass rate by message type", "", "| Type | " + " | ".join(labels) + " |", "|---|" + "---|" * len(labels)]
    types = sorted({r["type"] for r in data[labels[0]]})
    for t in types:
        md.append(f"| {t} | " + " | ".join(f"{pct([r for r in data[l] if r['type'] == t], 'pass'):.0f}%" for l in labels) + " |")
    (RES / "RESULTS.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib missing: skipped chart"); return
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.4), dpi=150, gridspec_kw={"width_ratios": [1, 1.5]})
    colors = ["#9AA0A6", "#188038", "#1A73E8", "#E8710A"]
    w = 0.8 / len(labels)
    keys = ["Overall pass rate", "Scam recall (scams caught)", "False-alarm rate (lower is better)", "Scam-type accuracy"]
    short = ["Overall\npass", "Scams\ncaught", "False\nalarms ↓", "Scam\ntype"]
    for i, l in enumerate(labels):
        xs = [c + (i - (len(labels) - 1) / 2) * w for c in range(len(keys))]
        v = [m[l][k] for k in keys]
        ax1.bar(xs, v, w * 0.92, label=l, color=colors[i % 4])
        for x, y in zip(xs, v):
            ax1.text(x, y + 1.5, f"{y:.0f}", ha="center", fontsize=8)
        langs = list(LANGS)
        xs2 = [c + (i - (len(labels) - 1) / 2) * w for c in range(len(langs))]
        v2 = [pct([r for r in data[l] if r["lang"] == lg], "pass") for lg in langs]
        ax2.bar(xs2, v2, w * 0.92, label=l, color=colors[i % 4])
    ax1.set_xticks(range(len(keys)), short); ax1.set_ylim(0, 108); ax1.set_ylabel("%")
    ax1.set_title("Headline metrics")
    fig.legend(*ax1.get_legend_handles_labels(), loc="upper right", ncol=len(labels), frameon=False)
    ax2.set_xticks(range(len(LANGS)), list(LANGS.values()), rotation=20); ax2.set_ylim(0, 108)
    ax2.set_title("Pass rate by language")
    for ax in (ax1, ax2):
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("ScamShield — held-out multilingual evaluation", fontweight="bold")
    fig.tight_layout(); fig.savefig(RES / "chart.png")
    print(f"\nchart -> {RES / 'chart.png'}")


if __name__ == "__main__":
    main()
