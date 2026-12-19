# 🛡️ ScamShield: a small open model that spots scams in 8 languages

> Paste any SMS, WhatsApp message, email or call script → get **SCAM / SAFE**, the **scam type**,
> the **red flags** and **what to do**, in the user's own language.

Built for the **Adaptive Intelligence Challenge** (Adaption × HackCulture), from data to open weights on
[Adaption](https://adaptionlabs.ai).

| | Link |
|---|---|
| 🤗 Model (LoRA adapter for Qwen/Qwen3.5-2B) | https://huggingface.co/SarthaKNagave/ScamShield-2B |
| 🤗 Dataset | https://huggingface.co/datasets/SarthaKNagave/ScamShield-2B-dataset |
| Kaggle model | https://www.kaggle.com/models/sarthaknagave/scamshield-2b |
| Kaggle dataset | https://www.kaggle.com/datasets/sarthaknagave/scamshield-2b-dataset |
| GitHub | https://github.com/Sarthak-Nagave/scamshield |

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
1. **Invent a Dataset**: a base set (scam and genuine messages, 11 labels) and a balancing set (more genuine "hard negatives", under-represented labels). Tone, safety and format rules were written into the Invent spec
2. **Expand / Localize (v1 only)**: tried in v1, but it translated the format keys and labels and broke the format, so v2 uses a balanced multilingual Invent set instead
3. **Dataset combine**: base + balancing + multilingual sets → 1,998 rows in 8 languages (en, hi, mr, es, pt, fr, id, sw), 23% genuine messages
4. **Visualize**: label and language balance charts
5. **AutoScientist**: LoRA fine-tune of Qwen3.5-2B (r=32, 4 epochs / 84 steps, peak lr 8e-5; validation loss 1.26 → 0.85). Win rate **v1 55 vs 45 → v2 77 vs 23**
6. **Weights export**: LoRA adapter exported from Adaption and released as open weights (87 MB adapter for Qwen/Qwen3.5-2B) on Hugging Face and Kaggle; `train/merge_lora.py` merges it into full weights with model card and reproducible evaluation

Screenshots: [win rate 77 vs 23](docs/screenshots/adaption_win_rates_v2.png) · [train/validation loss](docs/screenshots/adaption_train_eval_loss_v2.png) · [first run win rate](docs/screenshots/adaption_win_rates.png)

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


## Repo layout
```
scamshield_common.py        system prompt, labels, output parser, language check (shared)
data/build_seed_data.py     26 hand-written seed examples in 8 languages -> Adaption
adaption/ADAPTION_RECIPES.md planned prompts per Adaption tool (Forge and Blueprint were not used)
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
python eval/evaluate.py --label baseline8    --hf Qwen/Qwen3.5-2B --load-8bit
hf download SarthaKNagave/ScamShield-2B --local-dir outputs/scamshield-adapter
python train/merge_lora.py --base Qwen/Qwen3.5-2B --adapter outputs/scamshield-adapter --out outputs/scamshield-merged-v2
python eval/evaluate.py --label finetuned_v2 --hf outputs/scamshield-merged-v2 --load-8bit
python eval/report.py --order baseline8 finetuned_v2
```

## Responsible use
ScamShield is an aid, not a guarantee. All data uses invented names, numbers and links.
In India, report cyber fraud at **1930** or **cybercrime.gov.in**.

Made by **Sarthak Nagave**, Pune 🇮🇳
