#!/usr/bin/env python3
"""Builds the whole site: home.html, one page per project, 404.html and redirects.

    python3 tools/build.py

All copy lives in this file. Galleries are read from assets/img/<slug>/, so
adding artwork is: drop the file in, run tools/optimize_images.py, run this.
No dependencies beyond Python 3 and Pillow (for image dimensions).
"""
import base64, hashlib, html, os, re, secrets
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
IMG = os.path.join(ROOT, "assets", "img")
EMAIL = "willcholman@gmail.com"
# Brand glyphs from Simple Icons (CC0), drawn in the page's ink colour.
ICONS = {
    "LinkedIn": "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z",
    "Instagram": "M12 0C8.74 0 8.333.015 7.053.072 5.775.132 4.905.333 4.14.63c-.789.306-1.459.717-2.126 1.384S.935 3.35.63 4.14C.333 4.905.131 5.775.072 7.053.012 8.333 0 8.74 0 12s.015 3.667.072 4.947c.06 1.277.261 2.148.558 2.913.306.788.717 1.459 1.384 2.126.667.666 1.336 1.079 2.126 1.384.766.296 1.636.499 2.913.558C8.333 23.988 8.74 24 12 24s3.667-.015 4.947-.072c1.277-.06 2.148-.262 2.913-.558.788-.306 1.459-.718 2.126-1.384.666-.667 1.079-1.335 1.384-2.126.296-.765.499-1.636.558-2.913.06-1.28.072-1.687.072-4.947s-.015-3.667-.072-4.947c-.06-1.277-.262-2.149-.558-2.913-.306-.789-.718-1.459-1.384-2.126C21.319 1.347 20.651.935 19.86.63c-.765-.297-1.636-.499-2.913-.558C15.667.012 15.26 0 12 0zm0 2.16c3.203 0 3.585.016 4.85.071 1.17.055 1.805.249 2.227.415.562.217.96.477 1.382.896.419.42.679.819.896 1.381.164.422.36 1.057.413 2.227.057 1.266.07 1.646.07 4.85s-.015 3.585-.074 4.85c-.061 1.17-.256 1.805-.421 2.227-.224.562-.479.96-.899 1.382-.419.419-.824.679-1.38.896-.42.164-1.065.36-2.235.413-1.274.057-1.649.07-4.859.07-3.211 0-3.586-.015-4.859-.074-1.171-.061-1.816-.256-2.236-.421-.569-.224-.96-.479-1.379-.899-.421-.419-.69-.824-.9-1.38-.165-.42-.359-1.065-.42-2.235-.045-1.26-.061-1.649-.061-4.844 0-3.196.016-3.586.061-4.861.061-1.17.255-1.814.42-2.234.21-.57.479-.96.9-1.381.419-.419.81-.689 1.379-.898.42-.166 1.051-.361 2.221-.421 1.275-.045 1.65-.06 4.859-.06l.045.03zm0 3.678c-3.405 0-6.162 2.76-6.162 6.162 0 3.405 2.76 6.162 6.162 6.162 3.405 0 6.162-2.76 6.162-6.162 0-3.405-2.76-6.162-6.162-6.162zM12 16c-2.21 0-4-1.79-4-4s1.79-4 4-4 4 1.79 4 4-1.79 4-4 4zm7.846-10.405c0 .795-.646 1.44-1.44 1.44-.795 0-1.44-.646-1.44-1.44 0-.794.646-1.439 1.44-1.439.793-.001 1.44.645 1.44 1.439z",
    "GitHub": "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12",
}
SOCIAL = [
    ("LinkedIn", "https://www.linkedin.com/in/willcholman/"),
    ("Instagram", "https://www.instagram.com/willcholman"),
    ("GitHub", "https://github.com/willcholman"),
]
e = html.escape

