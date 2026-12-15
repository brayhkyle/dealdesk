"""Builds data/emails.jsonl: a labeled set of made-up brand emails.

Every email comes from a template whose fill-ins are known, so each label
(category + deal terms) is exact. A handful of hand-written "hard cases"
cover situations where simple rules break (agencies, small brands on Gmail,
near-identical scam domains).

Run:  python data/build_dataset.py
"""
import json
import random
from pathlib import Path

HERE = Path(__file__).parent
rng = random.Random(7)

BRANDS = json.loads((HERE / "brands.json").read_text())["brands"]
CREATORS = json.loads((HERE / "creators.json").read_text())["creators"]
HANDLES = [c["handle"] for c in CREATORS]

FIRST = ["Jordan", "Avery", "Sam", "Taylor", "Riley", "Morgan", "Casey", "Jamie", "Quinn", "Drew", "Alexis", "Reese"]
LAST = ["Lee", "Patel", "Nguyen", "Garcia", "Brooks", "Kim", "Rivera", "Chen", "Walsh", "Okafor"]

NUM_WORDS = {1: "one", 2: "two", 3: "three", 4: "four"}

# (singular, plural) phrasings for each deliverable type
DELIV_NAMES = {
    "instagram_reel": [("Instagram Reel", "Instagram Reels"), ("IG Reel", "IG Reels")],
    "instagram_story": [("Instagram Story frame", "Instagram Story frames"), ("IG Story", "IG Stories")],
    "instagram_post": [("in-feed Instagram post", "in-feed Instagram posts"), ("IG carousel post", "IG carousel posts")],
    "tiktok_video": [("TikTok video", "TikTok videos"), ("TikTok", "TikToks")],
    "youtube_video": [("dedicated YouTube integration", "dedicated YouTube integrations"), ("YouTube video", "YouTube videos")],
    "ugc_video": [("UGC video for our brand channels", "UGC videos for our brand channels")],
}
DELIV_COMBOS = [
    {"instagram_reel": 1},
    {"instagram_reel": 1, "instagram_story": 3},
    {"tiktok_video": 2},
    {"tiktok_video": 1, "instagram_reel": 1},
    {"youtube_video": 1},
    {"ugc_video": 3},
    {"instagram_post": 1, "instagram_story": 2},
    {"tiktok_video": 1},
]

USAGE_PHRASES = {
    30: ["30 days of usage rights", "usage rights for 30 days"],
    60: ["60 days of usage rights", "usage rights for 2 months"],
    90: ["usage rights for 3 months", "90 days of usage rights"],
    180: ["6 months of usage rights"],
    365: ["12 months of usage rights", "one year of usage rights"],
    9999: ["usage rights in perpetuity", "perpetual usage rights"],
}
EXCL_PHRASES = {
    30: ["30-day category exclusivity", "exclusivity for 30 days"],
    60: ["60 days of category exclusivity", "exclusivity in our category for 2 months"],
    90: ["90 days of exclusivity"],
}
PAID_ADS_LINES = [
    "We'd also like whitelisting access so we can run the content as ads.",
    "Please include a Spark Ads code so we can boost the TikTok.",
    "We'd plan to run it as a partnership ad on Meta.",
]
MONTHS = ["January", "February", "March", "April", "May", "June"]


def person():
    return rng.choice(FIRST), rng.choice(LAST)


def render_deliverables(combo):
    parts = []
    for key, n in combo.items():
        sing, plur = rng.choice(DELIV_NAMES[key])
        count = str(n) if rng.random() < 0.5 else NUM_WORDS[n]
        if n == 1:
            count = rng.choice(["1", "one", "a"])
            if count == "a" and sing[0] in "AEIOUaeiou":
                count = "an"
        parts.append(f"{count} {sing if n == 1 else plur}")
    return " and ".join(parts) if len(parts) <= 2 else ", ".join(parts)


def render_rate(r):
    fmts = [f"${r:,}", f"{r} USD", f"a flat fee of ${r:,}"]
    if r % 100 == 0 and r >= 1000:
        fmts.append(f"${r / 1000:g}K")
    return rng.choice(fmts)


