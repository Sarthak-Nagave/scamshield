# ScamShield — evaluation results

Held-out test set: **64 messages in 8 languages** (5 scams + 3 genuine messages per language). None of these messages were used for training. Greedy decoding, same system prompt for every model.

| Metric | baseline8 | finetuned8 |
|---|---|---|
| Overall pass rate | 7.8% | 12.5% |
| Verdict accuracy (SCAM vs SAFE) | 96.9% | 92.2% |
| Scam recall (scams caught) | 100.0% | 100.0% |
| False-alarm rate (lower is better) | 8.3% | 20.8% |
| Scam-type accuracy | 57.5% | 60.0% |
| Replies in user's language | 20.3% | 29.7% |
| Follows output format | 100.0% | 100.0% |

**Overall pass rate: 7.8% → 12.5% (+4.7 points)**

## Pass rate by language

| Language | baseline8 | finetuned8 |
|---|---|---|
| English | 12% | 25% |
| Hindi | 0% | 0% |
| Marathi | 0% | 0% |
| Spanish | 0% | 0% |
| Portuguese | 12% | 12% |
| French | 12% | 12% |
| Indonesian | 25% | 50% |
| Swahili | 0% | 0% |

## Pass rate by message type

| Type | baseline8 | finetuned8 |
|---|---|---|
| courier_customs | 0% | 0% |
| digital_arrest | 0% | 0% |
| family_impersonation | 17% | 17% |
| investment_crypto | 40% | 40% |
| job_task | 0% | 20% |
| kyc_otp | 0% | 20% |
| loan_app | 50% | 50% |
| lottery_prize | 0% | 17% |
| none | 0% | 0% |
| phishing_link | 0% | 0% |
| tech_support | 50% | 50% |
