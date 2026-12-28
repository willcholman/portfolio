# Will Holman — Portfolio

Static site. White paper, black ink, Helvetica, no libraries and no web fonts.

## Preview locally

```
python3 tools/serve.py
```

Then open <http://localhost:8123>.

## Structure

```
home.html               home: intro, work index, contact (index.html forwards here)
upperdeck.html, merch.html, ...   one page per project, at willcholman.com/<url>
about.html, contact.html, projects/*.html   redirects for old links
404.html

assets/css/site.css     all styling
assets/js/site.js       clock, logo slot, index preview, image viewer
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

### Password-protected pages

No page is locked right now. To lock one, add it to `LOCKED` in `build.py`, for
example `LOCKED = {"upper-deck": "UPPER_DECK_PASSWORD"}`. Listed pages are
encrypted at build time and unlocked in the visitor's browser. The password is
never saved in the repo; pass it when building:

    UPPER_DECK_PASSWORD=... python3 tools/build.py

Without it, the build leaves the existing locked page untouched. This keeps
casual visitors out, but the page's images are still public files in this
repository, so don't rely on it for anything truly confidential.

## Adding artwork

1. Put the full-size file in `assets/img/<collection>/` named `<name>-lg.jpg`
   or `<name>-lg.png` (or a `.gif`).
2. `python3 tools/optimize_images.py`
3. `python3 tools/build.py`

## Deploying

Pushing to `main` deploys to GitHub Pages (willcholman.com).
