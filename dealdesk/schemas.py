"""Data shapes shared by every part of DealDesk.

Using Pydantic models means the LLM is forced to answer in a fixed shape
(the API's structured outputs constrain it to the model's JSON schema), and the eval can compare
fields one by one.
"""
from typing import Literal, Optional

from pydantic import BaseModel, Field

Category = Literal["deal", "routine", "spam", "scam"]

PERPETUAL = 9999  # usage_rights_days value meaning "forever"


class Email(BaseModel):
    id: str = "adhoc"
    sender: str = Field(description="Full From header, e.g. 'Jordan Lee <jordan@brand.com>'")
    reply_to: Optional[str] = None
    subject: str = ""
    body: str


class Deliverables(BaseModel):
    instagram_reel: int = 0
    instagram_story: int = Field(0, description="Instagram Story frames, each frame counted separately: "
                                                "'4 story frames', 'a story sequence of 4 frames' and '4 stories' are all 4.")
    instagram_post: int = Field(0, description="In-feed posts. A carousel counts as 1 post.")
    tiktok_video: int = 0
    youtube_video: int = 0
    ugc_video: int = 0

    def total(self) -> int:
        return sum(self.model_dump().values())


class DealTerms(BaseModel):
    brand: Optional[str] = Field(None, description="The brand paying for the content (not the agency sending it).")
    creator: Optional[str] = Field(None, description="Creator handle including @, e.g. '@mayamoves'.")
    deliverables: Deliverables = Field(default_factory=Deliverables)
    rate_usd: Optional[int] = Field(None, description="Total fee in USD. 0 for gifting-only. null if not stated.")
    usage_rights_days: Optional[int] = Field(
        None, description=f"Length of usage rights in days (3 months = 90, 1 year = 365, perpetual = {PERPETUAL}). null if not mentioned.")
    paid_ads: Optional[bool] = Field(
        None, description="true if they want whitelisting / Spark Ads / partnership ads. null if not mentioned.")
    exclusivity_days: Optional[int] = Field(None, description="Exclusivity length in days. null if not mentioned.")
    deadline: Optional[str] = Field(None, description="Go-live / posting deadline as YYYY-MM-DD. null if none.")


class Triage(BaseModel):
    category: Category
    confidence: float = Field(ge=0, le=1)
    reasons: list[str] = Field(description="1-3 short reasons for the category, citing evidence from the email.")
    scam_signals: list[str] = Field(default_factory=list, description="Specific red flags found, empty if none.")
    terms: Optional[DealTerms] = Field(None, description="Only for category 'deal'.")


class BrandCheck(BaseModel):
    sender_domain: str
    claimed_brand: Optional[str] = None
    official_domain: Optional[str] = None
    status: Literal["verified", "agency", "lookalike", "free_email", "unknown"]
    signals: list[str] = Field(default_factory=list)
    web_summary: Optional[str] = None


class Flag(BaseModel):
    level: Literal["info", "warn", "stop"]
    text: str


class Result(BaseModel):
    email: Email
    brand_check: BrandCheck
    triage: Triage
    flags: list[Flag] = Field(default_factory=list)
    draft: Optional[str] = None
    backend: str
