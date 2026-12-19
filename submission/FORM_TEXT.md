# HackCulture submission form (copy and paste)

**Theme:** Build, Customize & Release Your Model

**Project Title:**
ScamShield: a small open model that detects scams in 8 languages

**Briefly describe your idea:**
(Replace the numbers in [brackets] with your real results from results/RESULTS.md before submitting.)

```
ScamShield is a 2B-parameter open model that reads any SMS, WhatsApp message, email or call script
and returns SCAM/SAFE, the scam type (10 families: fake KYC/OTP, digital arrest, task jobs, loan apps,
courier fees, crypto, family impersonation, phishing, tech support, lottery), the red flags and the
next safe step, in the user's own language. It is small enough to run offline on a laptop (tested in 8-bit on a 4 GB GPU),
for the people scammers target most.

Built on Adaption: Invent a Dataset produced a base set and a balancing set of realistic scam and "hard
negative" genuine messages, with safety and format rules written into the Invent spec. In v1, Expand/Localize
translated the format keys and labels and broke the format, so v2 replaced it with a balanced multilingual Invent
set. The sets were combined (1,998 rows, 8 languages), checked with Visualize, and trained with AutoScientist
(win rate v1 55 vs 45 -> v2 77 vs 23); the LoRA weights were exported, merged and released.

On a separately written, held-out test set of 64 messages in 8 languages (EN, HI, MR, ES, PT, FR, ID,
SW), the overall pass rate improved from 7.8% (base model) to 79.7%, replies in the user's language from 20% to 95%, scam recall stayed at 100%, and
false alarms fell from 8.3% to 0%. Adaption's own win-rate evaluation: 77 vs 23. Open weights, dataset, model card and a reproducible evaluation
script are on Hugging Face and Kaggle.
```

**Project GitHub repository:** https://github.com/Sarthak-Nagave/scamshield
**Social Media post link (LinkedIn):** (your post URL)
**Social Media post link (X):** (optional)
**Kaggle Link:** https://www.kaggle.com/models/sarthaknagave/scamshield-2b
**Hugging Face Link:** https://huggingface.co/SarthaKNagave/ScamShield-2B
**Additional URL:** https://huggingface.co/datasets/SarthaKNagave/ScamShield-2B-dataset

✅ Before pressing Submit: open every link in a private/incognito window and make sure it loads publicly.
