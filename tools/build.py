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
        slug="sports-marketing", img="sports-posters", title="Sports Marketing", kind="Upper Deck · UFC concepts",
        role="Sports marketing", org="Upper Deck",
        lede="Sports marketing at Upper Deck, and a run of self-initiated fight-week posters for the UFC.",
        did=[],
        blocks=[dict(
            label="Now", name="Upper Deck",
            text="",
            draft=[
                "Your title at Upper Deck, and when you started",
                "Three to five things you have worked on: launches, campaigns, social, events, athlete or league partnerships",
                "Any results you can share: reach, engagement, sell-through, sign-ups",
                "Images, video or links you are allowed to show publicly",
            ],
        )],
        gallery_label="Concept work", gallery_name="UFC fight posters",
        gallery_text="Self-initiated posters for UFC cards. Not commissioned by or affiliated with the UFC.",
        lead=["ufc-van-vs-taira-concept", "ufc-300-concept", "ufc-320-concept", "ufc-mexico-concept", "ufc-313-concept", "ufc-329-concept"],
        peek="ufc-van-vs-taira-concept",
        logos=[("text", "Upper Deck")],
        old=["sports-posters"],
    ),
    dict(
        slug="usc-esports", img="usc-esports", title="USC Esports", kind="Social media management",
        role="Social Media Manager", org="Gamecock Esports, University of South Carolina",
        lede="Social for the University of South Carolina’s esports program, from season openers to an NECC championship.",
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
        slug="social-media", img="social-media", title="Social Media", kind="The Design Group · Agency",
        role="Marketing intern", org="The Design Group",
        lede="Social content for agency clients in wealth management, real estate, maritime and more, made during my internship at The Design Group.",
        did=[
            "Wrote and designed posts for client accounts, each to its own brand voice.",
            "Worked across static, carousel and motion formats.",
        ],
        lead=["illumis-1", "tdg-1", "rcm-3", "greener-2", "coggin-2", "seabrook-1"],
        peek="illumis-1",
        logos=[("img", "social-media/logos/tdg.webp", "The Design Group")],
    ),
    dict(
        slug="merch-designs", img="merch-designs", title="Merch", kind="Music · Retail · Own label", cut=True,
        role="Designer, founder", org="Freelance",
        lede="More than 100 merchandise designs for touring artists and retailers, plus a clothing line of my own.",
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
        role="Design, campaign development", org="Agency and coursework",
        lede="Print, out-of-home and direct mail for clients across insurance, healthcare, automotive and nonprofit.",
        did=[],
        lead=["honda-3", "honda-1", "honda-2", "engage", "unausa", "carver-insurance-1"],
        peek="honda-3",
        logos=[],
    ),
    dict(
        slug="tour-posters", img="tour-posters", title="Tour Posters", kind="Music",
        role="Design", org="Freelance and self-initiated",
        lede="Tour and show posters built around each artist’s visual world.",
        did=[],
        lead=["yeat-tour", "zillakami-tour", "opium-tour", "takanaka-tour", "joji-tour", "samurai-tour"],
        peek="takanaka-tour",
        logos=[],
    ),
]

CAREER = [
    ("Now", "Upper Deck", "Sports marketing", "DRAFT: one line on what you do there."),
    ("2026", "The Design Group", "Marketing intern", "Social content for agency clients in wealth management, real estate and maritime."),
    ("2024–26", "Gamecock Esports", "Social Media Manager", "Ran social for USC’s esports program through an NECC championship season, steering content with analytics."),
    ("2019–", "Freelance", "Designer and marketer", "100+ merchandise designs. Tour collections for Republic Records artists. Retail work for Zumiez."),
    ("—", "Own clothing line", "Founder", "Product, content, storefront and fulfilment, run solo."),
]
TOTALS = [("Impressions", "1M+"), ("Merch designs", "100+"), ("Tour collections", "10+"), ("Revenue, own line", "$8K"), ("Continents shipped to", "5")]

HOME_LOGOS = [
    ("text", "Upper Deck"),
    ("img", "usc-esports/logos/gamecock-esports.webp", "Gamecock Esports"),
    ("img", "merch-designs/logos/republic-records.webp", "Republic Records"),
    ("img", "social-media/logos/tdg.webp", "The Design Group"),
    ("img", "merch-designs/logos/zumiez.webp", "Zumiez"),
    ("img", "merch-designs/logos/atl.webp", "Atlantic Records"),
    ("img", "usc-esports/logos/usc.webp", "University of South Carolina"),
    ("img", "merch-designs/logos/city-morgue.webp", "City Morgue"),
]


