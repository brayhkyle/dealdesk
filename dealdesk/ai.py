"""LLM backend: triage + extraction in one structured call, then a reply draft."""
import json

from . import llm, review
from .schemas import BrandCheck, Email, Flag, Triage

TRIAGE_SYSTEM = """You are the inbox teammate for a talent manager at a creator marketing agency.
The agency represents fitness, lifestyle, beauty and fashion creators and handles their brand deals.
Every incoming email must be sorted into exactly one category:

- deal: a NEW offer or inquiry for a creator to do paid or gifted brand work. Includes small brands
  writing from personal Gmail and agencies writing on behalf of a brand.
- routine: an update on an EXISTING deal (approvals, payment confirmations, schedule changes,
  paperwork, shipping). Mentioning money does not make it a deal.
- spam: marketing or sales pitches aimed at creators (growth services, newsletters, paid platforms,
  discount-code "ambassador" programs that pay nothing). Using words like "paid collab" does not make it a deal.
  Mass gifting blasts are spam too: free product for anyone who posts and tags the brand, written to a generic
  "influencer" or "creator" and naming none of our creators. A gifting offer to a named creator is a deal.
- scam: an attempt to steal money, credentials or access. Red flags: a domain that imitates a real
  brand, a known brand writing from a free email address, a Reply-To that goes somewhere else,
  any request for the creator to pay (fees, deposits, starter kits, crypto), check-overpayment schemes,
  requests for passwords or bank logins, login links off the brand's real domain, and executable or
  zip attachments. A scam can be polite and contain a realistic offer; one strong red flag is enough.

You also get a SENDER CHECK computed by code. Treat its domain facts as reliable evidence,
but note that a free email or unknown domain alone is common for small honest brands.

For deals, fill in the terms exactly as stated. Do not guess: leave a field null if the email doesn't say it.
Gifting-only offers have rate_usd 0. If two dates are given, the deadline is the go-live/posting date.
The brand is the company paying, not the agency sending the email."""

DRAFT_SYSTEM = """You write email replies for a creator's talent manager. Plain text with no Markdown
(no **bold** or # headings; simple "- " lists are fine), under 140 words, friendly and businesslike.
Write only the email body, starting with the greeting: no Subject line.
Never invent facts, numbers or commitments that aren't in the notes.
Sign off as "[Your name], on behalf of {creator}"."""


def triage(email: Email, check: BrandCheck) -> Triage:
    user = (
        f"SENDER CHECK (from code):\n{check.model_dump_json(indent=2, exclude={'web_summary'})}\n"
        + (f"Brand website summary: {check.web_summary}\n" if check.web_summary else "")
        + f"\nEMAIL\nFrom: {email.sender}\n"
        + (f"Reply-To: {email.reply_to}\n" if email.reply_to else "")
        + f"Subject: {email.subject}\n\n{email.body}"
    )
    result = llm.structured(TRIAGE_SYSTEM, user, Triage)
    if result.category != "deal":
        result.terms = None
    return result


def draft(email: Email, tri: Triage, flags: list[Flag], creator: dict | None) -> str | None:
    if tri.category in ("spam", "scam"):
        return None
    # Routine emails have no terms, so fall back to the first roster creator the email mentions.
    email_text = f"{email.subject} {email.body}".lower()
    handle = ((tri.terms.creator if tri.terms else None)
              or next((h for h in review.CREATORS if h.lower() in email_text), None)
              or "the creator")
    notes = {
        "category": tri.category,
        "terms": tri.terms.model_dump() if tri.terms else None,
        "talent_manager_notes": [f.text for f in flags],
        "creator_rate_card_usd": creator["rate_card"] if creator else None,
    }
    goal = ("Thank them, say the creator is interested, and ask for or counter on every point in the notes. "
            "If the offer is below the rate card, counter at the rate card total."
            if tri.category == "deal" else "Give a short, helpful acknowledgement that handles what they asked.")
    user = (f"Email from {email.sender}\nSubject: {email.subject}\n\n{email.body}\n\n"
            f"NOTES:\n{json.dumps(notes, indent=2)}\n\nGOAL: {goal}")
    return llm.text(DRAFT_SYSTEM.format(creator=handle), user)
