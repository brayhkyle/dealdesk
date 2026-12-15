"""Turns a triage result into the checklist a talent manager would run in their head.
Deterministic, so every flag is explainable."""
import json
from pathlib import Path

from .schemas import PERPETUAL, BrandCheck, Email, Flag, Triage

DATA = Path(__file__).resolve().parent.parent / "data"
CREATORS = {c["handle"]: c for c in json.loads((DATA / "creators.json").read_text())["creators"]}


def creator_for(tri: Triage):
    return CREATORS.get(tri.terms.creator) if tri.terms and tri.terms.creator else None


def rate_card_total(creator: dict, deliverables: dict) -> int:
    return sum(creator["rate_card"].get(k, 0) * n for k, n in deliverables.items())


def review(email: Email, check: BrandCheck, tri: Triage) -> list[Flag]:
    flags: list[Flag] = []
    if tri.category == "scam":
        flags.append(Flag(level="stop", text="Likely scam: don't reply, click links, open attachments or send money."))
        flags += [Flag(level="stop", text=s) for s in tri.scam_signals]
        return flags
    if tri.category == "spam":
        return [Flag(level="info", text="Marketing email: safe to archive.")]
    if tri.category == "routine":
        return [Flag(level="info", text="Update on an existing deal: short acknowledgement drafted.")]

    t = tri.terms
    if check.status in ("free_email", "unknown"):
        flags.append(Flag(level="warn", text="Sender isn't a verified brand domain: confirm the brand is real before agreeing."))
    if t is None:
        return flags + [Flag(level="warn", text="No deal terms could be extracted.")]

    d = t.deliverables.model_dump()
    if t.rate_usd is None:
        flags.append(Flag(level="warn", text="No rate stated: ask for budget."))
    elif t.rate_usd == 0:
        flags.append(Flag(level="info", text="Gifting only (no fee)."))
    if t.deliverables.total() == 0 and t.rate_usd != 0:
        flags.append(Flag(level="warn", text="Deliverables aren't specified."))
    if t.usage_rights_days is None and t.rate_usd != 0:
        flags.append(Flag(level="info", text="Usage rights not stated: confirm it's organic posting only."))
    if t.deadline is None and t.rate_usd != 0:
        flags.append(Flag(level="info", text="No posting deadline given."))

    creator = creator_for(tri)
    if creator and t.rate_usd:
        card = rate_card_total(creator, d)
        if card and t.rate_usd < card:
            pct = round(100 * (card - t.rate_usd) / card)
            flags.append(Flag(level="warn", text=f"Offer ${t.rate_usd:,} is {pct}% below {creator['handle']}'s rate card "
                                                  f"(${card:,} for these deliverables)."))
        elif card:
            flags.append(Flag(level="info", text=f"Offer meets {creator['handle']}'s rate card (${card:,})."))
    if creator and t.usage_rights_days and t.usage_rights_days > creator["usage_included_days"]:
        span = "perpetual" if t.usage_rights_days >= PERPETUAL else f"{t.usage_rights_days}-day"
        flags.append(Flag(level="warn", text=f"Asks for {span} usage; rate card includes {creator['usage_included_days']} "
                                             "days. Quote a usage fee."))
    if t.paid_ads:
        flags.append(Flag(level="warn", text="Wants paid-ad permissions (whitelisting/Spark Ads): price separately."))
    if t.exclusivity_days:
        flags.append(Flag(level="warn", text=f"{t.exclusivity_days}-day exclusivity blocks competing deals: price it in."))
    return flags


def template_draft(email: Email, tri: Triage, flags: list[Flag]) -> str | None:
    """Rules-backend reply: fill-in-the-blanks, no AI."""
    if tri.category in ("spam", "scam"):
        return None
    name = email.sender.split("<")[0].strip().split(" ")[0] or "there"
    if tri.category == "routine":
        return f"Hi {name},\n\nThanks for the update, noted on our side. We'll follow up if anything else is needed.\n\n[Your name]"
    t = tri.terms
    handle = t.creator if t and t.creator else "our creator"
    creator = creator_for(tri)
    asks = []
    if t:
        if t.rate_usd is None:
            asks.append("What budget do you have in mind?")
        elif creator and t.rate_usd:
            card = rate_card_total(creator, t.deliverables.model_dump())
            if card > t.rate_usd:
                asks.append(f"For these deliverables, {handle}'s rate is ${card:,}.")
        if t.deliverables.total() == 0 and t.rate_usd != 0:
            asks.append("Which deliverables are you looking for?")
        if creator and t.usage_rights_days and t.usage_rights_days > creator["usage_included_days"]:
            asks.append(f"The rate includes {creator['usage_included_days']} days of usage; longer usage is quoted separately.")
        if t.paid_ads:
            asks.append("Paid-ad permissions (whitelisting / Spark Ads) are priced separately.")
        if t.exclusivity_days:
            asks.append("Could you share which competitors the exclusivity covers? It's priced separately.")
        if t.deadline is None and t.rate_usd != 0:
            asks.append("What's the target go-live date?")
    asks = [f"- {a}" for a in asks]
    ask_block = ("\n\nBefore we confirm, a few points:\n" + "\n".join(asks)) if asks else ""
    return (f"Hi {name},\n\nThanks for reaching out about {handle}. They're interested!{ask_block}\n\n"
            f"Best,\n[Your name], on behalf of {handle}")