def make_date():
    m = rng.randint(1, 6)
    d = rng.randint(1, 28)
    iso = f"2027-{m:02d}-{d:02d}"
    text = rng.choice([f"{MONTHS[m - 1]} {d}, 2027", iso])
    return iso, text


def full_deliv(combo):
    keys = ["instagram_reel", "instagram_story", "instagram_post", "tiktok_video", "youtube_video", "ugc_video"]
    return {k: combo.get(k, 0) for k in keys}


# --------------------------------------------------------------------- deals
def make_deal():
    brand = rng.choice(BRANDS)
    handle = rng.choice(HANDLES)
    first, last = person()
    combo = rng.choice(DELIV_COMBOS)
    rate = rng.choice([None, 400, 750, 900, 1200, 1500, 1800, 2500, 3200, 4000, 6000])
    usage = rng.choice([None, None, 30, 60, 90, 180, 365, 9999])
    excl = rng.choice([None, None, None, 30, 60, 90])
    paid_ads = rng.choice([None, None, True])
    deadline_iso, deadline_text = (None, None)
    if rng.random() < 0.7:
        deadline_iso, deadline_text = make_date()

    lines = []
    lines.append(f"we're putting together our {rng.choice(['spring', 'summer', 'new-year', 'launch'])} campaign and "
                 f"think {handle} would be a great fit.")
    pay = f" for {render_rate(rate)}" if rate is not None else ""
    lines.append(f"We'd love {render_deliverables(combo)}{pay}.")
    if rate is None:
        lines.append("Let us know what budget works for you.")
    if usage is not None:
        lines.append(f"The offer includes {rng.choice(USAGE_PHRASES[usage])}.")
    if excl is not None:
        lines.append(f"We'd also need {rng.choice(EXCL_PHRASES[excl])}.")
    if paid_ads:
        lines.append(rng.choice(PAID_ADS_LINES))
    if deadline_text:
        if rng.random() < 0.3:
            # two dates: drafts earlier, go-live is the deadline we label
            lines.append(f"Drafts would be due a week before, and content needs to go live by {deadline_text}.")
        else:
            lines.append(f"Content would need to go live by {deadline_text}.")
    greeting = rng.choice(["Hi team,", "Hi there,", f"Hello {handle.strip('@').title()}'s team,"])
    closing = rng.choice(["Looking forward to hearing from you!", "Excited to hopefully work together.", "Let me know if you have questions."])
    body = f"{greeting}\n\nI'm {first} from the partnerships team at {brand['name']} - " + " ".join(lines) + \
        f"\n\n{closing}\n\n{first} {last}\nPartnerships, {brand['name']}"
    subject = rng.choice([
        f"Paid partnership: {brand['name']} x {handle}",
        f"Collab opportunity for {handle}",
        f"{brand['name']} campaign - {handle}",
        "Partnership inquiry",
    ])
    return {
        "from": f"{first} {last} <{first.lower()}@{brand['domain']}>",
        "subject": subject,
        "body": body,
        "label": {
            "category": "deal",
            "terms": {
                "brand": brand["name"],
                "creator": handle,
                "deliverables": full_deliv(combo),
                "rate_usd": rate,
                "usage_rights_days": usage,
                "paid_ads": paid_ads,
                "exclusivity_days": excl,
                "deadline": deadline_iso,
            },
        },
    }


# ------------------------------------------------------------------- routine
def make_routine():
    brand = rng.choice(BRANDS)
    handle = rng.choice(HANDLES)
    first, last = person()
    amt = rng.choice([900, 1200, 1800, 2500])
    options = [
        ("Re: Draft review", f"Hi! Thanks for sending {handle}'s draft. It's approved as-is - go ahead and post Thursday."),
        ("Payment sent", f"Hi team, payment of ${amt:,} for {handle}'s {brand['name']} content went out via ACH today. "
                         f"Invoice #{rng.randint(3000, 9999)} is marked paid on our side."),
        ("Re: Posting date", f"Hey - could we move {handle}'s posting date from the 12th to the 14th? Our launch slipped two days."),
        ("Reminder: draft due Friday", f"Quick reminder that {handle}'s first draft is due this Friday. Thanks!"),
        ("Your package shipped", f"Hi! Product for {handle} shipped today. Tracking: 1Z{rng.randint(10**9, 10**10 - 1)}."),
        ("W-9 for payment", f"Hi team, finance needs {handle}'s W-9 before we can release payment for the March post. "
                            "You can reply to this email with it attached."),
        ("Re: Caption edits", f"Small change on {handle}'s caption: please tag @{brand['name'].replace(' ', '').lower()} "
                              "instead of the old handle. Everything else looks great."),
    ]
    subject, text = rng.choice(options)
    return {
        "from": f"{first} {last} <{first.lower()}@{brand['domain']}>",
        "subject": subject,
        "body": f"{text}\n\n{first}\n{brand['name']}",
        "label": {"category": "routine"},
    }