def gallery(p):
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


def head(title, desc, pre, preload_img=None):
    extra = f'\n<link rel="preload" as="image" href="{preload_img}">' if preload_img else ""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" type="image/svg+xml" href="{pre}assets/favicon.svg">
<link rel="preload" as="font" type="font/woff2" href="{pre}assets/fonts/archivo.woff2" crossorigin>{extra}
<link rel="stylesheet" href="{pre}assets/css/site.css">
<script type="speculationrules">{{"prerender":[{{"where":{{"href_matches":"/*"}},"eagerness":"moderate"}}]}}</script>
</head>
<body>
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
    <ul><li><a class="lab" href="mailto:{EMAIL}">{EMAIL}</a></li>{social}</ul>
    <time class="clock lab num" data-clock></time>
  </div>
</nav>
'''


def foot(pre):
    return f'''
<footer class="foot wrap lab">
  <p>&copy;&#65038; 2026 Will Holman</p>
  <time class="num" data-clock></time>
  <a href="#main">Back to top</a>
</footer>
<script src="{pre}assets/js/site.js" defer></script>
</body>
</html>
'''


def build_home():
    pre = ""
    rows = []
    for p in PROJECTS:
        g = gallery(p)
        src = f'assets/img/{p["img"]}/{p["peek"]}-sm.webp'
        rows.append(f'''      <a class="index__row" href="projects/{p["slug"]}" data-peek-src="{src}">
        <span class="index__title disp">{e(p["title"])}</span>
        <span class="index__meta lab"><span>{e(p["kind"])}</span><span class="lab--mute num">{len(g)} pieces</span></span>
        <img class="index__thumb" src="{src}" alt="" loading="lazy" decoding="async" width="64" height="64">
      </a>''')
    career = "\n".join(
        f'''      <div class="line__row" role="row">
        <span class="line__season lab num" role="cell">{e(s)}</span>
        <span class="line__team" role="cell">{e(t)}</span>
        <span class="line__pos" role="cell">{e(pos)}</span>
        <span class="line__note" role="cell">{("<mark>" + e(n[7:]) + "</mark>") if n.startswith("DRAFT: ") else e(n)}</span>
      </div>''' for s, t, pos, n in CAREER)
    totals = "".join(f'<div><dt class="lab">{e(k)}</dt><dd class="disp num">{e(v)}</dd></div>' for k, v in TOTALS)
    social = "".join(f'<li><a class="lab link" href="{u}" target="_blank" rel="noopener">{n} {ARROW}</a></li>' for n, u in SOCIAL)
    body = f'''{chrome(pre)}
<main id="main">

  <section class="hero wrap">
    <p class="hero__kick lab"><span>Marketing</span><span class="lab--mute">Sports · Music · Esports</span></p>
    <h1 class="hero__title">
      <span class="rise"><span>Marketer in sports,</span></span>
      <span class="rise"><span>music and esports.</span></span>
      <span class="rise"><span><b>I plan it, then I make it.</b></span></span>
    </h1>
    <div class="hero__row">
      <p class="hero__lede">I’m Will Holman. I work in sports marketing at Upper Deck, and before that ran social for USC’s esports program and built merchandise for touring artists. I’m the marketer who can also open the file and finish the work.</p>
      {slot(HOME_LOGOS, pre)}
    </div>
  </section>

  <section class="sec wrap" aria-labelledby="career-h">
    <div class="sec__head"><h2 class="lab" id="career-h">Career line</h2><p class="lab lab--mute">Season · Team · Position</p></div>
    <div role="table" aria-labelledby="career-h">
      <div class="line__row line__row--cols lab" role="row"><span role="columnheader">Season</span><span role="columnheader">Team</span><span role="columnheader">Position</span><span role="columnheader">The line</span></div>
{career}
    </div>
    <dl class="totals">{totals}</dl>
  </section>

  <section class="sec wrap" id="work" aria-labelledby="work-h">
    <div class="sec__head"><h2 class="lab" id="work-h">Work</h2><p class="lab lab--mute num">{len(PROJECTS)} collections</p></div>
    <div class="index">
{chr(10).join(rows)}
    </div>
  </section>

  <section class="sec wrap" id="about" aria-labelledby="about-h">
    <div class="sec__head"><h2 class="lab" id="about-h">About</h2><p class="lab lab--mute">Will Holman</p></div>
    <div class="about">
      <img class="about__img" src="assets/img/about/portrait.webp" alt="Portrait of Will Holman" width="1200" height="900" loading="lazy" decoding="async">
      <div class="about__text">
        <p>I’m a marketer with an advertising degree from the University of South Carolina and a designer’s hands. I like visual storytelling, and working with other people to turn loose ideas into work that feels clean, intentional and true to the brand.</p>
        <p>Away from work I hike, run and follow mixed martial arts closely, which is where the sports work started.</p>
        <dl class="facts">
          <div><dt class="lab">Education</dt><dd>University of South Carolina, Bachelor of Advertising, 2026. GPA 4.0. Minors in Marketing and Business Administration.<br>Technical College of the Lowcountry, Associate in Arts, 2024.</dd></div>
          <div><dt class="lab">Toolkit</dt><dd>Google Analytics and social insights. Adobe Photoshop, Illustrator and Premiere Pro. Shopify and Big Cartel. Excel, Word, PowerPoint. IBM AI certified.</dd></div>
          <div><dt class="lab">Off the clock</dt><dd>Hiking, running, jiu-jitsu, fight nights.</dd></div>
        </dl>
      </div>
    </div>
  </section>

  <section class="sec wrap" id="contact" aria-labelledby="contact-h">
    <div class="sec__head"><h2 class="lab" id="contact-h">Contact</h2><p class="lab lab--mute">Full-time roles, freelance, or just to talk</p></div>
    <div class="contact">
      <a class="contact__mail disp" href="mailto:{EMAIL}">Let’s talk</a>
      <div class="contact__row">
        <ul><li><a class="lab link" href="mailto:{EMAIL}">{EMAIL}</a></li>{social}</ul>
        <button class="lab pill" type="button" data-copy="{EMAIL}">Copy email address</button>
      </div>
    </div>
  </section>
