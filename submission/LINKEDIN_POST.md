# LinkedIn post (attach: results chart + demo video or screenshots + 1-2 Adaption screenshots)

Replace the [brackets] with your real numbers.

---

[Optional: if you or someone you know really got a scam message, open with that true story in one or two lines. Don't invent one.]

"Your bank KYC is pending. Share the OTP or your account will be blocked today." 📵
Millions of people get messages like this every day, in Hindi, Marathi, Spanish, Swahili and every other language.
Most AI tools that could help are big, expensive and cloud-only.

So I built **🛡️ ScamShield**: a small open model (2B parameters) that reads any SMS, WhatsApp message, email or call script
and tells you, in YOUR language:
✅ SCAM or SAFE
🏷️ the scam type (fake KYC/OTP, "digital arrest", task jobs, loan apps, courier fees, crypto groups, "Mom, new number"…)
🚩 the red flags
👉 what to do next (in India: 1930 / cybercrime.gov.in)

I built it end to end on @Adaption for the #AdaptiveIntelligenceChallenge by @HackCulture:
🔹 Invent a Dataset → realistic scam and tricky genuine messages, with safety rules in the spec
🔹 Expand/Localize → tried in v1, it translated the format too, so v2 uses a multilingual Invent set
🔹 Dataset combine → 1,998 rows in 8 languages
🔹 Visualize → label and language balance
🔹 AutoScientist → win rate 55 vs 45 in v1, 77 vs 23 in v2
🔹 Weights export → open weights

Lesson from v1 → v2: check the exact format of generated data before training.

📊 On a held-out test set (64 messages, 8 languages):
• Overall pass rate: 7.8% → 79.7%
• Replies in the user's language: 20% → 95%
• Scams caught: 100% → 100%
• False alarms: 8.3% → 0%
• Adaption win rate: 77 vs 23

The weights are open, so anyone can put this inside a bank app, a WhatsApp bot or an offline phone app.
🤗 Hugging Face: https://huggingface.co/SarthaKNagave/ScamShield-2B
📦 Kaggle: https://www.kaggle.com/models/sarthaknagave/scamshield-2b
💻 GitHub: https://github.com/Sarthak-Nagave/scamshield

If you've ever received a scam message, comment with the strangest one you've seen 👇

#AI #MachineLearning #OpenSource #CyberSecurity #ScamAwareness #LLM #FineTuning #Adaption #HackCulture #India
