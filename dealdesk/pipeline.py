"""One function the UI, the eval and the CLI all call."""
from . import review, rules
from .brand_check import check_brand
from .schemas import Email, Result


def process(email: Email, backend: str = "llm", web_lookup: bool = False, with_draft: bool = True) -> Result:
    check = check_brand(email, web_lookup=web_lookup)
    if backend == "llm":
        from . import ai
        tri = ai.triage(email, check)
    elif backend == "rules":
        tri = rules.triage(email, check)
    else:
        raise ValueError(f"unknown backend {backend!r}")

    flags = review.review(email, check, tri)
    draft = None
    if with_draft:
        if backend == "llm":
            draft = ai.draft(email, tri, flags, review.creator_for(tri))
        else:
            draft = review.template_draft(email, tri, flags)
    return Result(email=email, brand_check=check, triage=tri, flags=flags, draft=draft, backend=backend)
