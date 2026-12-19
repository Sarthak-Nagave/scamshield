"""Maps the localized Adaption rows back to the ScamShield answer format.

Adaption's localize step translated the format keys and label values too, e.g.
  VEREDICTO: ESTAFA / TIPO: paquetería_aduanas / SEÑALES DE ALERTA: / QUÉ HACER:
This rewrites them to the fixed English format the model, the eval and the system prompt use:
  VERDICT: SCAM / TYPE: courier_customs / RED FLAGS: / WHAT TO DO:
The message and the bullet points stay in their own language. Only rows that map unambiguously are kept:
  - verdict word and type value must each match exactly one known value (keyword lists below)
  - exactly two section headers after VERDICT/TYPE (1st = RED FLAGS, 2nd = WHAT TO DO)
  - SAFE must go with TYPE none, SCAM with a scam type
Everything else is rejected and listed in the per-language report, so the mapping can be checked.

Usage: python train/fix_localized.py [data/adaption_dataset.jsonl] [--out data/adaption_localized_fixed.jsonl]
"""
import argparse, json, pathlib, re, sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scamshield_common import SCAM_TYPES, parse  # noqa: E402

VERDICT_WORDS = {
    "SCAM": ["scam", "estafa", "arnaque", "penipuan", "golpe", "udanganyifu", "uda nganyifu",
             "احتيال", "نصب", "প্রতারণা"],
    "SAFE": ["safe", "seguro", "sûr", "sur", "aman", "salama", "آمن", "নিরাপদ", "নিরাপিত"],
}

# keywords (lower-case substrings) per label, across en/es/pt/fr/id/sw/ar/bn
TYPE_WORDS = {
    "none": ["none", "ninguno", "nenhum", "aucun", "tidak ada", "hakuna", "لا يوجد", "مفيش", "নেই", "কোনোটি নয়"],
    "kyc_otp": ["kyc", "otp", "কেওয়াইসি", "ওটিপি", "رمز التحقق"],
    "digital_arrest": ["arrest", "arresto", "arrestation", "prisão", "penangkapan", "kukamatwa", "اعتقال",
                       "অ্যারেস্ট", "গ্রেফতার"],
    "job_task": ["job", "tarea", "tâche", "emploi", "tarefa", "emprego", "tugas", "pekerjaan", "kazi",
                 "وظيفة", "مهمة", "مهام", "চাকরি", "কাজ", "জব"],
    "lottery_prize": ["lotter", "lotería", "loterie", "loteria", "lotere", "lotre", "loteri", "undian",
                      "bahati nasibu", "يانصيب", "লটারি"],
    "loan_app": ["loan", "préstamo", "prêt", "empréstimo", "pinjaman", "mkopo", "قروض", "قرض", "লোন", "ঋণ"],
    "courier_customs": ["courier", "customs", "paquetería", "aduana", "courrier", "douane", "correios", "kurir",
                        "beacukai", "forodha", "usafirishaji", "شحن", "جمارك", "কুরিয়ার", "কাস্টমস", "শুল্ক"],
    "investment_crypto": ["invest", "crypto", "cripto", "kripto", "uwekezaji", "استثمار", "كربتو", "عملات رقمية",
                          "ক্রিপ্টো", "বিনিয়োগ"],
    "family_impersonation": ["famil", "suplantación", "usurpation", "proche", "personificação", "peniruan",
                             "penyamaran", "keluarga", "ndugu", "jamaa", "kuigwa", "kuigiza", "انتحال", "قريب",
                             "পরিবার"],
    "phishing_link": ["phishing", "hameçonnage", "enlace", "lien", "link", "tautan", "kiungo", "تصيد", "تصيّد",
                      "لينك", "ফিশিং", "লিঙ্ক", "লিংক"],
    "tech_support": ["support", "soporte", "suporte", "dukungan", "teknis", "kiufundi", "kiteknolojia",
                     "دعم فني", "টেক সাপোর্ট"],
}
assert set(TYPE_WORDS) == set(SCAM_TYPES)

KEY_RE = re.compile(r"^\s*\**\s*([^:：]{1,40}?)\s*\**\s*[:：]\s*(.*)$")
BULLET_RE = re.compile(r"^\s*([-•*–]|\d+[.)])")


def map_verdict(value: str):
    v = value.lower()
    hits = {lab for lab, words in VERDICT_WORDS.items() if any(w in v for w in words)}
    return hits.pop() if len(hits) == 1 else None


