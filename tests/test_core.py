import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dealdesk import ai, crm, llm, rules  # noqa: E402
from dealdesk.brand_check import check_brand  # noqa: E402
from dealdesk.pipeline import process  # noqa: E402
from dealdesk.schemas import DealTerms, Email, Triage  # noqa: E402


def email(sender, body="hi", subject="", reply_to=None):
    return Email(sender=sender, body=body, subject=subject, reply_to=reply_to)


# ------------------------------------------------------------------- dataset
def test_dataset_labels_are_valid():
    rows = [json.loads(l) for l in (ROOT / "data" / "emails.jsonl").open()]
    assert len({r["id"] for r in rows}) == len(rows)
    for r in rows:
        assert r["label"]["category"] in ("deal", "routine", "spam", "scam")
        assert r["split"] in ("dev", "test", "holdout")
        if r["label"]["category"] == "deal":
            DealTerms.model_validate(r["label"]["terms"])


# --------------------------------------------------------------- brand check
def test_verified_sender():
    assert check_brand(email("A <a@kineticbloom.com>", "Kinetic Bloom here")).status == "verified"


def test_near_identical_domain_is_lookalike():
    bc = check_brand(email("G <g@kineticbloom.co>", "Kinetic Bloom here"))
    assert bc.status == "lookalike" and bc.official_domain == "kineticbloom.com"


def test_agency_and_free_email():
    assert check_brand(email("M <m@brightlinemedia.com>", "for Halo Fuel")).status == "agency"
    bc = check_brand(email("x <halofuel.team@gmail.com>", "Halo Fuel offer"))
    assert bc.status == "free_email" and "Claims to be Halo Fuel" in bc.signals[0]


def test_reply_to_and_login_link_signals():
    bc = check_brand(email("J <j@sorahydrate.com>", "Sora Hydration. Log in: https://evil.net/login",
                           reply_to="pay@protonmail.com"))
    text = " ".join(bc.signals)
    assert "Reply-To" in text and "evil.net" in text


# --------------------------------------------------------------------- rules
def test_rate_and_usage_parsing():
    e = email("a <a@lumenskin.com>", "Lumen Skin would love 1 IG Reel for $1.5K with 12 months of usage rights. "
                                     "Content needs to go live by March 3, 2027. @lenaglows")
    t = rules.extract_terms(e, check_brand(e))
    assert (t.rate_usd, t.usage_rights_days, t.deadline, t.deliverables.instagram_reel) == (1500, 365, "2027-03-03", 1)


# ------------------------------------------------- LLM plumbing (no network)
class FakeClient:
    def __init__(self, payload):
        self.payload = payload
        self.messages = self
        self.calls = []

    def parse(self, **kw):  # structured outputs: the SDK returns a validated model instance
        self.calls.append(kw)
        parsed = None if self.payload is None else kw["output_format"].model_validate(self.payload)
        return SimpleNamespace(parsed_output=parsed, stop_reason="refusal" if parsed is None else "end_turn")

    def create(self, **kw):  # plain text, used for reply drafts
        self.calls.append(kw)
        return SimpleNamespace(content=[SimpleNamespace(type="text", text="Hi! Thanks for reaching out.")],
                               stop_reason="end_turn")


def test_structured_raises_when_no_output(monkeypatch):
    monkeypatch.setattr(llm, "_client", FakeClient(None))
    with pytest.raises(RuntimeError, match="refusal"):
        llm.structured("sys", "user", Triage)


def test_llm_triage_parses_tool_output(monkeypatch):
    fake = FakeClient({"category": "scam", "confidence": 0.95, "reasons": ["lookalike domain"],
                       "scam_signals": ["domain imitates brand"], "terms": {"brand": "X"}})
    monkeypatch.setattr(llm, "_client", fake)
    tri = ai.triage(email("g <g@kineticbloom.co>", "Kinetic Bloom"), check_brand(email("g <g@kineticbloom.co>")))
    assert tri.category == "scam" and tri.terms is None  # terms dropped for non-deals
    assert fake.calls[0]["output_format"] is Triage
    assert "SENDER CHECK" in fake.calls[0]["messages"][0]["content"]


def test_routine_draft_signs_for_creator_named_in_email(monkeypatch):
    fake = FakeClient(None)
    monkeypatch.setattr(llm, "_client", fake)
    tri = Triage(category="routine", confidence=0.9, reasons=["date change"])
    ai.draft(email("t <t@halofuel.co>", "Can @lenaglows post on the 14th instead?"), tri, [], None)
    assert "on behalf of @lenaglows" in fake.calls[0]["system"]


def test_full_pipeline_llm_backend(monkeypatch, tmp_path):
    fake = FakeClient({"category": "deal", "confidence": 0.9, "reasons": ["new offer"], "scam_signals": [],
                       "terms": {"brand": "Halo Fuel", "creator": "@mayamoves", "deliverables": {"instagram_reel": 1},
                                 "rate_usd": 900, "usage_rights_days": 90}})
    monkeypatch.setattr(llm, "_client", fake)
    res = process(email("a <a@halofuel.co>", "Halo Fuel: 1 reel for @mayamoves"), backend="llm")
    texts = " ".join(f.text for f in res.flags)
    assert "50% below" in texts  # Maya's reel rate is $1,800
    assert "usage fee" in texts and res.draft
    assert "on behalf of @mayamoves" in fake.calls[-1]["system"]  # sign-off uses the creator's handle
    crm.save(res, path=tmp_path / "t.db")
    assert crm.rows("emails", path=tmp_path / "t.db")[0]["category"] == "deal"


def test_rules_pipeline_end_to_end():
    res = process(email("Grace <g@kineticbloom.co>", "Kinetic Bloom: log in at https://creators.kineticbloom.co/login"),
                  backend="rules")
    assert res.triage.category == "scam" and res.draft is None