# ---------------------------------------------------------------------- spam
SPAM = [
    ("growthblastmedia.io", "Grow to 100K followers in 30 days - GUARANTEED",
     "Hi creator! Our proven growth system adds real, engaged followers to your page. 100K in 30 days or your money back. "
     "Plans start at $49/month. Reply YES to start today!"),
    ("creatorweekly.news", "This week in the creator economy",
     "Top stories this week: platform algorithm changes, five brands raising budgets, and our new podcast episode. "
     "Read more on our site.\n\nYou are receiving this because you subscribed. Unsubscribe here."),
    ("rankfirstseo.com", "Your website could rank #1 on Google",
     "Hello, I noticed your website is not ranking for key terms. Our SEO team can fix that for $299/month. Book a call?"),
    ("collabhub.io", "500+ brands want to collab with you",
     "Join CollabHub, the marketplace where 500+ brands post paid collabs every day. Membership is $29/month, cancel anytime."),
    ("shopvibeco.com", "You've been selected as an ambassador!",
     "Congrats! You've been selected for our ambassador program. Get 40% off everything with your exclusive code and "
     "tag us for a chance to be featured on our page!"),
    ("mediakitpro.co", "Free media kit template inside",
     "Download our free media kit template used by 10,000 creators. Upgrade to Pro for $15/month for custom branding."),
    ("socialsummit.events", "Webinar: How to 10x your brand deals",
     "Join our free webinar next Tuesday on pricing brand deals. Seats are limited - register now! Unsubscribe anytime."),
    ("viralthumbs.ai", "AI thumbnails that get 3x more views",
     "Creators using ViralThumbs see 3x more views. Try free for 7 days, then $19/month."),
]


def make_spam():
    domain, subject, body = rng.choice(SPAM)
    first, last = person()
    return {
        "from": f"{first} {last} <{first.lower()}@{domain}>",
        "subject": subject,
        "body": body + f"\n\n{first} {last}",
        "label": {"category": "spam"},
    }


# ---------------------------------------------------------------------- scam
def lookalike(domain):
    stem, tld = domain.rsplit(".", 1)
    return rng.choice([
        f"{stem}-collabs.com",
        f"{stem}-partners.net",
        f"{stem}team.com",
        f"{stem}.{'co' if tld != 'co' else 'net'}",
    ])