def map_type(value: str):
    v = value.lower().strip()
    exact = [lab for lab in SCAM_TYPES if re.search(rf"(?<![a-z_]){lab}(?![a-z_])", v)]
    if len(exact) == 1:
        return exact[0]
    hits = {lab for lab, words in TYPE_WORDS.items() if any(w in v for w in words)}
    return hits.pop() if len(hits) == 1 else None


def fix(completion: str):
    """Returns (fixed_text, None) or (None, reason, detail)."""
    lines = [l.rstrip() for l in completion.strip().splitlines() if l.strip()]
    if len(lines) < 4:
        return None, "too short", ""
    m1, m2 = KEY_RE.match(lines[0]), KEY_RE.match(lines[1])
    if not m1 or not m2:
        return None, "no verdict/type lines", lines[0][:60]
    verdict, typ = map_verdict(m1.group(2)), map_type(m2.group(2))
    if verdict is None:
        return None, "unknown verdict word", m1.group(2).strip()
    if typ is None:
        return None, "unknown type value", m2.group(2).strip()
    if (verdict == "SAFE") != (typ == "none"):
        return None, "verdict/type conflict", f"{m1.group(2).strip()} / {m2.group(2).strip()}"
    headers = [i for i, l in enumerate(lines[2:], 2) if not BULLET_RE.match(l) and KEY_RE.match(l)]
    if len(headers) != 2:
        return None, f"{len(headers)} section headers (need 2)", ""
    out = [f"VERDICT: {verdict}", f"TYPE: {typ}"]
    for i, l in enumerate(lines[2:], 2):
        if i in headers:
            rest = KEY_RE.match(l).group(2).strip()
            key = "RED FLAGS" if i == headers[0] else "WHAT TO DO"
            out.append(f"{key}: {rest}" if rest else f"{key}:")
        else:
            out.append(l.strip())
    text = "\n".join(out)
    p = parse(text)
    assert p["verdict"] == verdict and p["type"] == typ, text
    return text, None, ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?", default=str(ROOT / "data/adaption_dataset.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "data/adaption_localized_fixed.jsonl"))
    a = ap.parse_args()

    rows = [json.loads(l) for l in pathlib.Path(a.src).read_text(encoding="utf-8").splitlines() if l.strip()]
    loc = [r for r in rows if r.get("target_language_code") not in (None, "", "original")]
    stats = defaultdict(Counter); labels = defaultdict(Counter); rejects = defaultdict(Counter)
    kept = []
    for r in loc:
        lang = r["target_language_code"]
        text, reason, detail = fix(r.get("enhanced_completion") or "")
        if text is None:
            stats[lang][reason] += 1; rejects[lang][f"{reason}: {detail}" if detail else reason] += 1
            continue
        stats[lang]["fixed"] += 1; labels[lang][parse(text)["type"]] += 1
        kept.append({"enhanced_prompt": r["enhanced_prompt"], "enhanced_completion": text,
                     "target_language": r.get("target_language"), "target_language_code": lang,
                     "source": "adaption_localized_fixed"})

    with pathlib.Path(a.out).open("w", encoding="utf-8") as f:
        for r in kept:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"localized rows: {len(loc)}  fixed: {len(kept)}  rejected: {len(loc) - len(kept)}  -> {a.out}\n")
    print(f"{'language':<12} {'rows':>5} {'fixed':>6} {'SAFE':>5} {'SCAM':>5}  rejected")
    for lang in sorted(stats):
        s = stats[lang]; n = sum(s.values()); safe = labels[lang]["none"]
        rej = {k: v for k, v in s.items() if k != "fixed"}
        print(f"{lang:<12} {n:>5} {s['fixed']:>6} {safe:>5} {s['fixed'] - safe:>5}  {rej or '-'}")
    print("\nlabels per language (fixed rows):")
    for lang in sorted(labels):
        print(f"  {lang:<12} " + ", ".join(f"{k} {v}" for k, v in sorted(labels[lang].items())))
    if any(rejects.values()):
        print("\nrejected values (check these if you want to extend the keyword lists):")
        for lang in sorted(rejects):
            for k, v in rejects[lang].most_common():
                print(f"  {lang:<12} {v:>3}x  {k}")


if __name__ == "__main__":
    main()
