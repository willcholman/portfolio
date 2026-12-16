# Will Holman — Portfolio

Static site. White paper, black ink, one typeface (Archivo, self-hosted), no
libraries. The home page is about 13 KB of HTML, 18 KB of CSS and 5 KB of JS.

## Preview locally

```
python3 tools/serve.py
```

Then open <http://localhost:8123>.

## Structure

```
index.html              home: intro, career line, work index, about, contact
projects/*.html         one page per collection
about.html, contact.html, projects/sports-posters.html   redirects for old links
404.html

assets/css/site.css     all styling
assets/js/site.js       menu, clock, logo slot, index preview, image viewer
assets/fonts/           Archivo variable (subset), SIL Open Font License
assets/img/             artwork as WebP, two sizes each

tools/build.py          generates every HTML file; all copy lives here
tools/optimize_images.py  converts new artwork to WebP
tools/serve.py          local preview
```

## Editing

Copy, project order, career rows and the logo lists are all at the top of
`tools/build.py`. Edit there and run `python3 tools/build.py`; don't edit the
generated HTML by hand.

Anything marked `DRAFT` in `build.py` renders with a visible marker on the
page. Search for it before publishing.

## Adding artwork

1. Put the full-size file in `assets/img/<collection>/` named `<name>-lg.jpg`
   or `<name>-lg.png` (or a `.gif`).
2. `python3 tools/optimize_images.py`
3. `python3 tools/build.py`

## Deploying

Pushing to `main` deploys to GitHub Pages (willcholman.com).