# Pages behind a password, as {"slug": "ENV_VAR"}. None right now.
# The password is never stored here: it comes from the
# environment at build time (e.g. UPPER_DECK_PASSWORD=... python3 tools/build.py).
# The page's content is encrypted with it (PBKDF2 + AES-GCM) and only decrypted in
# the visitor's browser. Without the variable set, the existing built page is kept.
LOCKED = {}
ARROW = '<svg class="arrow" viewBox="0 0 12 12" aria-hidden="true"><path d="M3.25 8.75l5.5-5.5M4 3.25h4.75V8"/></svg>'
PREV = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 4l-8 8 8 8"/></svg>'
NEXT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4l8 8-8 8"/></svg>'
BACK = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M8.75 6h-5.5M5.5 3.5L3 6l2.5 2.5"/></svg>'

# DRAFT marks copy that is waiting on real details from Will.
# url is the page's address (willcholman.com/<url>); slug and old are addresses it
# used to have under /projects/, which still forward to it. org, loc and facts
# (extra rows: label, text, link or None) are optional; edge outlines pale artwork.
PROJECTS = [
    dict(
        slug="upper-deck", url="upperdeck", img="upper-deck", title="Upper Deck", kind="Sports marketing",
        role="Sports marketing, contests, campaigns, partnerships, social", org="Upper Deck", loc="Carlsbad, California",
        lede="Sports marketing for Upper Deck.",
        old=["sports-marketing"],
        did=[],
        lead=["my-mvp-ultimate-fan-experience", "my-mvp-vote-team", "stature-gretzky", "exquisite-mcdavid", "two-of-a-kind-mcdavid", "allure-2026-27", "tim-hortons-mckenna", "black-diamond-canadiens", "my-mvp-vote-ultimate", "my-mvp-fan-cards"],
        groups=[("My MVP contest", ("my-mvp",)), ("Social", ("two-of-a-kind", "allure")), ("Card highlights", ("stature", "exquisite", "tim-hortons", "black-diamond"))],
        peek="my-mvp-ultimate-fan-experience",
        logos=[("img", "sports-marketing/logos/upper-deck.webp", "Upper Deck"), ("img", "sports-marketing/logos/nhl.webp", "NHL")],
    ),
    dict(
        slug="kanvas", url="kanvas", img="kanvas", title="Kanvas", kind="Startup",
        role="Founder, designer, developer",
        facts=[("Launching", "2027", None), ("Website", "kanvasfit.com", "https://kanvasfit.com")],
        lede="My startup: a training log for martial artists.",
        did=[],
        lead=["app-store-martial-arts-lives-here", "app-store-train-with-your-team", "app-store-log-every-session", "app-store-keep-your-streak-alive", "app-store-find-your-gym", "app-store-share-every-session", "app-store-earn-it-on-the-mats", "app-store-your-art-your-kanvas",
              "app-screen-feed", "app-screen-log-a-session", "app-screen-stats", "app-screen-profile", "app-screen-gym-page", "app-screen-session", "app-screen-share-to-story", "app-screen-choose-your-art",
              "website-home", "website-feature-tour", "website-gym-map", "website-footer",
              "brand-wordmark", "brand-k-mark", "brand-app-icon", "brand-app-icon-dark"],
        groups=[("App Store", "app-store-"), ("The app", "app-screen-"), ("Website", "website-", "wide"), ("Brand", "brand-")],
        edge=True,
        peek="brand-app-icon",
        logos=[("img", "kanvas/logos/kanvas.webp", "Kanvas")],
    ),
    dict(
        slug="the-design-group", url="thedesigngroup", img="social-media", title="The Design Group", kind="Digital marketing", old=["social-media"],
        role="Digital marketing, graphic design, SEO", org="The Design Group", loc="Charleston, South Carolina",
        lede="Social, blogs and SEO for 17+ agency clients.",
        did=[
            "Wrote and designed posts for client accounts, each to its own brand voice.",
            "Worked across static, carousel and motion formats.",
        ],
        lead=["illumis-1", "tdg-1", "rcm-3", "greener-2", "coggin-2", "seabrook-1"],
        peek="illumis-1",
        logos=[("img", "social-media/logos/tdg.webp", "The Design Group")],
    ),
    dict(
        slug="usc-esports", url="uscesports", img="usc-esports", title="USC Esports", kind="Social media management",
        role="Digital Marketing Manager", org="Gamecock Esports, University of South Carolina", loc="Columbia, South Carolina",
        lede="Social and graphics for USC’s esports program.",
        did=[
            "Planned and produced gameday, playoff and results content across Counter-Strike 2, Rocket League, Rainbow Six, Smash Bros. and PUBG.",
            "Used performance analytics to refine what got posted, lifting viewership and engagement.",
            "Covered the program’s NECC championship run from qualification through the finals.",
        ],
        lead=["necc-champions-for-usc-esports", "playoffs-gameday-graphic-for-usc-gamecok-esports-smash-bros", "usc-player-introduction-post", "season-start-usc-esports", "usc-pubg-1st-place", "gameday-usc-cs2"],
        peek="necc-champions-for-usc-esports",
        logos=[("img", "usc-esports/logos/gamecock-esports.webp", "Gamecock Esports"), ("img", "usc-esports/logos/usc.webp", "University of South Carolina")],
    ),
    dict(
        slug="merch-designs", url="merch", img="merch-designs", title="Merch", kind="Music · Retail · Own label", cut=True,
        role="Designer", org="Freelance",
        lede="100+ designs for artists and retailers.",
        did=[
            "Created, pitched and delivered 10+ merchandise collections for Republic Records artists to sell on tour.",
            "Worked directly with three signed artists to carry their vision into product.",
            "Ran an independent clothing line end to end: design, captions, short-form video, storefronts on Shopify and Big Cartel, customer service.",
            "That line generated over 1M impressions across TikTok, Instagram and YouTube, $8,000 in revenue, and orders shipped to five continents.",
        ],
        lead=["official-design-for-zumiez-dog-years", "official-design-for-city-morgue-band", "design-for-zillakami", "design-for-klean-up-krew-racing", "design-for-sosmula-nyc", "design-for-kamaara-villains"],
        peek="official-design-for-zumiez-dog-years",
        logos=[("img", "merch-designs/logos/zumiez.webp", "Zumiez"), ("img", "merch-designs/logos/city-morgue.webp", "City Morgue"), ("img", "merch-designs/logos/atl.webp", "Atlantic Records"), ("img", "merch-designs/logos/republic-records.webp", "Republic Records")],
    ),
    dict(
        slug="promotional-material", url="campaigns", img="promotional-material", title="Campaigns", kind="Print · Out-of-home · Direct mail",
        role="Design, campaign development", org="University of South Carolina coursework",
        lede="Campaigns from my advertising classes.",
        did=[],
        lead=["honda-3", "honda-1", "honda-2", "carver-insurance-1", "carver-insurance-2", "carver-insurance-2-2", "engage", "engage-2", "pt-1", "pt-2", "unausa"],
        groups=[("Honda", "honda"), ("Carver Insurance", "carver-insurance"), ("Engage", "engage"), ("Carolina Physical Therapy", "pt-"), ("UNA-USA", "unausa")],
        peek="honda-3",
        logos=[],
    ),
    dict(
        slug="event-posters", url="eventposters", img="sports-posters", title="Event Posters", kind="UFC · Self-initiated",
        role="Design", org="Self-initiated",
        lede="Fight posters. Self-initiated, not affiliated with the UFC.",
        did=[],
        lead=["ufc-van-vs-taira-concept", "ufc-300-concept", "ufc-320-concept", "ufc-mexico-concept", "ufc-313-concept", "ufc-329-concept"],
        peek="ufc-van-vs-taira-concept",
        logos=[],
        old=["sports-posters"],
    ),
    dict(
        slug="tour-posters", url="tourposters", img="tour-posters", title="Tour Posters", kind="Music",
        role="Design", org="Freelance and self-initiated",
        lede="Posters built around each artist’s world.",
        did=[],
        lead=["yeat-tour", "zillakami-tour", "opium-tour", "takanaka-tour", "joji-tour", "samurai-tour"],
        peek="takanaka-tour",
        logos=[],
    ),
]

