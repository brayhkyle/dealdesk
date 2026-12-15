"""Baseline: plain if-statements and regexes, no AI.

This exists so the eval has something to beat. If the LLM version isn't
clearly better than this, the LLM isn't earning its cost.
"""
import json
import re
from pathlib import Path
from typing import Optional

from .schemas import PERPETUAL, BrandCheck, DealTerms, Deliverables, Email, Triage

DATA = Path(__file__).resolve().parent.parent / "data"
ROSTER = [c["handle"] for c in json.loads((DATA / "creators.json").read_text())["creators"]]

NUM = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "six": 6, "twelve": 12}
COUNT = r"(\d+|an?|one|two|three|four)"
DELIV_PATTERNS = {
    "instagram_reel": COUNT + r"\s+(?:instagram\s+|ig\s+)?reels?\b",
    "instagram_story": COUNT + r"\s+(?:instagram\s+|ig\s+)?stor(?:y|ies)\b",
    "instagram_post": COUNT + r"\s+(?:in-feed\s+instagram|ig\s+carousel|instagram)\s+posts?\b",
    "tiktok_video": COUNT + r"\s+tiktok(?:s|\s+videos?)?\b",
    "youtube_video": COUNT + r"\s+(?:dedicated\s+)?youtube\s+(?:integrations?|videos?)\b",
    "ugc_video": COUNT + r"\s+ugc\s+(?:videos?|clips?)\b",
}
MONTHS = ["january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december"]

SCAM_WORDS = [r"\bfee\b", r"\bdeposit\b(?! it)", r"\bzelle\b", r"gift card", r"\busdt\b", r"\bcrypto",
              r"bank login", r"password", r"credentials", r"purchase the", r"starter kit", r"keep \$",
              r"24 hours", r"permanently disabled", r"suspended", r"run the viewer"]
SPAM_WORDS = [r"unsubscribe", r"/month", r"per month", r"guaranteed", r"webinar", r"% off",
              r"free trial", r"try free", r"first month free", r"selected for our ambassador"]
ROUTINE_WORDS = [r"invoice", r"payment of", r"tracking", r"reminder", r"approved", r"w-9",
                 r"posting date", r"shipped", r"caption", r"signed contract", r"net-30"]


def _n(s: str) -> int:
    return int(s) if s.isdigit() else NUM.get(s.lower(), 1)


def _count(patterns, text):
    return sum(1 for p in patterns if re.search(p, text, re.I))


def to_days(n: int, unit: str) -> int:
    unit = unit.lower()
    if unit.startswith("year") or (unit.startswith("month") and n == 12):
        return 365 * (n // 12 if unit.startswith("month") else n)
    return n * (30 if unit.startswith("month") else 1)


def extract_terms(email: Email, check: BrandCheck) -> DealTerms:
    t = email.body
    low = t.lower()

    deliv = Deliverables()
    for key, pat in DELIV_PATTERNS.items():
        m = re.search(pat, t, re.I)
        if m:
            setattr(deliv, key, _n(m.group(1)))

    rate: Optional[int] = None
    if re.search(r"no payment|gifted|gifting", low):
        rate = 0
    else:
        m = re.search(r"\$\s?([\d,]+(?:\.\d+)?)\s?([kK])?\b|([\d,]+)\s?USD", t)
        if m:
            if m.group(3):
                rate = int(m.group(3).replace(",", ""))
            else:
                val = float(m.group(1).replace(",", ""))
                rate = int(val * 1000) if m.group(2) else int(val)

    usage = None
    if "perpetu" in low:
        usage = PERPETUAL
    else:
        m = re.search(r"(\d+|one|two|three|six|twelve)[\s-]*(day|month|year)s?\s+of\s+usage", low) or \
            re.search(r"usage rights for\s+(\d+|one|two|three|six|twelve)\s+(day|month|year)s?", low)
        if m:
            usage = to_days(_n(m.group(1)), m.group(2))

    excl = None
    m = re.search(r"(\d+)[\s-]*(day|month)s?\s+(?:of\s+)?(?:category\s+)?exclusivity", low) or \
        re.search(r"exclusivity\s+(?:in our category\s+)?for\s+(\d+|one|two|three)\s+(day|month)s?", low)
    if m:
        excl = to_days(_n(m.group(1)), m.group(2))

    paid_ads = True if re.search(r"whitelist|spark ads?|partnership ad", low) else None

    deadline = None
    m = re.search(r"go live by\s+(\d{4}-\d{2}-\d{2}|[a-z]+ \d{1,2}, \d{4})", low)
    if m:
        d = m.group(1)
        if re.match(r"\d{4}-", d):
            deadline = d
        else:
            mon, day, year = re.match(r"([a-z]+) (\d{1,2}), (\d{4})", d).groups()
            if mon in MONTHS:
                deadline = f"{year}-{MONTHS.index(mon) + 1:02d}-{int(day):02d}"

    handles = re.findall(r"@[a-z0-9_.]+[a-z0-9_]", f"{email.subject} {t}".lower())
    creator = next((h for h in handles if h in ROSTER), handles[0] if handles else None)

    return DealTerms(brand=check.claimed_brand, creator=creator, deliverables=deliv, rate_usd=rate,
                     usage_rights_days=usage, paid_ads=paid_ads, exclusivity_days=excl, deadline=deadline)


def triage(email: Email, check: BrandCheck) -> Triage:
    text = f"{email.subject}\n{email.body}"
    signals = [s for s in check.signals if "Sender domain matches" not in s and "known agency" not in s
               and "not in the brand registry" not in s and "no company domain" not in s]

    scam_score = 2 * len(signals) + _count(SCAM_WORDS, text)
    if scam_score >= 2:
        return Triage(category="scam", confidence=0.6, reasons=["Matched scam rules."], scam_signals=signals)
    if _count(SPAM_WORDS, text) >= 1:
        return Triage(category="spam", confidence=0.6, reasons=["Matched marketing/spam phrases."])
    if email.subject.lower().startswith("re:") or _count(ROUTINE_WORDS, text) >= 1:
        return Triage(category="routine", confidence=0.6, reasons=["Looks like an update on an existing deal."])
    return Triage(category="deal", confidence=0.6, reasons=["Mentions a new collaboration."],
                  terms=extract_terms(email, check))
