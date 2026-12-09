# protile-site

Static site for Pro Tile Solutions (protilesolutions.ca). Same setup as the other client sites: plain HTML, one folder per page, GitHub Pages (`CNAME`).

## Build

```
python _src/build.py
```

- Page copy lives in `_src/content/services/*.json` and `_src/content/areas/*.json` (rules: `_src/CONTENT_RULES.md`).
- Templates, home, about, our work, FAQ, quote and hub pages are in `_src/build.py`.
- Output (`index.html`, `<slug>/index.html`, `sitemap.xml`, `robots.txt`) is generated. Edit the source, not the output.

### Preview build (current)

The repo is currently published as a client preview at https://newlifemarketing.github.io/Pro-Tile-Site/, built with:

```
MSYS_NO_PATHCONV=1 PREVIEW_BASE=/Pro-Tile-Site python _src/build.py
```

(`MSYS_NO_PATHCONV=1` stops Git Bash on Windows from turning `/Pro-Tile-Site` into a Windows path. In PowerShell: `$env:PREVIEW_BASE="/Pro-Tile-Site"; python _src/build.py`.)

That prefixes every root-relative link with `/Pro-Tile-Site`, adds `noindex` to every page, blocks crawlers in `robots.txt` and removes `CNAME`. For launch, run the plain build (no `PREVIEW_BASE`) so links are root-relative again and `CNAME` comes back.

## Before launch

- [x] GoHighLevel "Request a Free Quote" form embedded on `/free-quote/` (form id tthyAGz1eSDVwd5e64V9, Pro Tile sub-account). Confirm Jason gets the text + email notifications.
- [ ] Set `GTM_ID` in `_src/build.py` once the container exists.
- [x] Jason's 10 photos from the old GoDaddy site are in (`_src/process_photos.py` cleans them up and makes WebP sizes + social share images). GoDaddy stock photos were left out on purpose (licensed to GoDaddy sites only).
- [ ] More photos from Jason, especially outdoor tile, a team photo and finished (not mid-install) fireplace shots. Add them to `PHOTOS` in `_src/build.py`.
- [ ] Our Work: add real projects (town, service, what was done, how long it took).
- [ ] Have Jason approve the FAQ answers and the header logo (his woven tile mark + Air America wordmark).
- [ ] Google Business Profile link + reviews (none yet).
- [ ] Domain: point protilesolutions.ca at GitHub Pages (Jason has the GoDaddy login).
