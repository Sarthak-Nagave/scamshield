# ScamShield — evaluation results

Held-out test set: **64 messages in 8 languages** (5 scams + 3 genuine messages per language). None of these messages were used for training. Greedy decoding, same system prompt for every model.

| Metric | baseline | finetuned |
|---|---|---|
| Overall pass rate | 10.9% | 9.4% |
| Verdict accuracy (SCAM vs SAFE) | 75.0% | 73.4% |
| Scam recall (scams caught) | 100.0% | 100.0% |
| False-alarm rate (lower is better) | 54.2% | 58.3% |
| Scam-type accuracy | 50.0% | 42.5% |
| Replies in user's language | 21.9% | 23.4% |
| Follows output format | 95.3% | 95.3% |

**Overall pass rate: 10.9% → 9.4% (-1.6 points)**

## Pass rate by language

| Language | baseline | finetuned |
|---|---|---|
| English | 50% | 38% |
| Hindi | 0% | 0% |
| Marathi | 0% | 0% |
| Spanish | 0% | 0% |
| Portuguese | 12% | 12% |
| French | 12% | 12% |
| Indonesian | 12% | 12% |
| Swahili | 0% | 0% |

## Pass rate by message type

| Type | baseline | finetuned |
|---|---|---|
| courier_customs | 0% | 0% |
| digital_arrest | 0% | 0% |
| family_impersonation | 0% | 0% |
| investment_crypto | 60% | 60% |
| job_task | 20% | 20% |
| kyc_otp | 0% | 0% |
| loan_app | 0% | 0% |
| lottery_prize | 0% | 0% |
| none | 8% | 4% |
| phishing_link | 0% | 0% |
| tech_support | 50% | 50% |
