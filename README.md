# 🛡️ ScamShield: a small open model that spots scams in 8 languages

> Paste any SMS, WhatsApp message, email or call script → get **SCAM / SAFE**, the **scam type**,
> the **red flags** and **what to do**, in the user's own language.

Built for the **Adaptive Intelligence Challenge** (Adaption × HackCulture), from data to open weights on
[Adaption](https://adaptionlabs.ai).

| | Link |
|---|---|
| 🤗 Model | https://huggingface.co/YOUR_HF_USERNAME/ScamShield-2B |
| 🤗 Dataset | https://huggingface.co/datasets/YOUR_HF_USERNAME/ScamShield-2B-dataset |
| Kaggle model | https://www.kaggle.com/models/YOUR_KAGGLE_USERNAME/scamshield-2b |

## The problem
Scams such as fake KYC/OTP requests, "digital arrest" calls, task-job scams, loan apps, courier fees, crypto "VIP groups"
and "Mom, this is my new number" hit people in every country and every language. The people most at risk
often use small phones, speak languages that big models handle poorly, and can't afford cloud APIs.

## The solution
A **2B-parameter model** adapted for one job: protect people from scams. It runs offline on a laptop (evaluated in
8-bit on a 4 GB laptop GPU) and answers in **8 languages**: English, Hindi, Marathi, Spanish, Portuguese, French,
Indonesian and Swahili.

## Results (held-out, 64 messages, 8 languages)
Same prompt, greedy decoding, 8-bit weights. Base model: Qwen3.5-2B. Full tables: [results/RESULTS.md](results/RESULTS.md).

| Metric | Qwen3.5-2B | ScamShield-2B |
|---|---|---|
| **Overall pass rate** | 7.8% | **79.7%** |
| Replies in user's language | 20.3% | 95.3% |
| Scam-type accuracy | 57.5% | 82.5% |
| False-alarm rate (lower is better) | 8.3% | 0.0% |
| Scam recall | 100% | 100% |
| Verdict accuracy | 96.9% | 95.3% |
| Follows output format | 100% | 95.3% |

Pass rate by language: French and Indonesian 100%; English, Spanish and Portuguese 88%; Hindi and Marathi 62%;
Swahili 50%. Adaption's own evaluation of the run: **win rate 77 vs 23**.
![results](results/chart.png)

## How it was built on Adaption
1. **Invent a Dataset**: realistic scam and genuine messages across 11 labels, from a written intent
2. **Forge**: public fraud-awareness documents turned into more training rows
3. **Blueprint**: safety and format rules (never ask for an OTP/PIN, never send users to links, kind to victims)
4. **Expand**: localised into 8 languages: en, hi, mr, es, pt, fr, id, sw (₹/R$/€/KSh, UPI/Pix/M-Pesa, local helplines)
5. **Visualize**: label/language balance, hard negatives, broken-row clean-up
6. **AutoScientist**: LoRA fine-tune of Qwen3.5-2B on 1,998 Adaption rows (r=32, 4 epochs / 84 steps, peak lr 8e-5; validation loss 1.26 → 0.85; win rate 77 vs 23). Cleaned release: 1,585 train / 83 validation rows, 20% genuine messages
7. **Release**: open weights on Hugging Face and Kaggle, with model card and reproducible evaluation

Screenshots: [win rate 77 vs 23](docs/screenshots/adaption_win_rates_v2.png) · [train/validation loss](docs/screenshots/adaption_train_eval_loss_v2.png) · [first run win rate](docs/screenshots/adaption_win_rates.png)

## Repo layout
```
scamshield_common.py        system prompt, labels, output parser, language check (shared)
data/build_seed_data.py     26 hand-written seed examples in 8 languages -> Adaption
adaption/ADAPTION_RECIPES.md exactly what was given to each Adaption tool
eval/build_gold_eval.py     64-message HELD-OUT test set (never trained on)
eval/evaluate.py            base vs fine-tuned evaluation (HF / API / pasted answers)
eval/report.py              results table + chart
train/prepare_dataset.py    clean Adaption export, drop test-set overlap, split
train/train_lora.py         QLoRA fine-tuning on a single consumer GPU (backup / reproducibility)
train/merge_lora.py         merge adapter -> full open weights
release/publish.py          upload to Hugging Face + Kaggle
demo/app.py                 Gradio demo
```

## Reproduce
```bash
pip install torch --index-url https://download.pytorch.org/whl/cu124
pip install -r requirements.txt
python eval/evaluate.py --label baseline  --hf Qwen/Qwen3.5-2B
python eval/evaluate.py --label finetuned --hf YOUR_HF_USERNAME/ScamShield-2B
python eval/report.py --order baseline finetuned
```

## Responsible use
ScamShield is an aid, not a guarantee. All data uses invented names, numbers and links.
In India, report cyber fraud at **1930** or **cybercrime.gov.in**.

Made by **Sarthak Nagave**, Pune 🇮🇳
