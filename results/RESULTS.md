# ScamShield — evaluation results

Held-out test set: **64 messages in 8 languages** (5 scams + 3 genuine messages per language). None of these messages were used for training. Greedy decoding, same system prompt for every model.

| Metric | baseline8 | finetuned_v2 |
|---|---|---|
| Overall pass rate | 7.8% | 79.7% |
| Verdict accuracy (SCAM vs SAFE) | 96.9% | 95.3% |
| Scam recall (scams caught) | 100.0% | 100.0% |
| False-alarm rate (lower is better) | 8.3% | 0.0% |
| Scam-type accuracy | 57.5% | 82.5% |
| Replies in user's language | 20.3% | 95.3% |
| Follows output format | 100.0% | 95.3% |

**Overall pass rate: 7.8% → 79.7% (+71.9 points)**

## Pass rate by language

| Language | baseline8 | finetuned_v2 |
|---|---|---|
| English | 12% | 88% |
| Hindi | 0% | 62% |
| Marathi | 0% | 62% |
| Spanish | 0% | 88% |
| Portuguese | 12% | 88% |
| French | 12% | 100% |
| Indonesian | 25% | 100% |
| Swahili | 0% | 50% |

## Pass rate by message type

| Type | baseline8 | finetuned_v2 |
|---|---|---|
| courier_customs | 0% | 100% |
| digital_arrest | 0% | 100% |
| family_impersonation | 17% | 67% |
| investment_crypto | 40% | 60% |
| job_task | 0% | 100% |
| kyc_otp | 0% | 100% |
| loan_app | 50% | 100% |
| lottery_prize | 0% | 83% |
| none | 0% | 75% |
| phishing_link | 0% | 50% |
| tech_support | 50% | 100% |