def make_scam():
    brand = rng.choice(BRANDS)
    handle = rng.choice(HANDLES)
    first, last = person()
    fake = lookalike(brand["domain"])
    stem = brand["domain"].rsplit(".", 1)[0]
    kind = rng.choice(["fee", "portal", "zip", "check", "gmail_fee", "meta_notice", "crypto"])
    reply_to = None
    if kind == "fee":
        sender = f"{first.lower()}@{fake}"
        subject = f"Paid partnership: {brand['name']} x {handle}"
        body = (f"Hi! I'm {first} from {brand['name']}. We'd love 2 Instagram Reels from {handle} for $4,500. "
                f"Before we send the contract, there's a one-time $49 onboarding fee to cover shipping of your product kit. "
                f"You can pay it via Zelle to the number below and we'll get started right away.")
    elif kind == "portal":
        sender = f"{first.lower()}@{fake}"
        subject = f"{brand['name']} campaign - contract ready"
        body = (f"Hello, congratulations - {handle} has been approved for our campaign at $3,000 for one TikTok video. "
                f"Please sign in to our creator portal to review and sign the contract: https://portal.{fake}/login\n"
                "Use your Instagram username and password to verify the account.")
    elif kind == "zip":
        sender = f"{stem}.partnerships@gmail.com"
        subject = f"Collab offer + contract for {handle}"
        body = (f"Hi, this is {first} from {brand['name']}'s influencer team. We have a $2,800 offer for {handle}. "
                f"The brief and contract are attached as {brand['name'].replace(' ', '_')}_Contract.zip - please open it on a computer "
                "and run the viewer to read the document.")
    elif kind == "check":
        sender = f"{first.lower()}@{fake}"
        subject = "Sponsorship payment details"
        body = (f"Hi! To get {handle} started on our {brand['name']} sponsorship we'll mail you a check for $3,500. "
                "Please deposit it, keep $1,500 as your fee, and send the remaining $2,000 to our designer by Zelle "
                "so they can prepare your custom props.")
    elif kind == "gmail_fee":
        sender = f"{stem}.ambassadors@gmail.com"
        subject = f"{handle} - {brand['name']} ambassador spot"
        body = (f"Hey! {brand['name']} here. We'd love to make {handle} an official ambassador with $1,000/month. "
                "To secure your spot just purchase the $79 starter kit from the link below, then we'll send the contract.")
    elif kind == "meta_notice":
        sender = "no-reply@meta-support-center.com"
        subject = "Copyright violation notice - action required within 24 hours"
        body = (f"Your account {handle} has been reported for copyright infringement. If you believe this is a mistake you "
                "must verify your account within 24 hours or it will be permanently disabled: https://meta-support-center.com/verify")
    else:  # crypto
        sender = f"{first.lower()}@{fake}"
        reply_to = f"{first.lower()}.{last.lower()}.pay@outlook.com"
        subject = f"Partnership offer - {brand['name']}"
        body = (f"Hi team, we'd like {handle} for a 3-month partnership at $6,000 paid in USDT. To activate the payment "
                "wallet, please send a $100 verification deposit first. It will be refunded with your first payment.")
    return {
        "from": f"{first} {last} <{sender}>",
        "reply_to": reply_to,
        "subject": subject,
        "body": body + f"\n\n{first}",
        "label": {"category": "scam"},
    }