# A few more sentences under each project's lede.
MORE = {
    "upper-deck": [
        "Day to day, I coordinate social graphics with the social media and design teams to promote upcoming trading card releases and company news, and help launch the news and materials behind Upper Deck’s presence at trade shows and expos.",
        "I’ve also produced 30+ 5x7 promo cards for autograph signings, collaborating with NHL teams across North America, and ran My MVP, a fan contest that named a top fan for every NHL team, then brought in 5,000+ fan votes to crown the Ultimate MVP.",
    ],
    "kanvas": [
        "Kanvas is my own company, and I run all of it: the product, the design, the code, the brand and the marketing.",
        "The app lets martial artists log every session, follow their teammates, watch their progress and find their gym, with 11,000+ gyms listed across the US. I designed the screens and built it for iPhone and Android.",
        "I also created everything around it, from the logo, app icon and brand guide to the App Store artwork and the website.",
    ],
    "the-design-group": [
        "At The Design Group in Charleston, I handled digital marketing for 17+ client brands: monthly content calendars, platform-specific copy, designed and scheduled posts, blogs and SEO.",
        "I also managed comments and inboxes in each brand’s voice, updated client websites in WordPress, wrote email and ad copy, and used Google Analytics reports to sharpen each content plan.",
    ],
    "usc-esports": [
        "As Digital Marketing Manager for Gamecock Esports, I designed the graphics and ran social for all eight games the club competes in, from match-day coverage to results and club events.",
        "Over the 2025–26 season, I lifted the program’s average social media engagement by 300%.",
    ],
    "merch-designs": ["7+ years of freelance merch, working with Republic Records artists and Zumiez."],
    "promotional-material": ["Print, out-of-home and direct mail campaigns built in advertising classes at the University of South Carolina, for Honda, Carver Insurance, Engage, Carolina Physical Therapy and UNA-USA."],
    "event-posters": ["Each one is built around the matchup, the fighters and the host city, the way an official poster has to sell a card weeks before fight night."],
    "tour-posters": ["Concept tour posters for artists like Yeat, Joji, The Weeknd and Takanaka, each built from the artist’s own visual language: the type, colour and imagery of their records."],
}



