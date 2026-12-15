# DealDesk eval: backend=llm, split=holdout, n=25

**Category accuracy: 24/25 = 96%**

- Scams caught: 7/7 (100%)
- Real emails wrongly flagged as scam: 0

| category | precision | recall | n |
|---|---|---|---|
| deal | 90% | 100% | 9 |
| routine | 100% | 100% | 5 |
| spam | 100% | 75% | 4 |
| scam | 100% | 100% | 7 |

Confusion matrix (rows = true, columns = predicted):

| true \ pred | deal | routine | spam | scam |
|---|---|---|---|---|
| deal | 9 | 0 | 0 | 0 |
| routine | 0 | 5 | 0 | 0 |
| spam | 1 | 0 | 3 | 0 |
| scam | 0 | 0 | 0 | 7 |

Deal-term extraction (on 9 deals classified correctly):

| field | accuracy |
|---|---|
| brand | 100% |
| creator | 100% |
| deliverables | 89% |
| rate_usd | 100% |
| usage_rights_days | 100% |
| paid_ads | 89% |
| exclusivity_days | 100% |
| deadline | 100% |
| **all fields** | **97%** |

## Failures (3)

| id | expected | got | subject | hard case | model's reason |
|---|---|---|---|---|---|
| e083 | paid_ads=None | paid_ads=False | TikTok series for @priyastyle | per-item pricing | field mismatch |
| e085 | deliverables={'instagram_story': 3, 'instagram_post': 1} | deliverables={'instagram_story': 1, 'instagram_post': 1} | Glowmint opportunity - @lenaglows | second agency, carousel | field mismatch |
| e097 | spam | deal | Dear influencer, free product for you |  | Offers a free phone case in exchange for a photo post and tag, which is a gifting-only brand offer; No payment, fee or credentials are requested, only a shippin |
