# DealDesk eval: backend=llm, split=dev, n=49

**Category accuracy: 49/49 = 100%**

- Scams caught: 10/10 (100%)
- Real emails wrongly flagged as scam: 0

| category | precision | recall | n |
|---|---|---|---|
| deal | 100% | 100% | 21 |
| routine | 100% | 100% | 8 |
| spam | 100% | 100% | 10 |
| scam | 100% | 100% | 10 |

Confusion matrix (rows = true, columns = predicted):

| true \ pred | deal | routine | spam | scam |
|---|---|---|---|---|
| deal | 21 | 0 | 0 | 0 |
| routine | 0 | 8 | 0 | 0 |
| spam | 0 | 0 | 10 | 0 |
| scam | 0 | 0 | 0 | 10 |

Deal-term extraction (on 21 deals classified correctly):

| field | accuracy |
|---|---|
| brand | 100% |
| creator | 100% |
| deliverables | 100% |
| rate_usd | 100% |
| usage_rights_days | 100% |
| paid_ads | 100% |
| exclusivity_days | 100% |
| deadline | 100% |
| **all fields** | **100%** |

## Failures (0)

| id | expected | got | subject | hard case | model's reason |
|---|---|---|---|---|---|