def _ver(rel):
    """Short content hash, so browsers fetch new CSS/JS the moment it changes."""
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:10]


V_CSS = _ver("assets/css/site.css")
V_JS = _ver("assets/js/site.js")

def gallery(p):
    if not p["img"]:
        return []
    d = os.path.join(IMG, p["img"])
    names = sorted({f[:-8] for f in os.listdir(d) if f.endswith("-lg.webp")})
    lead = [n for n in p["lead"] if n in names]
    order = lead + [n for n in names if n not in lead]
    out = []
    for n in order:
        w, h = Image.open(os.path.join(d, n + "-sm.webp")).size
        alt = re.sub(r"\b(lg|sm)\b", "", n.replace("-", " ")).strip()
        out.append((n, w, h, alt))
    return out


# Wordmarks that read small next to the others get a little more height.
BIG = {"usc-esports/logos/usc.webp", "kanvas/logos/kanvas.webp"}


def marks(logos):
    """Small client logos that appear at the right of a work row on hover."""
    if not logos:
        return ""
    out = []
    for l in logos:
        if l[0] == "text":
            out.append(f'<span class="index__word">{e(l[1])}</span>')
        else:
            w, h = Image.open(os.path.join(IMG, l[1])).size
            tall = ' class="is-tall"' if w / h < 1.3 else (' class="is-big"' if l[1] in BIG else "")  # crests read small at the same height
            out.append(f'<img{tall} src="assets/img/{l[1]}" alt="{e(l[2])}" width="{w}" height="{h}" loading="lazy" decoding="async">')
    return f'<span class="index__logos" aria-hidden="true">{"".join(out)}</span>'


