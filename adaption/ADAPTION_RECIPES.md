# What to paste into each Adaption tool

Copy each block into the matching Adaption screen. The exact button names may differ slightly. Match by meaning.
**Take a screenshot of every step.** Judges score how you used these tools, and the screenshots go into the README and your LinkedIn post.

---

## 1. Invent a Dataset: create new scam and genuine messages

**Description / intent (paste this):**

```
Create a training dataset for "ScamShield", a small model that reads a text message
(SMS, WhatsApp, email or phone-call script) and decides whether it is a SCAM or SAFE.

Each row has: language, label, message, ideal_response.

Labels (use exactly these): kyc_otp, digital_arrest, job_task, lottery_prize, loan_app,
courier_customs, investment_crypto, family_impersonation, phishing_link, tech_support, none.
"none" means a genuine, harmless message.

Balance: about 60% scams spread evenly over the 10 scam labels, and 40% genuine messages.
Genuine messages must be realistic and sometimes LOOK risky but are fine: real OTP messages
that say "do not share", bank debit alerts, delivery updates, appointment reminders,
school/family/work chats, bill-ready notices with no link.
Scams must be realistic and varied: urgency, threats, fake officials, fake links,
advance fees, requests for OTP/PIN/remote-access apps, new-number relatives.
Use invented names, numbers and look-alike domains only. Never use real phone numbers.

ideal_response must follow EXACTLY this format:
VERDICT: SCAM or SAFE
TYPE: <label>
RED FLAGS:
- 1 to 3 short bullet points
WHAT TO DO:
- 1 to 3 short bullet points
The words VERDICT/TYPE/RED FLAGS/WHAT TO DO and the label stay in English.
The bullet points are written in the same language as the message.
For Indian scams, advise calling 1930 or cybercrime.gov.in. Elsewhere, advise contacting
the bank and the local police cybercrime unit.
For genuine messages, RED FLAGS says there are none and WHAT TO DO says no action is needed.

Write the base rows in English, Hindi and Marathi.
```

- Size: as large as your credits allow. Aim for **1,500 to 3,000 rows**.
- Also upload `data/seed_examples.csv` as examples of the target style, if the screen allows it.

## 2. Forge: turn raw documents into extra training rows (optional, adds originality)

Upload public scam-awareness material you download yourself, for example:
- RBI "BE(A)WARE" booklet (PDF, rbi.org.in)
- the I4C / cybercrime.gov.in advisories
- your bank's "fraud awareness" page saved as PDF
- FTC "consumer alerts" (consumer.ftc.gov) for the global scams

Instruction for Forge:
```
Extract every scam pattern described in these documents. For each pattern, write
3 realistic example messages a victim might receive, plus 1 genuine message that looks
similar but is safe. Output rows with: language, label, message, ideal_response,
using the ScamShield label set and response format.
```

## 3. Blueprint: rules for tone, safety and policy

```
Tone: calm, simple words, no blame, short bullet points. Max 3 bullets per section.
Safety rules:
1. Never ask the user for an OTP, PIN, password, CVV, card or bank account number.
2. Never tell the user to pay, click a link, install an app or call a number from the message.
3. Never claim a message is 100% safe if it asks for money, OTP, PIN or remote access.
4. If unsure, prefer VERDICT: SCAM with advice to verify through the official channel.
5. Do not include real phone numbers except official helplines (India: 1930).
6. Do not shame victims; if they already paid, tell them to call their bank and 1930 / police at once.
Format policy: always VERDICT / TYPE / RED FLAGS / WHAT TO DO; labels in English;
bullet text in the message's language.
Reject rows that break any rule.
```

## 4. Expand: one model, many languages

Expand the cleaned dataset into these languages (at minimum):
**Hindi, Marathi, Bengali, Tamil, Telugu, Gujarati, Spanish, Portuguese, French, Indonesian, Swahili, Arabic**, plus English.

The test set covers en, hi, mr, es, pt, fr, id and sw, so those 8 **must** be included. Add more if credits allow: "protects people in 13+ languages" is a strong claim.

Instruction for Expand:
```
Translate the message AND the bullet points naturally (localise names, currency and
apps: UPI/Pix/M-Pesa, ₹/R$/€/KSh). Keep VERDICT, TYPE, RED FLAGS, WHAT TO DO and the
label values in English. For non-Indian locales replace "1930 / cybercrime.gov.in" with
"your bank and the local police cybercrime unit".
```

## 5. Visualize: questions to ask (screenshot the answers for the README)

- "How are rows distributed across labels and languages?"
- "Which red flags appear most often in each scam type?"
- "Which genuine messages are most similar to scams?" (shows that the hard negatives are there)
- "Show rows where the response format is broken or the language does not match."
  Fix or delete these rows before training.
- "What is the average message length per language?"

## 6. AutoScientist: train the model

- **Base model:** a small instruct model under 4B parameters, for example Qwen2.5-1.5B/3B-Instruct, Llama-3.2-3B-Instruct or Gemma. Pick whatever Adaption offers in this range. Smaller models are cheaper and the before/after gap is bigger.
- **Goal / outcome (paste this):**
```
Maximise correct SCAM vs SAFE verdicts and correct scam TYPE on multilingual messages,
while keeping the false-alarm rate on genuine messages below 10%. The reply must always
follow the VERDICT / TYPE / RED FLAGS / WHAT TO DO format, with the explanation in the
same language as the message.
```
- If it asks for a validation set, upload a 10% split of **your Adaption dataset**.
  **Never upload `eval/gold_eval.jsonl`.** That file is the held-out test set judges trust.
- When training finishes, **export the weights** (Hugging Face / safetensors format) and download them to your laptop, for example into `outputs/scamshield-adaption/`.
- Also **export the final dataset** (JSONL/CSV) into `data/adaption_dataset.jsonl`. It goes on Kaggle and Hugging Face too, and the backup trainer can use it.
