#!/usr/bin/env python3
"""Builds the whole site: index.html, projects/*.html, 404.html and redirects.

    python3 tools/build.py

All copy lives in this file. Galleries are read from assets/img/<slug>/, so
adding artwork is: drop the file in, run tools/optimize_images.py, run this.
No dependencies beyond Python 3 and Pillow (for image dimensions).
"""
import html, os, re
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
IMG = os.path.join(ROOT, "assets", "img")
EMAIL = "willcholman@gmail.com"
SOCIAL = [
    ("LinkedIn", "https://www.linkedin.com/in/willcholman/"),
    ("Instagram", "https://www.instagram.com/willcholman"),
    ("GitHub", "https://github.com/willcholman"),
]
e = html.escape
ARROW = '<svg class="arrow" viewBox="0 0 12 12" aria-hidden="true"><path d="M3.25 8.75l5.5-5.5M4 3.25h4.75V8"/></svg>'
BACK = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M8.75 6h-5.5M5.5 3.5L3 6l2.5 2.5"/></svg>'

# DRAFT marks copy that is waiting on real details from Will.
PROJECTS = [
    dict(
        slug="upper-deck", img=None, title="Upper Deck", kind="Sports marketing",
        role="Sports marketing", org="Upper Deck",
        lede="Marketing for Upper Deck’s NHL trading cards.",
        old=["sports-marketing"],
        did=[],
        lead=[], peek=None,
        logos=[("img", "sports-marketing/logos/upper-deck.webp", "Upper Deck"), ("img", "sports-marketing/logos/nhl.webp", "NHL")],
    ),
    dict(
        slug="the-design-group", img="social-media", title="The Design Group", kind="Digital marketing", old=["social-media"],
        role="Digital marketing", org="The Design Group",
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
        slug="usc-esports", img="usc-esports", title="USC Esports", kind="Social media management",
        role="Digital Marketing Manager", org="Gamecock Esports, University of South Carolina",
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
        slug="merch-designs", img="merch-designs", title="Merch", kind="Music · Retail · Own label", cut=True,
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
        slug="promotional-material", img="promotional-material", title="Campaigns", kind="Print · Out-of-home · Direct mail",
        role="Design, campaign development", org="University of South Carolina coursework",
        lede="Campaigns from my advertising classes.",
        did=[],
        lead=["honda-3", "honda-1", "honda-2", "carver-insurance-1", "carver-insurance-2", "carver-insurance-2-2", "engage", "engage-2", "pt-1", "pt-2", "unausa"],
        groups=[("Honda", "honda"), ("Carver Insurance", "carver-insurance"), ("Engage", "engage"), ("Carolina Physical Therapy", "pt-"), ("UNA-USA", "unausa")],
        peek="honda-3",
        logos=[],
    ),
    dict(
        slug="event-posters", img="sports-posters", title="Event Posters", kind="UFC · Self-initiated",
        role="Design", org="Self-initiated",
        lede="Fight posters. Self-initiated, not affiliated with the UFC.",
        did=[],
        lead=["ufc-van-vs-taira-concept", "ufc-300-concept", "ufc-320-concept", "ufc-mexico-concept", "ufc-313-concept", "ufc-329-concept"],
        peek="ufc-van-vs-taira-concept",
        logos=[],
        old=["sports-posters"],
    ),
    dict(
        slug="tour-posters", img="tour-posters", title="Tour Posters", kind="Music",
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
        "I work on Upper Deck’s hockey lines, where marketing means fan contests, social, print and events, built around names like Connor McDavid and Wayne Gretzky.",
        "So far that includes My MVP, a fan contest across all 32 NHL teams that drew 5,000+ votes, plus National Hockey Card Day, NHL Global Series cards, and game-night events with the Seattle Kraken and Ottawa Senators.",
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
            tall = ' class="is-tall"' if w / h < 1.3 else ""  # crests read small at the same height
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
        tall = ' class="is-tall"' if w / h < 1.3 else ""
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
<link rel="stylesheet" href="{pre}assets/css/site.css">
<script type="speculationrules">{{"prerender":[{{"where":{{"href_matches":"/*"}},"eagerness":"moderate"}}]}}</script>
</head>
<body{f' class="{body_cls}"' if body_cls else ""}>
<a class="skip" href="#main">Skip to content</a>
'''


def chrome(pre):
    home = pre or "./"
    projects = "".join(f'<a href="{pre}projects/{p["slug"]}">{e(p["title"])}</a>' for p in PROJECTS)
    social = "".join(f'<li><a class="lab" href="{u}" target="_blank" rel="noopener">{n}</a></li>' for n, u in SOCIAL)
    return f'''<header class="top">
  <div class="top__left">
    <a class="mark" href="{home}" aria-label="Will Holman, home">Will <b>Holman</b></a>
    <time class="clock lab num" data-clock></time>
  </div>
  <button class="menu-btn lab" type="button" data-menu-btn aria-expanded="false" aria-controls="menu">
    <span data-menu-label>Menu</span><span class="menu-btn__bars" aria-hidden="true"><i></i><i></i></span>
  </button>
</header>

<nav class="menu" id="menu" data-menu aria-label="Site">
  <div class="menu__body">
    <ul class="menu__main disp">
      <li><a href="{home}#work">Work</a></li>
      <li><a href="{home}#about">About</a></li>
      <li><a href="{home}#contact">Contact</a></li>
    </ul>
    <div class="menu__side">
      <p class="lab lab--mute">Projects</p>
      {projects}
    </div>
  </div>
  <div class="menu__foot">
    <ul><li><a class="lab" href="mailto:{EMAIL}" data-copy="{EMAIL}">{EMAIL}</a></li>{social}</ul>
    <time class="clock lab num" data-clock></time>
  </div>
</nav>
'''


def foot(pre):
    return f'''
<footer class="foot wrap lab">
  <p>&copy;&#65038; 2026 Will Holman</p>
</footer>
<script src="{pre}assets/js/site.js" defer></script>
</body>
</html>
'''


def build_home():
    pre = ""
    rows = []
    for p in PROJECTS:
        if p["peek"]:
            src = f'assets/img/{p["img"]}/{p["peek"]}-sm.webp'
            peek = f' data-peek-src="{src}"'
            thumb = f'<img class="index__thumb" src="{src}" alt="" loading="lazy" decoding="async" width="64" height="64">'
        else:
            peek = ""
            thumb = '<span class="index__thumb index__thumb--blank" aria-hidden="true"></span>'
        rows.append(f'''      <a class="index__row" href="projects/{p["slug"]}"{peek}>
        <span class="index__title disp">{e(p["title"])}</span>
        {marks(p["logos"])}
        {thumb}
      </a>''')
    social = "".join(f'<li><a class="lab link" href="{u}" target="_blank" rel="noopener">{n} {ARROW}</a></li>' for n, u in SOCIAL)
    body = f'''{chrome(pre)}
<main id="main">

  <section class="hero wrap" id="about" aria-label="About">
    <p class="name disp" data-name aria-hidden="true">Will <b>Holman</b></p>
    <div class="about">
      <img class="about__img" src="assets/img/about/portrait.webp" alt="Portrait of Will Holman" width="1200" height="900" fetchpriority="high" decoding="async">
      <div class="about__text">
        <h1><span class="sr">Will Holman. </span>Hi, I’m a 23-year-old marketer in Southern California, currently in sports marketing at Upper Deck. I graduated from the University of South Carolina in advertising and marketing, and I love turning loose ideas into work that feels clean, intentional and true to the brand.</h1>
        <p>Outside of work I’m an avid hiker, runner and mixed martial arts fan, which is where a lot of my sports work comes from.</p>
      </div>
    </div>
  </section>

  <section class="sec wrap" id="work" aria-labelledby="work-h">
    <div class="sec__head"><h2 class="lab" id="work-h">Work</h2></div>
    <div class="index">
{chr(10).join(rows)}
    </div>
  </section>

  <section class="sec wrap" id="contact" aria-labelledby="contact-h">
    <div class="sec__head"><h2 class="lab" id="contact-h">Contact</h2></div>
    <div class="contact">
      <a class="contact__mail disp" href="mailto:{EMAIL}" data-copy="{EMAIL}" data-copied="Copied">Let’s talk</a>
      <div class="contact__row">
        <ul><li><a class="lab link" href="mailto:{EMAIL}" data-copy="{EMAIL}">{EMAIL}</a></li>{social}</ul>
      </div>
    </div>
  </section>
</main>

<div class="peek" data-peek aria-hidden="true"><img alt=""></div>
{foot(pre)}'''
    write("index.html", head("Home", "Will Holman, a marketer in Southern California, currently in sports marketing at Upper Deck.", pre, body_cls="home") + body)


def build_project(i, p):
    pre = "../"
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
        for label, prefix in p["groups"]:
            items = "\n".join(
                f'''      <button class="gal__item" type="button" data-full="{pre}assets/img/{p["img"]}/{n}-lg.webp" aria-label="View larger: {e(alt)}">
        <img src="{pre}assets/img/{p["img"]}/{n}-sm.webp" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async">
      </button>''' for (n, w, h, alt) in g if n.startswith(prefix))
            gal += f'''
    <section class="block block--group">
      <div class="block__head"><h2 class="lab">{e(label)}</h2></div>
      <div class="gal">
{items}
      </div>
    </section>
'''
    body = f'''{chrome(pre)}
<main id="main">
  <article class="proj wrap">
    <a class="back" href="{pre}#work" aria-label="Back to all work">{BACK}</a>
    <h1 class="proj__title disp">{e(p["title"])}</h1>
    <div class="proj__grid">
      <div>
        <p class="proj__lede">{e(p["lede"])}</p>
        {"".join(f'<p class="proj__more">{e(t)}</p>' for t in MORE.get(p["slug"], []))}
      </div>
      <div class="proj__side">
        <dl class="facts" style="margin-top:0">
          <div><dt class="lab">Role</dt><dd>{e(p["role"])}</dd></div>
          <div><dt class="lab">With</dt><dd>{e(p["org"])}</dd></div>
        </dl>
        {logo_row(p["logos"], pre)}
      </div>
    </div>
{blocks}
{gal}
    <a class="next" href="{nxt["slug"]}">
      <span class="lab lab--mute">Next</span>
      <span class="next__title disp">{e(nxt["title"])}</span>
    </a>
  </article>
</main>

<dialog class="view" data-view aria-label="Image viewer">
  <div class="view__bar lab">
    <span class="num" data-view-count></span>
    <span class="view__nav"><button type="button" data-view-prev>Previous</button><button type="button" data-view-next>Next</button><button type="button" data-view-close>Close</button></span>
  </div>
  <div class="view__stage"><img alt=""></div>
</dialog>
{foot(pre)}'''
    write(f'projects/{p["slug"]}.html', head(p["title"], p["lede"], pre) + body)
    for old in p.get("old", []):
        redirect(f"projects/{old}.html", p["slug"])


def redirect(path, to):
    write(path, f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>Will Holman</title><meta http-equiv="refresh" content="0; url={to}"><link rel="canonical" href="{to}"></head><body><a href="{to}">Continue</a></body></html>\n')


def build_404():
    pre = "/"
    body = f'''{chrome(pre)}
<main id="main">
  <section class="lost wrap">
    <p class="lab lab--mute">Page not found</p>
    <h1 class="disp">404</h1>
    <p><a class="lab link" href="/">Back to the home page {ARROW}</a></p>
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
    redirect("about.html", "./#about")
    redirect("contact.html", "./#contact")
