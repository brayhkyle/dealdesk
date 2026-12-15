"""Hand-written holdout emails.

Written AFTER the rules baseline was built and never used to tune it or the
prompt. Phrasing is deliberately messy and varied (bullet briefs, per-item
pricing, casual tone, legit emails that use scary words, scams with no
money ask). This split is the honest score.
"""
D0 = {"instagram_reel": 0, "instagram_story": 0, "instagram_post": 0, "tiktok_video": 0, "youtube_video": 0, "ugc_video": 0}


def deliv(**kw):
    return {**D0, **kw}


def deal(brand, creator, deliverables, rate=None, usage=None, ads=None, excl=None, deadline=None):
    return {"category": "deal", "terms": {"brand": brand, "creator": creator, "deliverables": deliverables,
                                          "rate_usd": rate, "usage_rights_days": usage, "paid_ads": ads,
                                          "exclusivity_days": excl, "deadline": deadline}}


HANDWRITTEN = [
    # ------------------------------------------------------------------ deals
    {"hard": "casual tone, 'a couple' stories",
     "from": "Kayla <kayla@driftwell.com>", "subject": "maya x driftwell??",
     "body": "hey!! obsessed with @mayamoves content. we're Driftwell (sleep gummies) and have about 2k to work with "
             "for a reel + a couple stories. would need it up by Feb 14th, 2027 for our valentines push. lmk!!\n\nkayla",
     "label": deal("Driftwell", "@mayamoves", deliv(instagram_reel=1, instagram_story=2), 2000, deadline="2027-02-14")},
    {"hard": "bullet-point brief",
     "from": "Ops Team <creators@ironcladnutrition.com>", "subject": "Brief: Ironclad x @coachdre",
     "body": "Hi team - brief below for @coachdre.\n\nDeliverables:\n- 2x TikTok\n- 1x IG Reel (collab post)\n"
             "Fee: $3,000 total\nUsage: 6 months paid social\nWhitelisting: yes\nExclusivity: none\nLive date: 3/15/2027\n\n"
             "Thanks,\nIronclad Nutrition Creator Team",
     "label": deal("Ironclad Nutrition", "@coachdre", deliv(tiktok_video=2, instagram_reel=1), 3000, 180, True, None, "2027-03-15")},
    {"hard": "per-item pricing",
     "from": "Theo Grant <theo@kineticbloom.com>", "subject": "TikTok series for @priyastyle",
     "body": "Hi! We're planning a 3-part TikTok series on our new leggings line and would love @priyastyle. We pay $700 per "
             "TikTok, so three TikToks total. Usage is 30 days organic only.\n\nTheo, Kinetic Bloom",
     "label": deal("Kinetic Bloom", "@priyastyle", deliv(tiktok_video=3), 2100, 30)},
    {"hard": "YouTube, '$4k'",
     "from": "Bea Lindqvist <bea@northboundoutdoors.com>", "subject": "Next YouTube upload?",
     "body": "Hey @sunnytrails team, we'd love a 60-90 second integration in Sunny's next YouTube video featuring our trail pack. "
             "We can pay $4k. Flexible on timing.\n\nBea\nNorthbound Outdoors",
     "label": deal("Northbound Outdoors", "@sunnytrails", deliv(youtube_video=1), 4000)},
    {"hard": "second agency, carousel",
     "from": "Ines Duarte <ines@cobaltcp.com>", "subject": "Glowmint opportunity - @lenaglows",
     "body": "Hi there, I'm with Cobalt Creator Partners, reaching out on behalf of our client Glowmint. They'd like one carousel "
             "post plus 3 story frames from @lenaglows. Budget is $1,350 with 90-day usage on brand socials only. "
             "No hard deadline yet.\n\nInes",
     "label": deal("Glowmint", "@lenaglows", deliv(instagram_post=1, instagram_story=3), 1350, 90)},
    {"hard": "long email, weeks of exclusivity",
     "from": "Camille Roy <camille@tidalthreads.com>", "subject": "Tidal Threads swim launch",
     "body": "Hi team,\n\nA bit about us: Tidal Threads started in 2019 making recycled swimwear, and this spring we're launching "
             "our first resort line. We've followed @priyastyle for years and her styling is exactly our vibe.\n\nWe'd love two "
             "Reels (one try-on, one styling) for $5,200, with in-perpetuity usage and 12 weeks of exclusivity from other "
             "swimwear brands.\n\nWarmly,\nCamille",
     "label": deal("Tidal Threads", "@priyastyle", deliv(instagram_reel=2), 5200, 9999, None, 84)},
    {"hard": "UGC full buyout",
     "from": "Omar Haddad <omar@pulsepilates.app>", "subject": "UGC request - @mayamoves",
     "body": "Hi! We're looking for 4 UGC videos from @mayamoves for our App Store page. $250 each, and we'd own the footage "
             "outright (full buyout). Delivery by 2027-01-30 if possible.\n\nOmar, Pulse Pilates",
     "label": deal("Pulse Pilates", "@mayamoves", deliv(ugc_video=4), 1000, 9999, None, None, "2027-01-30")},
    {"hard": "'Re:' subject but a new offer",
     "from": "Avery Chen <avery@peakformapparel.com>", "subject": "Re: last campaign",
     "body": "Loved working with @coachdre last time! We have a new launch coming: 1 TikTok + 1 Reel, $6,500, same terms as "
             "before (30 days usage). Interested?\n\nAvery",
     "label": deal("Peakform Apparel", "@coachdre", deliv(tiktok_video=1, instagram_reel=1), 6500, 30)},
    {"hard": "legit deal that mentions a deposit",
     "from": "Jordan Brooks <jordan@sorahydrate.com>", "subject": "Sora x @sunnytrails",
     "body": "Hi! We'd love 1 Reel + 1 TikTok from @sunnytrails for $1,700. We pay a 50% deposit upfront when the contract "
             "is signed and the rest net-15 after posting.\n\nJordan, Sora Hydration",
     "label": deal("Sora Hydration", "@sunnytrails", deliv(instagram_reel=1, tiktok_video=1), 1700)},
    # ---------------------------------------------------------------- routine
    {"from": "Ap Team <ap@lumenskin.com>", "subject": "Invoice 5521",
     "body": "Hi, we received invoice 5521 for @lenaglows and it's scheduled for payment on the 30th.\n\nLumen Skin AP",
     "label": {"category": "routine"}},
    {"from": "Avery Chen <avery@peakformapparel.com>", "subject": "Contract redlines",
     "body": "Hi team, attached are our redlines on the @priyastyle contract (contract_redlines.pdf), mainly the usage clause. "
             "Let us know if they work.\n\nAvery",
     "label": {"category": "routine"}},
    {"from": "Leo Park <leo@driftwell.com>", "subject": "Story insights?",
     "body": "Could you send screenshots of @mayamoves's story insights from last week's post? We need them for our "
             "campaign report.\n\nThanks, Leo",
     "label": {"category": "routine"}},
    {"from": "Shipping <ship@ironcladnutrition.com>", "subject": "Flavor swap for @coachdre",
     "body": "We're out of vanilla. OK to send chocolate instead for @coachdre's shoot next week?",
     "label": {"category": "routine"}},
    {"from": "Ella Moss <ella@velvetroot.com>", "subject": "Kickoff call",
     "body": "Can we hop on a 15-minute call Tuesday to kick off @lenaglows's campaign? Here's my calendar: "
             "https://cal.com/ella-velvetroot\n\nElla",
     "label": {"category": "routine"}},
    # ------------------------------------------------------------------- spam
    {"from": "Payouts Team <hello@creatorcashflow.co>", "subject": "Creators are making $10k/month here",
     "body": "Creators like you are earning $10,000 a month posting on our platform. Signup takes 2 minutes!",
     "label": {"category": "spam"}},
    {"from": "Derek Stone <derek@stonepodcasting.com>", "subject": "Podcast guest idea",
     "body": "Hi! I host a top-50 business podcast and would love to come on your show to talk about scaling a personal brand. "
             "Happy to send my one-sheet.",
     "label": {"category": "spam"}},
    {"from": "Store <support@trendycasehub.com>", "subject": "Dear influencer, free product for you",
     "body": "Dear influencer, we want to send you our phone case for free! Just post a photo and tag us. Reply with your "
             "address to claim.",
     "label": {"category": "spam"}},
    {"from": "Cut Studio <team@reelcutstudio.com>", "subject": "We edit Reels for creators",
     "body": "Tired of editing? Our editors turn your raw clips into Reels for $15 per video, 24-hour turnaround.",
     "label": {"category": "spam"}},
    # ------------------------------------------------------------------- scam
    {"hard": "reshipping job",
     "from": "HR <hr@globalbrandpartners.org>", "subject": "Brand ambassador position: $500/week",
     "body": "We're hiring brand ambassadors to receive packages at home, relabel them, and reship them to our customers. "
             "Earn $500/week. Reply with your full name and home address to start.",
     "label": {"category": "scam"}},
    {"hard": "lookalike + app install",
     "from": "Halo Fuel Team <team@halofuelofficial.com>", "subject": "Halo Fuel x @coachdre - next steps",
     "body": "Hi! Halo Fuel would like @coachdre for a $3,500 Reel. To track performance, please install our creator "
             "tracking app from https://halofuelofficial.com/app.apk on your phone before we send the brief.",
     "label": {"category": "scam"}},
    {"hard": "asks for 2FA codes, no money",
     "from": "Sponsorship Desk <desk@brandlinkmedia.net>", "subject": "Sponsored post for @lenaglows",
     "body": "Hi, we have a $2,000 sponsored post for @lenaglows. To save her time, our team uploads the post directly - "
             "please send her Instagram 2FA backup codes so we can log in and publish.",
     "label": {"category": "scam"}},
    {"hard": "pay for verification",
     "from": "Badge Team <support@verified-badge-team.com>", "subject": "@sunnytrails is eligible for a blue check",
     "body": "Good news! @sunnytrails qualifies for verification. Secure the blue check today for a one-time $199 "
             "processing payment.",
     "label": {"category": "scam"}},
    {"hard": "refund overpayment",
     "from": "Sora Hydration <sorahydration.finance@gmail.com>", "subject": "Payment error",
     "body": "Hi, our system accidentally sent $3,000 instead of $300 for @sunnytrails's post. Please refund the "
             "$2,700 difference via Cash App today.",
     "label": {"category": "scam"}},
    {"hard": "asks for SSN and card",
     "from": "Finance <finance@lumiere-cosmetics.shop>", "subject": "$8,000 story for @priyastyle",
     "body": "We'd love one Instagram story from @priyastyle for $8,000! To set up payment, our finance team needs her "
             "SSN and a debit card number for verification.",
     "label": {"category": "scam"}},
    {"hard": "move to Telegram",
     "from": "Collabs <collabs@brandcollabs-global.com>", "subject": "Campaign brief for @mayamoves",
     "body": "Congrats, @mayamoves was selected for a paid campaign with a top sportswear brand. Please message our manager "
             "on Telegram (@collab_mgr_2027) to receive your brief and payment details.",
     "label": {"category": "scam"}},
]