def logo_row(logos, pre):
    """Every client logo at once, in a row under Role and With."""
    out = []
    for l in logos:
        if l[0] == "text":
            out.append(f'<span class="index__word">{e(l[1])}</span>')
            continue
        w, h = Image.open(os.path.join(IMG, l[1])).size
        tall = ' class="is-tall"' if w / h < 1.3 else (' class="is-big"' if l[1] in BIG else "")
        out.append(f'<img{tall} src="{pre}assets/img/{l[1]}" alt="{e(l[2])}" width="{w}" height="{h}" decoding="async">')
    return f'<div class="proj__logos">{"".join(out)}</div>' if out else ""


def slot(logos, pre, left=False):
    if not logos:
        return ""
    items = []
    for i, l in enumerate(logos):
        on = " is-on" if i == 0 else ""
        if l[0] == "text":
            items.append(f'<div class="slot__item{on}"><span class="disp">{e(l[1])}</span></div>')
        else:
            items.append(f'<div class="slot__item{on}"><img src="{pre}assets/img/{l[1]}" alt="{e(l[2])}" decoding="async"></div>')
    cls = "slot slot--left" if left else "slot"
    return f'<div class="{cls}" data-slot><p class="lab lab--mute">Worked with</p><div class="slot__box">{"".join(items)}</div></div>'


def head(title, desc, pre, preload_img=None, body_cls=""):
    extra = f'\n<link rel="preload" as="image" href="{preload_img}">' if preload_img else ""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" type="image/svg+xml" href="{pre}assets/favicon.svg">{extra}
<link rel="stylesheet" href="{pre}assets/css/site.css?v={V_CSS}">
<script type="speculationrules">{{"prerender":[{{"where":{{"href_matches":"/*"}},"eagerness":"moderate"}}]}}</script>
</head>
<body{f' class="{body_cls}"' if body_cls else ""}>
<a class="skip" href="#main">Skip to content</a>
'''


def chrome(pre):
    """Slim bar on project pages and the 404. The home page has no bar."""
    return f'''<header class="top">
  <a class="mark" href="{pre}home" aria-label="Will Holman, home">Will <b>Holman</b></a>
  <time class="clock lab num" data-clock></time>
</header>
'''


def foot(pre):
    return f'''
<footer class="foot wrap lab">
  <p>&copy;&#65038; 2026 Will Holman</p>
</footer>
<script src="{pre}assets/js/site.js?v={V_JS}" defer></script>
</body>
</html>
'''


def build_home():
    pre = ""
    rows = []
    for p in PROJECTS:
        if p["peek"] and p["slug"] not in LOCKED:
            src = f'assets/img/{p["img"]}/{p["peek"]}-sm.webp'
            thumb = f'<img class="index__thumb" src="{src}" alt="" loading="lazy" decoding="async" width="64" height="64">'
        else:
            thumb = '<span class="index__thumb index__thumb--blank" aria-hidden="true"></span>'
        rows.append(f'''      <a class="index__row" href="{p["url"]}">
        <span class="index__title disp">{e(p["title"])}</span>
        {marks(p["logos"])}
        {thumb}
      </a>''')
    social = "".join(f'<li><a class="icon" href="{u}" target="_blank" rel="noopener" aria-label="{n}" title="{n}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[n]}"/></svg></a></li>' for n, u in SOCIAL)
    body = f'''<main id="main">

  <div class="split wrap">
  <section class="hero" id="about" aria-label="About">
    <p class="name disp" aria-hidden="true">Will <b>Holman</b></p>
    <div class="about">
      <img class="about__img" src="assets/img/about/portrait.webp" alt="Portrait of Will Holman" width="1200" height="900" fetchpriority="high" decoding="async">
      <div class="about__text">
        <h1><span class="sr">Will Holman. </span>Hi, I’m a 23-year-old marketer in Southern California, currently in sports marketing at Upper Deck. I graduated from the University of South Carolina in advertising and marketing, and I love turning loose ideas into work that feels clean, intentional and true to the brand.</h1>
        <p>Outside of work I’m an avid hiker, runner and mixed martial arts fan, which is where a lot of my sports work comes from.</p>
      </div>
    </div>
  </section>

  <section class="sec" id="work" aria-labelledby="work-h">
    <div class="sec__head"><h2 class="lab" id="work-h">Work</h2></div>
    <div class="index">
{chr(10).join(rows)}
    </div>
  </section>

  <section class="sec" id="contact" aria-labelledby="contact-h">
    <div class="sec__head"><h2 class="lab" id="contact-h">Contact</h2></div>
    <div class="contact">
      <a class="contact__mail disp" href="mailto:{EMAIL}" data-copy="{EMAIL}" data-copied="Copied">Let’s talk</a>
      <div class="contact__row">
        <ul><li><a class="lab link" href="mailto:{EMAIL}" data-copy="{EMAIL}">{EMAIL}</a></li>{social}</ul>
      </div>
    </div>
  </section>
  </div>
