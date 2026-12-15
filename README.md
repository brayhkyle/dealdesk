# 📬 DealDesk

**An AI inbox teammate for creator talent managers.** Paste in a brand email and DealDesk:

1. **Sorts it** as a new deal, a routine update, spam or a scam, and says why.
2. **Checks the sender**: does the domain match the brand's real one, or imitate it? Is it a known agency? Does the Reply-To or a login link go somewhere else?
3. **Pulls out the deal terms**: brand, creator, deliverables, fee, usage rights, paid-ad permissions, exclusivity and go-live date.
4. **Runs the talent manager's checklist**: missing terms, an offer below the creator's rate card, usage beyond what's included, and exclusivity that needs pricing.
5. **Drafts the reply** (a counteroffer, a question or an acknowledgement). Scams get no reply. Nothing sends automatically: a human approves and it's logged to a small CRM.

![DealDesk catching a lookalike-domain scam](docs/screenshot-scam.png)

## Measured, not just demoed

There are 113 labeled emails, all made up (fictional brands and creators, no real data):

| split | n | what it is |
|---|---|---|
| dev | 49 | 41 generated from templates, used while building, plus 8 added after the first AI holdout run (see below) |
| test | 39 | generated from the same templates, for checking regressions |
| **holdout** | **25** | **hand-written after the baseline was built.** Messy phrasing, bullet briefs, per-item pricing, legit emails that use scary words, and scams that never ask for money. Scored once with the AI; the prompt was changed after that run, so it is no longer a clean test of the current prompt |

Two engines run on the same pipeline:

| engine | holdout accuracy | holdout scams caught | real emails flagged as scam | deal fields correct |
|---|---|---|---|---|
| Rules baseline (regex, no AI) | **48%** (12/25) | **2 / 7** | 0 | 77% |
| AI (`claude-sonnet-5-5`, original prompt) | **96%** (24/25) | **7 / 7** | 0 | 97% |

The rules baseline scores 100% on the template data and 48% on the hand-written emails. That gap is the reason for the holdout set: template data only tells you that you matched your own templates. The AI was run once on the holdout, with the prompt unchanged since it was written. Full reports, confusion matrices and every failure are in [`eval/`](eval/).

**What the AI got wrong on holdout (3 of 97 scored items: 25 categories plus 8 fields on each of 9 deals):**
- **e097, mass gifting email sorted as a deal instead of spam.** "Dear influencer, free phone case, just post and tag us." My prompt says gifted work counts as a deal and never separates a one-to-one gifting offer from a mass blast, so the model followed my rule. It was also its least confident answer (0.6; every other answer was 0.9 or above).
- **e085, "3 story frames" counted as 1 story.** My schema never defines whether a story means one frame, so the model guessed. This one matters most, because the deliverable count feeds the rate-card check.
- **e083, "30 days organic only" read as `paid_ads=false`; the label says "not mentioned."** This is arguably a labelling question rather than a model mistake.

25 emails is a small sample: one more miss would make it 92%.

**What I changed after seeing those failures (tuned on dev only):**
- The template dev set scored 100% with the original prompt, so it couldn't show the problems. I added 8 dev emails ([`data/dev_extra.py`](data/dev_extra.py)): 3 mass gifting blasts, 2 real gifting offers to a named creator (which must stay deals), and 3 story-frame counts. With the original prompt, 2 of the 3 blasts were sorted as deals and "4 story frames" became 1.
- Fixes: the schema now says each Story frame counts separately and a carousel is 1 post. The prompt now says a free-product blast written to a generic "influencer" and naming none of our creators is spam, while a gifting offer to a named creator is a deal.
- Result: dev 49/49 and test 39/39 (both 100%; test was 100% before too, so no regressions). The 96% above is from the original prompt. I did not re-score the old holdout after the fix. The next honest number needs new hand-written holdout emails.
- The "organic only" labelling question (e083) is still open. I haven't changed that label.
- I also fixed the eval cache key, which ignored the output schema. A schema-only change would have silently reused old answers.

**A bug found and fixed along the way:** the first AI run crashed. My code forced Claude to answer through a tool (`tool_choice`), which the current model no longer accepts. I switched to the API's structured outputs (`client.messages.parse` with the Pydantic model). The same model change meant reply drafts hit the old 600-token limit and stopped mid-sentence, because the model's thinking counts toward that limit. The limit is now raised, and a cut-off reply raises an error instead of being shown.

## How it works

```
email ──► brand_check.py (code: domain facts, lookalikes, links, attachments)
              │ evidence
              ▼
          ai.py  (Claude with structured outputs: the answer must match the Triage schema)
          rules.py (regex baseline, same output shape)
              │ Triage(category, reasons, scam_signals, DealTerms)
              ▼
          review.py (code: rate card, usage, exclusivity, missing terms → checklist)
              ▼
          draft (Claude or template) ──► human approves ──► crm.py (SQLite)
```

Design choices:
- **Code checks facts, the LLM makes judgment calls.** Domain matching is exact work, so code does it and hands the result to the model as evidence. Deciding whether a polite email is really a scam is a judgment call, so the model does it.
- **Structured outputs.** The API constrains the model's answer to the `Triage` schema, so every answer parses and every field can be scored.
- **The rate-card check is deterministic.** Pricing shouldn't depend on what the model happens to say on a given run, so "the offer is 50% below the rate card" always comes from arithmetic.
- **A human approves every send.** Drafts are suggestions, never sent automatically.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # then paste your Anthropic API key into .env

streamlit run app.py                                     # the demo UI
python eval/run_eval.py --backend rules --split holdout  # baseline score (no key needed)
python eval/run_eval.py --backend llm --split holdout    # AI score
python -m pytest -q                                      # tests (no key needed)
```

The rules engine and the tests work without an API key. LLM eval results are cached in `eval/cache/`, so re-running only costs money after you change the prompt, model or schema. If you change anything else about the call (for example `max_tokens`), delete `eval/cache/` first, or old answers will be reused.

## Project layout

```
app.py                 Streamlit UI (Inbox / CRM / Accuracy tabs)
dealdesk/schemas.py    Pydantic models: Email, DealTerms, Triage, BrandCheck, Result
dealdesk/brand_check.py  sender + link + attachment checks, optional live website lookup
dealdesk/ai.py         Claude prompts for triage and reply drafting
dealdesk/llm.py        API wrapper (structured outputs + plain-text drafts)
dealdesk/rules.py      no-AI baseline
dealdesk/review.py     talent-manager checklist + template replies
dealdesk/crm.py        SQLite log of emails and brands
data/                  brand registry, creator roster, dataset generator, hand-written holdout, extra dev cases
eval/run_eval.py       accuracy, per-class precision/recall, confusion matrix, failure list
tests/                 unit tests incl. a fake LLM client (no network)
```

## Known limits / next steps

- The brand registry is a hand-made list. In production it would be the agency's CRM, plus domain-age (WHOIS) and MX-record checks.
- The holdout set has 25 emails, which is too few for precise numbers. More hand-labeled examples, ideally reviewed by a talent manager, would come next.
- Low-confidence answers should go to a human. The one wrong category on holdout was also the model's only answer below 0.9 confidence.
- Write a fresh hand-written holdout set to measure the story-frame and mass-gifting fixes honestly.
- Creator matching (which roster creator fits a brand that didn't name anyone) and stalled-deal follow-ups are natural next features.
- Gmail integration would replace copy-paste.

Built with Claude Code. I've read, run and tested the generated code. See `tests/` and `eval/`.
