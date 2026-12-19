---
license: apache-2.0
language: [en, hi, mr, es, pt, fr, id, sw]
base_model: Qwen/Qwen3.5-2B
pipeline_tag: text-generation
library_name: peft
tags: [scam-detection, fraud, cybersecurity, multilingual, india, safety, adaption, fine-tuned]
datasets: [SarthaKNagave/ScamShield-2B-dataset]
---

# 🛡️ ScamShield-2B: a small multilingual scam detector (8 languages)

**ScamShield** reads any SMS, WhatsApp message, email or phone-call script and tells you,
**in your own language**:

1. **VERDICT**: SCAM or SAFE
2. **TYPE**: which of 10 scam families it belongs to
3. **RED FLAGS**: what gave it away
4. **WHAT TO DO**: the next safe step (in India: call **1930** or report at **cybercrime.gov.in**)

It is small enough (2B parameters) to run offline on a laptop: the evaluation below ran in 8-bit on a 4 GB laptop GPU. That matters for the people scammers target most.

Built end to end on **[Adaption](https://adaptionlabs.ai)** for the *Adaptive Intelligence Challenge*:
Invent a Dataset → dataset combine → Visualize → AutoScientist → weights export → open release.

> ⚠️ ScamShield is a safety aid, not a guarantee. Always verify through official channels.
> It never needs your OTP, PIN or password, and nobody else does either.

## Why this model
- Online fraud is a global problem: fake KYC and OTP requests, "digital arrest" calls, task-job scams,
  loan apps, courier fees, crypto "VIP groups" and family impersonation, in every language.
- Large general-purpose models are expensive and need the cloud. Small open models are cheap, but out of the
  box they are unreliable at this task, especially outside English (see the baseline column below).
- On the 64-message held-out test (8 languages), evaluated with 8-bit weights, the overall pass rate went from **7.8% (Qwen3.5-2B) to 79.7% (ScamShield-2B)**: replies in the user's language 20% → 95%, scam-type accuracy 58% → 83%, false alarms 8% → 0%, with every scam still caught (100%).

## Quick start
```python
import importlib.util
from huggingface_hub import hf_hub_download
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoTokenizer

repo = "SarthaKNagave/ScamShield-2B"   # LoRA adapter (87 MB) for Qwen/Qwen3.5-2B"
spec = importlib.util.spec_from_file_location("ssc", hf_hub_download(repo, "scamshield_common.py"))
ssc = importlib.util.module_from_spec(spec); spec.loader.exec_module(ssc)   # gives SYSTEM_PROMPT + parse()

tok = AutoTokenizer.from_pretrained(repo)
# The adapter was trained on Qwen3.5's full (vision-language) model class, so load the base with that class.
base = AutoModelForImageTextToText.from_pretrained("Qwen/Qwen3.5-2B", dtype="auto", device_map="auto")
model = PeftModel.from_pretrained(base, repo).eval()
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
| 1 | Invent a Dataset | A base set (scam and genuine messages for all 11 labels) and a balancing set (more genuine "hard negatives" and under-represented labels). Tone, safety and format rules (never ask for OTP/PIN, never send users to links, kind to victims, fixed VERDICT/TYPE format) were written into the Invent spec |
| 2 | Expand / Localize (v1 only) | Tried in v1. It translated the format keys and labels too and broke the format, so in v2 it was replaced by a balanced multilingual Invent set |
| 3 | Dataset combine | Base, balancing and multilingual sets combined into the 1,998-row v2 dataset (8 languages) |
| 4 | Visualize | Charts of label and language balance |
| 5 | AutoScientist | LoRA fine-tune of Qwen3.5-2B (run `adaption_qwen3_5_2b_scam_shield_multilingual_2f509ece`): r=32, alpha=64, dropout 0.05, attention + MLP projections, 4 epochs / 84 steps, peak learning rate 8e-5 (from the run's `trainer_state.json`). Validation loss 1.26 → 0.85. Win rate **v1 55 vs 45 → v2 77 vs 23** |
| 6 | Weights export | LoRA adapter exported from Adaption and released here (87 MB, on top of Qwen/Qwen3.5-2B). The evaluated full model is this adapter merged with `train/merge_lora.py` |

- **Rows:** 1,998 rows in the Adaption v2 dataset used for training. The published, cleaned dataset has 1,585 (train) / 83 (validation): `train/prepare_dataset.py` drops 353 rows whose explanation is in a different language than the message (mostly English messages with Spanish, Hindi, Marathi or French explanations), 1 verdict/type conflict and 2 duplicates, and adds 26 hand-written seed examples
- **Languages:** 8: en, hi, mr, es, pt, fr, id, sw
- **Hard negatives:** genuine messages that *look* risky (real OTP texts, debit alerts, delivery updates): 23% of the Adaption v2 dataset, 20% of the cleaned release.
- The model was trained on all 1,998 v2 rows, including the 353 rows that the cleaned release drops for language mismatch.
- Adaption screenshots: `docs/screenshots/adaption_win_rates_v2.png` (win rate 77 vs 23), `docs/screenshots/adaption_train_eval_loss_v2.png` (train/validation loss).
- All names, numbers and links in the data are invented.

## v1 → v2: what we learned
- **v1** (2,048 rows): Invent a Dataset in English/Hindi/Marathi, then Expand/Localize into 7 more languages.
  Localize translated the format keys and labels as well (`VEREDICTO: ESTAFA`, `TIPO: paquetería_aduanas`), so
  1,050 rows no longer matched the VERDICT/TYPE format. Training was short (42 steps). Adaption win rate 55 vs 45;
  on our held-out test in 8-bit the pass rate only moved from 7.8% to 12.5%.
- **v2** (1,998 rows): Localize was replaced by a balanced multilingual Invent set that keeps the keys and labels in
  English and writes the explanation in the message's language, plus a balancing set with more genuine messages
  (14% → 23%) and at least 50 rows for every label. Longer AutoScientist run (84 steps, validation loss 0.85).
  Adaption win rate 77 vs 23; held-out pass rate **7.8% → 79.7%**.
- **Lessons:** check the exact output format of generated data before training; keep an independent held-out test;
  measure in 8-bit or higher (4-bit hid most of the differences in our tests). Still open: 353 v2 rows (18%) explain
  an English message in another language, which likely explains the remaining wrong-language replies.

## Evaluation
The held-out test set (`eval/gold_eval.jsonl`, 64 messages, **8 languages**: English, Hindi, Marathi, Spanish,
Portuguese, French, Indonesian, Swahili; 5 scams + 3 genuine messages per language) was **written separately and
never used for training**. Overlap is checked automatically by `train/prepare_dataset.py`.
Both models use the same system prompt, greedy decoding and 8-bit weights (bitsandbytes). A message *passes* only if
the verdict is right, the scam type is right (for scams), **and** the explanation is in the user's language.

On the 64-message held-out test (8 languages), evaluated with 8-bit weights, the overall pass rate went from **7.8% (Qwen3.5-2B) to 79.7% (ScamShield-2B)**: replies in the user's language 20% → 95%, scam-type accuracy 58% → 83%, false alarms 8% → 0%, with every scam still caught (100%).
Adaption's own evaluation of the same run: **win rate 77 (adapted) vs 23 (base)**.

<!-- RESULTS -->

![results](results/chart.png)

Reproduce:
```bash
python eval/evaluate.py --label baseline8    --hf Qwen/Qwen3.5-2B --load-8bit
hf download SarthaKNagave/ScamShield-2B --local-dir outputs/scamshield-adapter
python train/merge_lora.py --base Qwen/Qwen3.5-2B --adapter outputs/scamshield-adapter --out outputs/scamshield-merged-v2
python eval/evaluate.py --label finetuned_v2 --hf outputs/scamshield-merged-v2 --load-8bit
python eval/report.py --order baseline8 finetuned_v2
```

## Limitations
- The test set is small (64 messages, 8 per language) and synthetic-style. Real-world performance will vary. Treat scores as indicative.
- Weaker languages: Hindi and Marathi pass 62%, Swahili 50% (vs 88-100% for the others). Phishing-link messages pass only 50% (type often confused).
- On 3 of 24 genuine messages (Hindi, Swahili) it wrote `VERDICT: none` instead of `VERDICT: SAFE` - not a false alarm, but apps parsing the reply should treat a missing SCAM verdict with care.
- Scores are for 8-bit weights. 4-bit quantization changed the base model's behaviour a lot in our tests (false alarms 8% in 8-bit vs 54% in 4-bit), so prefer 8-bit or bf16.
- New scam scripts appear constantly. The model can miss novel patterns or flag unusual genuine messages.
- Scam-type labels can overlap (for example a phishing link inside a KYC scam).
- Advice is general; helpline numbers outside India are not hard-coded.
- Do not use it as the only basis for blocking messages or accusing anyone.

## License
Apache-2.0, following the base model Qwen3.5-2B. (If you switch the base model, update this license
to match it. For example, Qwen2.5-3B uses the Qwen Research license and Llama 3.2 uses the Llama 3.2 license.)

## Author
Sarthak Nagave, Pune, India · built for the Adaptive Intelligence Challenge by Adaption × HackCulture.
