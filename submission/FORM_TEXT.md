# HackCulture submission form (copy and paste)

**Theme:** Build, Customize & Release Your Model

**Project Title:**
ScamShield: a small open model that detects scams in any language

**Briefly describe your idea:**
(Replace the numbers in [brackets] with your real results from results/RESULTS.md before submitting.)

```
ScamShield is a 0.5B-parameter open model that reads any SMS, WhatsApp message, email or call script
and returns SCAM/SAFE, the scam type (10 families: fake KYC/OTP, digital arrest, task jobs, loan apps,
courier fees, crypto, family impersonation, phishing, tech support, lottery), the red flags and the
next safe step, in the user's own language. It is small enough to run offline on a laptop or phone,
for the people scammers target most.

Built end to end on Adaption: Invent a Dataset generated realistic scam and "hard negative" genuine
messages; Forge turned public fraud-awareness documents (RBI, cybercrime.gov.in) into more rows;
Blueprint enforced safety rules (never ask for OTP/PIN, never send users to links, kind to victims);
Expand localised everything into [N] languages; Visualize checked balance and removed broken rows;
AutoScientist optimised data and recipe for accuracy with few false alarms.

On a separately written, held-out test set of 64 messages in 8 languages (EN, HI, MR, ES, PT, FR, ID,
SW), the overall pass rate improved from [X]% (base model) to [Y]%, scam recall from [A]% to [B]%, and
false alarms fell from [C]% to [D]%. Open weights, dataset, model card and a reproducible evaluation
script are on Hugging Face and Kaggle.
```

**Project GitHub repository:** https://github.com/YOUR_GH/scamshield
**Social Media post link (LinkedIn):** (your post URL)
**Social Media post link (X):** (optional)
**Kaggle Link:** https://www.kaggle.com/models/YOUR_KAGGLE_USERNAME/scamshield-0-5b
**Hugging Face Link:** https://huggingface.co/YOUR_HF_USERNAME/ScamShield-0.5B
**Additional URL:** the Hugging Face dataset link, or your demo video link

✅ Before pressing Submit: open every link in a private/incognito window and make sure it loads publicly.
