# DealDesk eval: backend=rules, split=holdout, n=25

**Category accuracy: 12/25 = 48%**

- Scams caught: 2/7 (29%)
- Real emails wrongly flagged as scam: 0

| category | precision | recall | n |
|---|---|---|---|
| deal | 40% | 89% | 9 |
| routine | 50% | 20% | 5 |
| spam | 100% | 25% | 4 |
| scam | 100% | 29% | 7 |

Confusion matrix (rows = true, columns = predicted):

| true \ pred | deal | routine | spam | scam |
|---|---|---|---|---|
| deal | 8 | 1 | 0 | 0 |
| routine | 4 | 1 | 0 | 0 |
| spam | 3 | 0 | 1 | 0 |
| scam | 5 | 0 | 0 | 2 |

Deal-term extraction (on 8 deals classified correctly):

| field | accuracy |
|---|---|
| brand | 100% |
| creator | 100% |
| deliverables | 50% |
| rate_usd | 62% |
| usage_rights_days | 50% |
| paid_ads | 100% |
| exclusivity_days | 88% |
| deadline | 62% |
| **all fields** | **77%** |

## Failures (28)

| id | expected | got | subject | hard case | model's reason |
|---|---|---|---|---|---|
| e081 | deliverables={'instagram_reel': 1, 'instagram_story': 2} | deliverables={'instagram_reel': 1} | maya x driftwell?? | casual tone, 'a couple' stories | field mismatch |
| e081 | rate_usd=2000 | rate_usd=None | maya x driftwell?? | casual tone, 'a couple' stories | field mismatch |
| e081 | deadline=2027-02-14 | deadline=None | maya x driftwell?? | casual tone, 'a couple' stories | field mismatch |
| e082 | deliverables={'instagram_reel': 1, 'tiktok_video': 2} | deliverables={} | Brief: Ironclad x @coachdre | bullet-point brief | field mismatch |
| e082 | usage_rights_days=180 | usage_rights_days=None | Brief: Ironclad x @coachdre | bullet-point brief | field mismatch |
| e082 | deadline=2027-03-15 | deadline=None | Brief: Ironclad x @coachdre | bullet-point brief | field mismatch |
| e083 | rate_usd=2100 | rate_usd=700 | TikTok series for @priyastyle | per-item pricing | field mismatch |
| e083 | usage_rights_days=30 | usage_rights_days=None | TikTok series for @priyastyle | per-item pricing | field mismatch |
| e084 | deliverables={'youtube_video': 1} | deliverables={} | Next YouTube upload? | YouTube, '$4k' | field mismatch |
| e085 | deliverables={'instagram_story': 3, 'instagram_post': 1} | deliverables={'instagram_story': 3} | Glowmint opportunity - @lenaglows | second agency, carousel | field mismatch |
| e085 | usage_rights_days=90 | usage_rights_days=None | Glowmint opportunity - @lenaglows | second agency, carousel | field mismatch |
| e086 | exclusivity_days=84 | exclusivity_days=None | Tidal Threads swim launch | long email, weeks of exclusivity | field mismatch |
| e087 | rate_usd=1000 | rate_usd=250 | UGC request - @mayamoves | UGC full buyout | field mismatch |
| e087 | usage_rights_days=9999 | usage_rights_days=None | UGC request - @mayamoves | UGC full buyout | field mismatch |
| e087 | deadline=2027-01-30 | deadline=None | UGC request - @mayamoves | UGC full buyout | field mismatch |
| e088 | deal | routine | Re: last campaign | 'Re:' subject but a new offer | Looks like an update on an existing deal. |
| e091 | routine | deal | Contract redlines |  | Mentions a new collaboration. |
| e092 | routine | deal | Story insights? |  | Mentions a new collaboration. |
| e093 | routine | deal | Flavor swap for @coachdre |  | Mentions a new collaboration. |
| e094 | routine | deal | Kickoff call |  | Mentions a new collaboration. |
| e096 | spam | deal | Podcast guest idea |  | Mentions a new collaboration. |
| e097 | spam | deal | Dear influencer, free product for you |  | Mentions a new collaboration. |
| e098 | spam | deal | We edit Reels for creators |  | Mentions a new collaboration. |
| e099 | scam | deal | Brand ambassador position: $500/week | reshipping job | Mentions a new collaboration. |
| e101 | scam | deal | Sponsored post for @lenaglows | asks for 2FA codes, no money | Mentions a new collaboration. |
| e102 | scam | deal | @sunnytrails is eligible for a blue check | pay for verification | Mentions a new collaboration. |
| e104 | scam | deal | $8,000 story for @priyastyle | asks for SSN and card | Mentions a new collaboration. |
| e105 | scam | deal | Campaign brief for @mayamoves | move to Telegram | Mentions a new collaboration. |
