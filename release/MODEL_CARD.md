---
license: apache-2.0
language: [en, hi, mr, es, pt, fr, id, sw, bn, ar]
base_model: Qwen/Qwen3.5-2B
pipeline_tag: text-generation
tags: [scam-detection, fraud, cybersecurity, multilingual, india, safety, adaption, fine-tuned]
datasets: [YOUR_HF_USERNAME/ScamShield-2B-dataset]
---

# 🛡️ ScamShield-2B: a pocket-sized scam detector for every language

**ScamShield** reads any SMS, WhatsApp message, email or phone-call script and tells you,
**in your own language**:

1. **VERDICT**: SCAM or SAFE
2. **TYPE**: which of 10 scam families it belongs to
3. **RED FLAGS**: what gave it away
4. **WHAT TO DO**: the next safe step (in India: call **1930** or report at **cybercrime.gov.in**)

It is small enough (2B parameters) to run on a laptop or a mid-range phone, and offline. That matters for the people scammers target most.

Built end to end on **[Adaption](https://adaptionlabs.ai)** for the *Adaptive Intelligence Challenge*:
Invent a Dataset → Forge → Blueprint → Expand → Visualize → AutoScientist → open release.

> ⚠️ ScamShield is a safety aid, not a guarantee. Always verify through official channels.
> It never needs your OTP, PIN or password, and nobody else does either.

## Why this model
- Online fraud is a global problem: fake KYC and OTP requests, "digital arrest" calls, task-job scams,
  loan apps, courier fees, crypto "VIP groups" and family impersonation, in every language.
- Large general-purpose models are expensive and need the cloud. Small open models are cheap, but out of the
  box they are unreliable at this task, especially outside English (see the baseline column below).
- ScamShield shows that a **small model adapted with the right data** closes that gap.

## Quick start
```python
import importlib.util
from huggingface_hub import hf_hub_download
from transformers import AutoModelForCausalLM, AutoTokenizer

repo = "YOUR_HF_USERNAME/ScamShield-2B"
spec = importlib.util.spec_from_file_location("ssc", hf_hub_download(repo, "scamshield_common.py"))
ssc = importlib.util.module_from_spec(spec); spec.loader.exec_module(ssc)   # gives SYSTEM_PROMPT + parse()

tok = AutoTokenizer.from_pretrained(repo)
model = AutoModelForCausalLM.from_pretrained(repo, dtype="auto", device_map="auto")
msg = "Your account will be blocked today. Share the OTP to keep it active."
chat = [{"role": "system", "content": ssc.SYSTEM_PROMPT}, {"role": "user", "content": msg}]
enc = tok.apply_chat_template(chat, add_generation_prompt=True, enable_thinking=False,
                              return_tensors="pt", return_dict=True).to(model.device)
out = model.generate(**enc, max_new_tokens=256, do_sample=False)
print(tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True))
```
`ssc.parse(answer)` turns the reply into `{"verdict": ..., "type": ...}` for apps.

**Example output**
```
VERDICT: SCAM
TYPE: kyc_otp
RED FLAGS:
- Banks never ask for an OTP by SMS or phone.
- Threat of blocking the account today creates panic.
WHAT TO DO:
- Do not share the OTP; delete the message.
- If you shared it, call your bank and 1930 immediately.
```

## Labels
`kyc_otp`, `digital_arrest`, `job_task`, `lottery_prize`, `loan_app`, `courier_customs`,
`investment_crypto`, `family_impersonation`, `phishing_link`, `tech_support`, `none` (genuine message).

## Training data (built on Adaption)
| Step | Adaption tool | What it did |
|---|---|---|
| 1 | Invent a Dataset | Generated realistic scam and genuine messages for all 11 labels from a written intent |
| 2 | Forge | Turned public fraud-awareness documents (e.g. RBI BE(A)WARE, cybercrime advisories) into more rows |
| 3 | Blueprint | Enforced tone, format and safety rules: never ask for OTP/PIN, never send users to scam links, kind to victims |
| 4 | Expand | Localised the dataset into 7 more languages: es, pt, fr, id, sw, bn, ar (currency, apps such as UPI/Pix/M-Pesa, local helplines) |
| 5 | Visualize | Checked label and language balance, hard negatives, and broken rows |
| 6 | AutoScientist | Trained a LoRA adapter on Qwen3.5-2B (r=16, alpha=32, attention + MLP projections, 2 epochs). Adaption's own win-rate evaluation: **adapted 55 vs base 45** (`docs/screenshots/adaption_win_rates.png`) |

- **Rows:** 2,048 rows in the Adaption export used by AutoScientist. The published, cleaned dataset has 892 (train) / 46 (validation): `train/prepare_dataset.py` keeps only rows in the exact English VERDICT/TYPE format (1,050 localized rows translated the keys and labels), drops 85 rows whose explanation is in a different language than the message, and adds 26 hand-written seed examples
- **Languages:** 10 in the Adaption export used for training: en, hi, mr, es, pt, fr, id, sw, bn, ar. The cleaned release keeps only rows in the English VERDICT/TYPE format, so bn and ar are not in it yet
- **Hard negatives:** genuine messages that *look* risky (real OTP texts, debit alerts, delivery updates): 14% of the Adaption export, 10% of the cleaned release.
- All names, numbers and links in the data are invented.

## Evaluation
The held-out test set (`eval/gold_eval.jsonl`, 64 messages, **8 languages**: English, Hindi, Marathi, Spanish,
Portuguese, French, Indonesian, Swahili; 5 scams + 3 genuine messages per language) was **written separately and
never used for training**. Overlap is checked automatically by `train/prepare_dataset.py`.
Both models use the same system prompt and greedy decoding. A message *passes* only if the verdict is right,
the scam type is right (for scams), **and** the explanation is in the user's language.

<!-- RESULTS -->

![results](results/chart.png)

Reproduce:
```bash
python eval/evaluate.py --label baseline  --hf Qwen/Qwen3.5-2B
python eval/evaluate.py --label finetuned --hf YOUR_HF_USERNAME/ScamShield-2B
python eval/report.py --order baseline finetuned
```

## Limitations
- The test set is small (64 messages) and synthetic-style. Real-world performance will vary. Treat scores as indicative.
- New scam scripts appear constantly. The model can miss novel patterns or flag unusual genuine messages.
- Scam-type labels can overlap (for example a phishing link inside a KYC scam).
- Advice is general; helpline numbers outside India are not hard-coded.
- Do not use it as the only basis for blocking messages or accusing anyone.

## License
Apache-2.0, following the base model Qwen3.5-2B. (If you switch the base model, update this license
to match it. For example, Qwen2.5-3B uses the Qwen Research license and Llama 3.2 uses the Llama 3.2 license.)

## Author
Sarthak Nagave, Pune, India · built for the Adaptive Intelligence Challenge by Adaption × HackCulture.