</main>

<div class="peek" data-peek aria-hidden="true"><img alt=""></div>
{foot(pre)}'''
    write("index.html", head("Home", "Will Holman. Marketer in sports, music and esports.", pre) + body)


def build_project(i, p):
    pre = "../"
    g = gallery(p)
    nxt = PROJECTS[(i + 1) % len(PROJECTS)]
    figs = "\n".join(
        f'''      <button class="gal__item" type="button" data-full="{pre}assets/img/{p["img"]}/{n}-lg.webp" aria-label="View larger: {e(alt)}">
        <img src="{pre}assets/img/{p["img"]}/{n}-sm.webp" alt="{e(alt)}" width="{w}" height="{h}" loading="{"eager" if k < 3 else "lazy"}" decoding="async">
      </button>''' for k, (n, w, h, alt) in enumerate(g))
    did = ('<ul class="did">' + "".join(f"<li>{e(d)}</li>" for d in p["did"]) + "</ul>") if p["did"] else ""
    blocks = ""
    for b in p.get("blocks", []):
        draft = ('<div class="draft"><span class="lab">Draft: needs your details</span><ul>' + "".join(f"<li>{e(d)}</li>" for d in b["draft"]) + "</ul></div>") if b.get("draft") else ""
        text = f'<p class="block__text">{e(b["text"])}</p>' if b.get("text") else ""
        blocks += f'''
    <section class="block">
      <div class="block__head"><h2 class="lab">{e(b["label"])}</h2></div>
      <h3 class="block__name disp">{e(b["name"])}</h3>{text}{draft}
    </section>'''
    if p.get("gallery_name"):
        ghead = f'''<div class="block__head"><h2 class="lab">{e(p["gallery_label"])}</h2><p class="lab lab--mute num">{len(g)} pieces</p></div>
      <h3 class="block__name disp">{e(p["gallery_name"])}</h3><p class="block__text">{e(p["gallery_text"])}</p>'''
    else:
        ghead = f'<div class="block__head"><h2 class="lab">Selected work</h2><p class="lab lab--mute num">{len(g)} pieces</p></div>'
    body = f'''{chrome(pre)}
<main id="main">
  <article class="proj wrap">
    <a class="back lab" href="{pre}#work">{BACK} All work</a>
    <h1 class="proj__title disp">{e(p["title"])}</h1>
    <div class="proj__grid">
      <div>
        <p class="proj__lede">{e(p["lede"])}</p>
        {did}
      </div>
      <div class="proj__side">
        <dl class="facts" style="margin-top:0">
          <div><dt class="lab">Role</dt><dd>{e(p["role"])}</dd></div>
          <div><dt class="lab">With</dt><dd>{e(p["org"])}</dd></div>
        </dl>
        {slot(p["logos"], pre, left=True)}
      </div>
    </div>
{blocks}
    <section class="block">
      {ghead}
      <div class="gal{" gal--cut" if p.get("cut") else ""}">
{figs}
      </div>
    </section>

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