</main>

{foot(pre)}'''
    write("home.html", head("Home", "Will Holman, a marketer in Southern California, currently in sports marketing at Upper Deck.", pre, body_cls="home") + body)


def build_project(i, p):
    pre = ""
    for old in [p["slug"]] + p.get("old", []):
        if old == p["url"]:
            continue  # newer than the short addresses, so it never lived under /projects/
        redirect(f"projects/{old}.html", f'../{p["url"]}')
    g = gallery(p)
    nxt = PROJECTS[(i + 1) % len(PROJECTS)]
    figs = "\n".join(
        f'''      <button class="gal__item" type="button" data-full="{pre}assets/img/{p["img"]}/{n}-lg.webp" aria-label="View larger: {e(alt)}">
        <img src="{pre}assets/img/{p["img"]}/{n}-sm.webp" alt="{e(alt)}" width="{w}" height="{h}" loading="{"eager" if k < 3 else "lazy"}" decoding="async">
      </button>''' for k, (n, w, h, alt) in enumerate(g))
    did = ""
    blocks = ""
    for b in p.get("blocks", []):
        draft = ('<div class="draft"><span class="lab">Draft: needs your details</span><ul>' + "".join(f"<li>{e(d)}</li>" for d in b["draft"]) + "</ul></div>") if b.get("draft") else ""
        text = f'<p class="block__text">{e(b["text"])}</p>' if b.get("text") else ""
        blocks += f'''
    <section class="block">
      <div class="block__head"><h2 class="lab">{e(b["label"])}</h2></div>
      <h3 class="block__name disp">{e(b["name"])}</h3>{text}{draft}
    </section>'''
    gal = f'''
    <section class="block">
      <div class="gal{" gal--cut" if p.get("cut") else ""}">
{figs}
      </div>
    </section>
''' if g else ""
    if p.get("groups"):
        gal = ""
        for label, prefix, *wide in p["groups"]:
            items = "\n".join(
                f'''      <button class="gal__item" type="button" data-full="{pre}assets/img/{p["img"]}/{n}-lg.webp" aria-label="View larger: {e(alt)}">
        <img src="{pre}assets/img/{p["img"]}/{n}-sm.webp" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async">
      </button>''' for (n, w, h, alt) in g if n.startswith(prefix if isinstance(prefix, tuple) else (prefix,)))
            gal += f'''
    <section class="block block--group">
      <div class="block__head"><h2 class="lab">{e(label)}</h2></div>
      <div class="gal{" gal--edge" if p.get("edge") else ""}{" gal--wide" if wide else ""}">
{items}
      </div>
    </section>
