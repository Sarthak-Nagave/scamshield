# ScamShield: step-by-step plan to submit before Dec 19, 11:59 PM IST

The plan puts all the slow work (dataset building and training) **tonight**, so it runs while you sleep.
Tomorrow evening is only for evaluation, release and submission. If tomorrow is a working day,
you still finish comfortably by about 11 PM.

Tick each box as you go. ⏱ = rough time.

---

## TONIGHT (Fri, about 8 PM to 12:30 AM)

### A. Accounts (⏱ 15 min)
- [ ] **Adaption:** HackCulture → My Programs → Adaptive Intelligence Challenge → Manage → **Claim Your Credits**. Sign up with the **same email as your HackCulture account** so the credits get added.
- [ ] **Hugging Face:** sign up at huggingface.co. Settings → Access Tokens → create a **Write** token.
- [ ] **Kaggle:** sign up at kaggle.com and **verify your phone** (needed to publish models). Settings → API → **Create New Token**. This downloads `kaggle.json`.
- [ ] **GitHub:** create an empty public repo called `scamshield`.

### B. Laptop setup (⏱ 20 min, can run while you do C)
Open the `scamshield` folder in VS Code, then open a terminal (Ctrl+`):
```powershell
python -m venv .venv
.venv\Scripts\activate            # Mac/Linux: source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cu124
pip install -r requirements.txt
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
nvidia-smi                        # note your VRAM: 4 / 6 / 8 / 12 GB
huggingface-cli login             # paste the Write token
```
Put `kaggle.json` in `C:\Users\<you>\.kaggle\` (Mac/Linux: `~/.kaggle/`).

### C. Build the dataset on Adaption (⏱ 60 to 90 min)
Follow `adaption/ADAPTION_RECIPES.md` in order, and **take screenshots of every screen**:
1. [ ] **Invent a Dataset**: paste the intent. Upload `data/seed_examples.csv` as style examples if possible.
2. [ ] **Forge** (optional but strongly recommended for originality): upload 2 or 3 fraud-awareness PDFs (RBI BE(A)WARE booklet, cybercrime.gov.in advisories).
3. [ ] **Blueprint**: paste the rules.
4. [ ] **Expand**: at least en, hi, mr, es, pt, fr, id, sw (add bn, ta, te, gu, ar if credits allow).
5. [ ] **Visualize**: ask the 5 questions; delete broken rows; screenshot the charts.
6. [ ] **Export the dataset** → save as `data/adaption_dataset.jsonl` (or `.csv`).

### D. Baseline evaluation on your GPU (⏱ 10 min, runs while C is generating)
```powershell
python eval/evaluate.py --label baseline --hf Qwen/Qwen2.5-1.5B-Instruct
```
Add `--load-4bit` if you have 4 GB of VRAM. Use the **same base model** that you fine-tune.

### E. Start training BEFORE you sleep
**Main path: AutoScientist on Adaption**
- [ ] Base model: a small instruct model (1.5B to 3B). Paste the goal from `ADAPTION_RECIPES.md`.
- [ ] Upload a 10% validation split of *your Adaption data*. **Never upload `eval/gold_eval.jsonl`.**
- [ ] Start it and screenshot the run settings.

**Backup path: your own GPU, running in parallel overnight.** This guarantees you have weights tomorrow even if the Adaption export fails:
```powershell
python train/prepare_dataset.py data/adaption_dataset.jsonl --add-seeds
python train/train_lora.py --base Qwen/Qwen2.5-1.5B-Instruct --epochs 2
```
| VRAM | Base model | Extra flags |
|---|---|---|
| 4 GB | Qwen/Qwen2.5-0.5B-Instruct | `--max-len 512` |
| 6 GB | Qwen/Qwen2.5-1.5B-Instruct | none |
| 8 GB+ | Qwen/Qwen2.5-1.5B-Instruct (or 3B, but change the license line in the card) | none |

`prepare_dataset.py` prints label and language counts. If any label has fewer than about 50 rows, generate more for it on Adaption.

---

## TOMORROW (Sat Dec 19)

### Morning, 5 min before work
- [ ] Check that AutoScientist and/or local training finished. If local training finished:
```powershell
python train/merge_lora.py --base Qwen/Qwen2.5-1.5B-Instruct
```

### Evening, about 7:30 to 9:30 PM: evaluate and publish
1. [ ] Put the model you will submit in a folder:
   - Adaption export → `outputs/scamshield-adaption/`
   - or local backup → `outputs/scamshield-merged/`

   If you have both, evaluate both and **submit the better one** (say which in the card).
2. [ ] Evaluate and build the report:
```powershell
python eval/evaluate.py --label finetuned --hf outputs/scamshield-adaption
python eval/report.py --order baseline finetuned
```
   This writes `results/RESULTS.md` and `results/chart.png`.
   *If the score is weak:* look at the failed rows in `results/finetuned.jsonl`, add more Adaption rows for the weak labels or languages, and retrain for 1 epoch. Only do this if it's before about 9 PM.
3. [ ] Fill in the `FILL_IN` values (row count, languages) in `release/MODEL_CARD.md`, and replace `YOUR_HF_USERNAME`.
4. [ ] Publish to **both** Hugging Face and Kaggle:
```powershell
python release/publish.py --model-dir outputs/scamshield-adaption --hf-user YOUR_HF_NAME --kaggle-user YOUR_KAGGLE_NAME --dataset data/train.jsonl
```
   Open both pages and check that the card, chart and files are there. On Kaggle, add a short description and the cover image.
5. [ ] Push the code to GitHub. **Never commit tokens or `kaggle.json`.**
```powershell
git init; git add .; git commit -m "ScamShield - Adaptive Intelligence Challenge"
git branch -M main; git remote add origin https://github.com/YOUR_GH/scamshield.git; git push -u origin main
```
6. [ ] Optional but impressive (⏱ 10 min): run `python demo/app.py --model outputs/scamshield-adaption` and screen-record 30 to 60 seconds testing a Hindi, Marathi, Spanish and a genuine message.

### About 9:30 to 10:30 PM: post and submit
7. [ ] Post on LinkedIn using `submission/LINKEDIN_POST.md`, with the chart, a demo video or screenshot, and the Adaption screenshots. Tag Adaption and HackCulture. Copy the post link.
8. [ ] Optional: post on X too (there's a field for it).
9. [ ] Fill in the HackCulture form using `submission/FORM_TEXT.md`. **Check every link in a private window** before you press Save or Submit. **You can't edit after submitting.**

**Hard stop: submit by 11:00 PM. Don't wait for 11:59.**

---

## If something goes wrong
| Problem | Fix |
|---|---|
| `CUDA out of memory` | Add `--max-len 512`, use the 0.5B model, or close Chrome and games |
| `bitsandbytes` error on Windows | `pip install -U bitsandbytes`; or train with `--no-4bit` on the 0.5B model |
| Adaption can't export weights | Use the local backup model, and say in the card that the data was built on Adaption and training was done with QLoRA (AutoScientist recipe) |
| Kaggle upload says phone not verified | Verify your phone in Kaggle settings, then run again with `--skip-hf` |
| Running out of Adaption credits | Prioritise Invent → Blueprint → Expand (8 test languages). Forge and extra languages are bonuses |
| Fine-tuned score is lower than you hoped | Submit anyway, but with honest numbers. Judges reward real measured improvement and a clear write-up |
