---
license: apache-2.0
language: [en, hi, mr, es, pt, fr, id, sw]
task_categories: [text-generation, text-classification]
tags: [scam-detection, fraud, multilingual, synthetic, adaption]
---

# ScamShield training dataset

Multilingual scam and genuine messages with ideal ScamShield responses, built on **Adaption**
(Invent a Dataset, Forge, Blueprint, Expand, checked with Visualize).

- Format: one JSON object per line, `{"messages": [system, user, assistant], "type": label, "lang": code}`
- Labels: kyc_otp, digital_arrest, job_task, lottery_prize, loan_app, courier_customs, investment_crypto,
  family_impersonation, phishing_link, tech_support, none
- About 60% scams and 40% genuine "hard negatives"
- All names, phone numbers and links are **invented**. Do not use them to contact anyone.
- Rows that appear in the ScamShield held-out test set were removed.

Intended use: training and evaluating scam-awareness assistants. Not for producing scam content.
