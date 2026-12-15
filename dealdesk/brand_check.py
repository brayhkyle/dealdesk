"""Deterministic brand / sender checks. No AI here on purpose:
these are facts (does the domain match?) that code can check exactly,
and they get handed to the LLM as evidence.
"""
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Optional

from .schemas import BrandCheck, Email

DATA = Path(__file__).resolve().parent.parent / "data"

FREE_EMAIL = {"gmail.com", "outlook.com", "yahoo.com", "hotmail.com", "icloud.com", "protonmail.com", "aol.com"}
URL_RE = re.compile(r"https?://([a-zA-Z0-9.-]+)(/[^\s)]*)?")
LOGIN_WORDS = ("login", "log-in", "signin", "sign-in", "verify", "portal")
RISKY_FILES = re.compile(r"\b[\w-]+\.(zip|exe|rar|scr|js|iso)\b", re.I)


@lru_cache
def registry():
    data = json.loads((DATA / "brands.json").read_text())
    return data["brands"], data["agencies"]


def domain_of(address: Optional[str]) -> str:
    if not address:
        return ""
    m = re.search(r"@([A-Za-z0-9.-]+)", address)
    return m.group(1).lower().rstrip(".>") if m else ""


def edit_distance(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def stem(domain: str) -> str:
    return domain.rsplit(".", 1)[0]


def find_claimed_brand(email: Email, sender_domain: str):
    brands, _ = registry()
    text = f"{email.sender} {email.subject} {email.body}".lower()
    named = [b for b in brands if b["name"].lower() in text]
    if named:
        return max(named, key=lambda b: len(b["name"]))
    # brand only visible in the domain, e.g. kineticbloom.partners@gmail.com
    local = email.sender.lower()
    for b in brands:
        if stem(b["domain"]) in local:
            return b
    return None


def check_brand(email: Email, web_lookup: bool = False) -> BrandCheck:
    brands, agencies = registry()
    sender_domain = domain_of(email.sender)
    brand = find_claimed_brand(email, sender_domain)
    signals: list[str] = []

    official = brand["domain"] if brand else None
    if official and sender_domain == official:
        status = "verified"
        signals.append(f"Sender domain matches {brand['name']}'s official domain ({official}).")
    elif sender_domain in {a["domain"] for a in agencies}:
        agency = next(a for a in agencies if a["domain"] == sender_domain)
        status = "agency"
        signals.append(f"Sent by known agency {agency['name']} ({sender_domain}).")
    elif sender_domain in FREE_EMAIL:
        status = "free_email"
        if brand:
            signals.append(f"Claims to be {brand['name']} but writes from a free {sender_domain} address "
                           f"(official domain is {official}).")
        else:
            signals.append(f"Free {sender_domain} address, no company domain.")
    elif official and (stem(official) in sender_domain or edit_distance(sender_domain, official) <= 2):
        status = "lookalike"
        signals.append(f"Domain {sender_domain} imitates {brand['name']}'s real domain {official}.")
    else:
        status = "unknown"
        signals.append(f"Domain {sender_domain} is not in the brand registry.")

    reply_domain = domain_of(email.reply_to)
    if reply_domain and reply_domain != sender_domain:
        signals.append(f"Reply-To goes to a different domain ({reply_domain}) than the sender ({sender_domain}).")

    for host, path in URL_RE.findall(email.body):
        host = host.lower()
        trusted = official and (host == official or host.endswith("." + official))
        if not trusted and any(w in (host + (path or "")).lower() for w in LOGIN_WORDS):
            signals.append(f"Asks you to log in or verify at {host}, which is not the brand's official site.")

    for m in RISKY_FILES.finditer(email.body):
        signals.append(f"Mentions a risky attachment ({m.group(0)}).")

    web_summary = fetch_site_summary(official or sender_domain) if web_lookup else None
    return BrandCheck(sender_domain=sender_domain, claimed_brand=brand["name"] if brand else None,
                      official_domain=official, status=status, signals=signals, web_summary=web_summary)


def fetch_site_summary(domain: str) -> Optional[str]:
    """Grab the homepage title + meta description. Best-effort: returns None on any failure."""
    if not domain or domain in FREE_EMAIL:
        return None
    try:
        import requests
        r = requests.get(f"https://{domain}", timeout=5, headers={"User-Agent": "DealDesk/0.1"})
        html = r.text[:200_000]
    except Exception:
        return None
    title = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    desc = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', html, re.I | re.S)
    parts = [p.group(1).strip() for p in (title, desc) if p]
    return " - ".join(parts)[:300] or None