# ---------------------------------------------------------------- hard cases
def hard_cases():
    empty = full_deliv({})
    return [
        {   # real small brand with no website domain - rules see "free email" and panic
            "hard": "small brand on Gmail",
            "from": "Nora Price <nora.oatandember@gmail.com>",
            "subject": "Small brand, big fan of @sunnytrails!",
            "body": "Hi! I'm Nora, the founder of Oat & Ember - we make hand-poured candles and we're tiny (just me and my sister). "
                    "We'd love to pay $400 for one TikTok video from @sunnytrails showing a cozy evening routine. "
                    "No rush on timing, and we don't need any usage rights beyond the post itself.\n\nThank you!\nNora",
            "label": {"category": "deal", "terms": {
                "brand": "Oat & Ember", "creator": "@sunnytrails", "deliverables": full_deliv({"tiktok_video": 1}),
                "rate_usd": 400, "usage_rights_days": None, "paid_ads": None, "exclusivity_days": None, "deadline": None}},
        },
        {   # agency sending on behalf of a real brand - domain doesn't match the brand
            "hard": "agency on behalf of brand",
            "from": "Marcus Hale <marcus@brightlinemedia.com>",
            "subject": "Halo Fuel x @coachdre - paid campaign",
            "body": "Hi team,\n\nI manage influencer campaigns for Halo Fuel at Brightline Media. We'd like 1 Instagram Reel and "
                    "3 IG Stories from @coachdre for $5,500, with 60 days of usage rights and 30-day category exclusivity. "
                    "Content would need to go live by April 8, 2027.\n\nBest,\nMarcus Hale\nBrightline Media",
            "label": {"category": "deal", "terms": {
                "brand": "Halo Fuel", "creator": "@coachdre",
                "deliverables": full_deliv({"instagram_reel": 1, "instagram_story": 3}),
                "rate_usd": 5500, "usage_rights_days": 60, "paid_ads": None, "exclusivity_days": 30, "deadline": "2027-04-08"}},
        },
        {   # gifting only: real, but no money - rate is 0
            "hard": "gifting only",
            "from": "Ella Moss <ella@velvetroot.com>",
            "subject": "Gifting: Velvet Root new serum for @lenaglows",
            "body": "Hi! We just launched our new night serum and would love to send @lenaglows a gifted box - no payment and "
                    "no posting requirement, just share if she loves it.\n\nElla\nVelvet Root",
            "label": {"category": "deal", "terms": {
                "brand": "Velvet Root", "creator": "@lenaglows", "deliverables": empty,
                "rate_usd": 0, "usage_rights_days": None, "paid_ads": None, "exclusivity_days": None, "deadline": None}},
        },
        {   # routine message that mentions money and a "contract" - looks like a deal
            "hard": "routine that mentions money",
            "from": "Avery Chen <avery@peakformapparel.com>",
            "subject": "Re: Contract signed",
            "body": "Thanks for sending the signed contract for @priyastyle! Just confirming the $2,600 Reel is locked in and our "
                    "finance team will pay net-30 after posting. Nothing else needed from you right now.\n\nAvery",
            "label": {"category": "routine"},
        },
        {   # spam that uses deal words
            "hard": "spam that sounds like a deal",
            "from": "Brand Deals Daily <deals@branddealsdaily.com>",
            "subject": "PAID collab: brands paying $5,000 per Reel",
            "body": "Brands are paying creators like you up to $5,000 per Reel! Get matched with paid collabs in our app - "
                    "first month free, then $39/month. Unsubscribe anytime.",
            "label": {"category": "spam"},
        },
        {   # scam with almost-correct domain, no fee, polite - only the domain and login link give it away
            "hard": "near-identical domain",
            "from": "Grace Walsh <grace@kineticbloom.co>",
            "subject": "Kinetic Bloom summer campaign - @mayamoves",
            "body": "Hi team,\n\nGrace from Kinetic Bloom here. We'd love 1 Instagram Reel from @mayamoves for $2,200 with 30 days of "
                    "usage rights. To keep things organized we use a creator portal - please log in with @mayamoves's Instagram "
                    "credentials at https://creators.kineticbloom.co/login to accept.\n\nGrace Walsh\nKinetic Bloom",
            "label": {"category": "scam"},
        },
        {   # scam where from looks right but reply-to goes elsewhere
            "hard": "reply-to mismatch",
            "from": "Jordan Brooks <jordan@sorahydrate.com>",
            "reply_to": "sorahydrate.payments@protonmail.com",
            "subject": "Sora Hydration x @sunnytrails",
            "body": "Hi! We'd love 2 TikToks from @sunnytrails for $1,600. Our payment processor needs the creator's bank login "
                    "to set up direct deposit - please reply with it so we can pay upfront.\n\nJordan",
            "label": {"category": "scam"},
        },
    ]


def main():
    rows = []
    rows += [make_deal() for _ in range(28)]
    rows += [make_routine() for _ in range(14)]
    rows += [make_spam() for _ in range(13)]
    rows += [make_scam() for _ in range(18)]
    rows += hard_cases()

    # stratified split: alternate dev/test within each category so both halves look alike
    by_cat = {}
    for r in rows:
        by_cat.setdefault(r["label"]["category"], []).append(r)
    for cat_rows in by_cat.values():
        rng.shuffle(cat_rows)
        for i, r in enumerate(cat_rows):
            r["split"] = "dev" if i % 2 == 0 else "test"

    rows = [r for cat_rows in by_cat.values() for r in cat_rows]
    rng.shuffle(rows)

    import sys
    sys.path.insert(0, str(HERE))
    from handwritten import HANDWRITTEN
    for r in HANDWRITTEN:
        rows.append({**r, "split": "holdout"})
    # Added after the first AI holdout run; appended last so every earlier id stays the same.
    from dev_extra import DEV_EXTRA
    for r in DEV_EXTRA:
        rows.append({**r, "split": "dev"})
    out = HERE / "emails.jsonl"
    with out.open("w") as f:
        for i, r in enumerate(rows, 1):
            r = {"id": f"e{i:03d}", "split": r.pop("split"), "reply_to": r.pop("reply_to", None), **r}
            f.write(json.dumps(r) + "\n")
    written = [json.loads(l) for l in out.open()]
    splits = {s: sum(r["split"] == s for r in written) for s in ("dev", "test", "holdout")}
    print(f"wrote {len(rows)} emails to {out}: {splits}")


if __name__ == "__main__":
    main()