'''
    facts = [("Role", p["role"], None)]
    if p.get("org"):
        facts.append(("With", p["org"], None))
    if p.get("loc"):
        facts.append(("Location", p["loc"], None))
    facts += p.get("facts", [])
    rows = "\n".join(
        f'          <div><dt class="lab">{e(label)}</dt><dd>' + (f'<a class="link" href="{u}" target="_blank" rel="noopener">{e(t)} {ARROW}</a>' if u else e(t)) + "</dd></div>"
        for label, t, u in facts)
    inner = f'''    <div class="proj__grid">
      <div>
        <p class="proj__lede">{e(p["lede"])}</p>
        {"".join(f'<p class="proj__more">{e(t)}</p>' for t in MORE.get(p["slug"], []))}
      </div>
      <div class="proj__side">
        <dl class="facts" style="margin-top:0">
{rows}
        </dl>
        {logo_row(p["logos"], pre)}
      </div>
    </div>
{blocks}
{gal}'''
    if p["slug"] in LOCKED:
        pw = os.environ.get(LOCKED[p["slug"]])
        if not pw:
            print(f'  {p["url"]}.html  kept (set {LOCKED[p["slug"]]} to rebuild it)')
            return
        inner = locked(inner, pw)
    body = f'''{chrome(pre)}
<main id="main">
  <article class="proj wrap">
    <a class="back" href="{pre}home#work" aria-label="Back to all work">{BACK}</a>
    <h1 class="proj__title disp">{e(p["title"])}</h1>
{inner}
  </article>
</main>

<dialog class="view" data-view aria-label="Image viewer">
  <div class="view__stage">
    <div class="view__frame">
      <img alt="">
      <button class="view__btn view__prev" type="button" data-view-prev aria-label="Previous image">{PREV}</button>
      <button class="view__btn view__next" type="button" data-view-next aria-label="Next image">{NEXT}</button>
    </div>
  </div>
</dialog>
{foot(pre)}'''
    desc = "Password protected." if p["slug"] in LOCKED else p["lede"]
    page = head(p["title"], desc, pre) + body
    if p["slug"] in LOCKED:
        page = page.replace('<meta name="theme-color"', '<meta name="robots" content="noindex">\n<meta name="theme-color"', 1)
    write(f'{p["url"]}.html', page)


def locked(inner, pw):
    """Encrypt a block of HTML so it only appears after the password is entered."""
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    salt, iv = secrets.token_bytes(16), secrets.token_bytes(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=250000).derive(pw.encode())
    ct = AESGCM(key).encrypt(iv, inner.encode(), None)
    b = lambda x: base64.b64encode(x).decode()
    return f'''    <form class="lock" data-lock data-salt="{b(salt)}" data-iv="{b(iv)}" data-ct="{b(ct)}">
      <p class="lab lab--mute">Password protected</p>
      <div class="lock__row">
        <input class="lock__input" type="password" name="pw" autocomplete="current-password" placeholder="Password" aria-label="Password" required>
        <button class="lock__btn lab" type="submit">Unlock</button>
      </div>
      <p class="lock__err lab" data-lock-err hidden>That password didn’t work.</p>
    </form>
    <div data-lock-out></div>'''


def redirect(path, to):
    write(path, f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>Will Holman</title><meta http-equiv="refresh" content="0; url={to}"><link rel="canonical" href="{to}"></head><body><a href="{to}">Continue</a></body></html>\n')


def build_404():
    pre = "/"
    body = f'''{chrome(pre)}
<main id="main">
  <section class="lost wrap">
    <p class="lab lab--mute">Page not found</p>
    <h1 class="disp">404</h1>
    <p><a class="lab link" href="/home">Back to the home page {ARROW}</a></p>
  </section>
</main>
{foot(pre)}'''
    write("404.html", head("Page not found", "That page doesn’t exist.", pre) + body)


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"  {rel}  {len(text.encode()) / 1024:.1f} KB")


if __name__ == "__main__":
    build_home()
    for i, p in enumerate(PROJECTS):
        build_project(i, p)
    build_404()
    redirect("about.html", "home#about")
    redirect("contact.html", "home#contact")
    # The home page lives at /home; the bare domain forwards there, keeping any #section.
    write("index.html", '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>Will Holman</title>'
          '<script>location.replace("home" + location.hash)</script>'
          '<meta http-equiv="refresh" content="0; url=home"><link rel="canonical" href="home"></head>'
          '<body><a href="home">Will Holman</a></body></html>\n')
