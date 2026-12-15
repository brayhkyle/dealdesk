"""Extra dev emails added on 2026-12-12, AFTER the first AI holdout run.

The template dev set scored 100%, so it couldn't show the two failure types the
holdout found: mass "free product" gifting blasts (spam, not deals) and Instagram
Stories counted as frames. These dev-only emails cover both, plus look-alike real
deals that must NOT change (a genuine gifting offer to a named creator is still a deal).
Fixes are tuned on these; the old holdout is not re-scored after a fix.
"""
from handwritten import deal, deliv

DEV_EXTRA = [
    # ------------------------------------------- mass gifting blasts (spam)
    {"hard": "mass gifting blast",
     "from": "Sunny Shades <hello@sunnyshadesco.com>", "subject": "Free sunglasses for influencers!",
     "body": "Hi influencer! We're sending FREE sunglasses to creators this month. Just post a photo wearing them and "
             "tag us. Reply with your shipping address and we'll get a pair out to you!",
     "label": {"category": "spam"}},
    {"hard": "mass gifting blast",
     "from": "Team Glowpop <collabs@glowpopbeauty.shop>", "subject": "Dear content creator - free samples",
     "body": "Dear content creator,\n\nWe send free samples to anyone with 1K+ followers! Post an unboxing, tag "
             "@glowpopbeauty and you could be featured on our page. Fill in your address on our form to claim yours.",
     "label": {"category": "spam"}},
    {"hard": "mass gifting blast that sounds like a collab",
     "from": "Luna Charms <lunacharms.shop@gmail.com>", "subject": "Collab request!",
     "body": "Hey lovely! We love your page and want to collab. We'll send you a free bracelet, all you have to do is "
             "post and tag us. DM us your address to get started!",
     "label": {"category": "spam"}},
    # ------------------------- real gifting deals (must stay deals)
    {"hard": "gifting deal for a named creator",
     "from": "Owen Park <owen@trailmarksocks.com>", "subject": "Gifted collab for @sunnytrails",
     "body": "Hi team, I'm Owen, founder of Trailmark Socks. We'd love to send @sunnytrails a few pairs of our new hiking "
             "socks in exchange for 1 Instagram post on her next trail day. It's gifted only - no fee on our side.\n\nOwen",
     "label": deal("Trailmark Socks", "@sunnytrails", deliv(instagram_post=1), 0)},
    {"hard": "gifting deal, small brand on Gmail, story frames",
     "from": "Mira <saltbloom.studio@gmail.com>", "subject": "Saltbloom x @lenaglows",
     "body": "Hi! I run Saltbloom, a tiny bath salt studio. Could we gift @lenaglows our winter set for 2 IG Story "
             "frames? We can't pay yet but would love to work with her.\n\nMira",
     "label": deal("Saltbloom", "@lenaglows", deliv(instagram_story=2), 0)},
    # ------------------------------------------------- story frame counting
    {"hard": "story frames counted one by one",
     "from": "Nadia Ross <nadia@halofuel.co>", "subject": "Halo Fuel x @coachdre",
     "body": "Hi team - Halo Fuel would like 1 TikTok plus 4 story frames from @coachdre for $1,800, with 30 days of "
             "usage. Content should go live by March 20, 2027.\n\nNadia",
     "label": deal("Halo Fuel", "@coachdre", deliv(tiktok_video=1, instagram_story=4), 1800, usage=30,
                   deadline="2027-03-20")},
    {"hard": "story sequence of N frames",
     "from": "Leo Banks <leo@peakformapparel.com>", "subject": "Peakform launch - @mayamoves",
     "body": "Hello! For our launch we'd like one Reel from @mayamoves plus a story sequence of 3 frames. Budget is "
             "$2,400.\n\nLeo, Peakform Apparel",
     "label": deal("Peakform Apparel", "@mayamoves", deliv(instagram_reel=1, instagram_story=3), 2400)},
    {"hard": "carousel plus story frames",
     "from": "Ivy Chen <ivy@sorahydrate.com>", "subject": "Sora x @priyastyle",
     "body": "Hi there, Sora Hydration would love a carousel and five Story frames from @priyastyle for $1,900. "
             "60 days of usage rights.\n\nIvy",
     "label": deal("Sora Hydration", "@priyastyle", deliv(instagram_post=1, instagram_story=5), 1900, usage=60)},
]
