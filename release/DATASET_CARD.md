---
license: apache-2.0
language: [en, hi, mr, es, pt, fr, id, sw]
task_categories: [text-generation, text-classification]
tags: [scam-detection, fraud, multilingual, synthetic, adaption]
---

# ScamShield training dataset (v2)

The 1,998 multilingual scam and genuine messages, with ideal ScamShield responses, that ScamShield-2B was trained on.
Built on **Adaption**: Invent a Dataset (a base set and a balancing set, with tone, safety and format rules written
into the Invent spec, plus a balanced multilingual Invent set), combined into one dataset and checked with Visualize.

- Format: one JSON object per line:
  `{"messages": [system, user, assistant], "type": label, "verdict": "SCAM"|"SAFE", "lang": code, "lang_mismatch": bool}`
- Labels: kyc_otp, digital_arrest, job_task, lottery_prize, loan_app, courier_customs, investment_crypto,
  family_impersonation, phishing_link, tech_support, none
- Balance: 1,538 scams (77%) and 460 genuine "hard negatives" (23%)
- Languages (messages): en, hi, mr, es, pt, fr, id, sw. `lang` is detected from the explanation text; `unknown` when
  the short-text detector is unsure
- **Known issue: 353 rows (18%) have `lang_mismatch: true`**: the explanation is in a different language than the
  message, mostly English messages explained in Spanish, Hindi, Marathi or French. The model was trained on them.
  Filter with `lang_mismatch == false` (or use `train/prepare_dataset.py` in the GitHub repo) for a cleaner set.
- 0 rows overlap with the ScamShield held-out test set (`eval/gold_eval.jsonl`); this is checked automatically.
- All names, phone numbers and links are **invented**. Do not use them to contact anyone.

Intended use: training and evaluating scam-awareness assistants. Not for producing scam content.
