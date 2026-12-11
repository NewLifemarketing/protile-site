"""Build the Pro Tile Solutions static site.

Run from anywhere:  python _src/build.py
Reads _src/content/services/*.json and _src/content/areas/*.json, writes <slug>/index.html at the repo root.
Core pages (home, about, our work, faq, quote, hubs) are written in this file.
"""
import json, html, pathlib, datetime, re, os

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
DOMAIN = "https://protilesolutions.ca"
PHONE = "(705) 772-7066"
TEL = "tel:+17057727066"
SMS = "sms:+17057727066"
EMAIL = "jhenryinstallations@gmail.com"
TODAY = datetime.date.today().isoformat()
# TODO before launch: set the real GTM container. Leave "" to omit tracking code.
GTM_ID = ""

SERVICE_ORDER = [
    ("bathroom-renovations", "Bathroom Renovations"),
    ("custom-tile-showers", "Custom Tile Showers"),
    ("walk-in-showers", "Walk-In & Curbless Showers"),
    ("tub-to-shower-conversion", "Tub to Shower Conversion"),
    ("bathtub-shower-replacement", "Bathtub & Shower Insert Replacement"),
    ("glass-shower-doors", "Glass Shower Doors"),
    ("kitchen-backsplash-installation", "Kitchen Backsplash Installation"),
    ("kitchen-renovations", "Kitchen Renovations"),
    ("tile-installation", "Tile Installation"),
    ("flooring-installation", "Flooring Installation"),
    ("heated-floors", "Heated Floors"),
    ("fireplace-tile", "Fireplace Tile & Feature Walls"),
    ("outdoor-tile", "Outdoor & Patio Tile"),
    ("tile-grout-repair", "Tile & Grout Repair"),
    ("mold-moisture-assessments", "Mold & Moisture Assessments"),
    ("commercial-tile", "Commercial Tile"),
    ("floor-store-at-your-door", "Floor Store at Your Door"),
    ("bathroom-products", "Showers, Tubs & Vanities"),
]
TOWNS = [("haliburton", "Haliburton"), ("minden", "Minden"), ("bracebridge", "Bracebridge"), ("orillia", "Orillia"),
         ("lindsay", "Lindsay"), ("gravenhurst", "Gravenhurst"), ("huntsville", "Huntsville"), ("bancroft", "Bancroft"),
         ("lakefield", "Lakefield"), ("bobcaygeon", "Bobcaygeon"), ("fenelon-falls", "Fenelon Falls"),
         ("peterborough", "Peterborough"), ("barrie", "Barrie")]

def load(kind):
    out = {}
    for p in sorted((SRC / "content" / kind).glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as err:
            print(f"SKIP {p.name}: {err}")
            continue
        out[d["slug"]] = d
    return out

SERVICES = load("services")
AREAS = load("areas")

def label(slug):
    if slug in SERVICES:
        return SERVICES[slug].get("nav_label") or dict(SERVICE_ORDER).get(slug, slug)
    return dict(SERVICE_ORDER).get(slug, slug)

def blurb(slug):
    return SERVICES.get(slug, {}).get("card_blurb", "")

def live_services():
    return [(s, l) for s, l in SERVICE_ORDER if s in SERVICES]

def area_slug(town, kind):
    return f"{'bathroom-renovations' if kind == 'bathroom' else 'tile-installer'}-{town}"

def e(s):
    return html.escape(s, quote=True)

LOGO_DARK = '<img class="mark" src="/assets/logo/mark-tiles.svg" width="40" height="40" alt=""><span class="wordmark">PRO TILE SOLUTIONS</span>'
LOGO_LIGHT = '<img class="mark" src="/assets/logo/mark-tiles-light.svg" width="40" height="40" alt=""><span class="wordmark">PRO TILE SOLUTIONS</span>'

# ---------------------------------------------------------------- photos
# key: (file stem in assets/img, alt text, caption). Captions never name a town: we don't know where each job was.
PHOTOS = {
    "freestanding-shower": ("custom-tile-shower-freestanding-tub-bathroom-renovation", "Bathroom renovation with a floor-to-ceiling tile shower, rain head, recessed niche and a freestanding tub", "Walk-in tile shower with a freestanding tub"),
    "niche-shower": ("custom-tile-shower-niches-bench", "Custom tile shower with diagonal stone-look tile, glass mosaic accent bands, two recessed niches and a built-in bench", "Custom tile shower with two niches and a bench"),
    "glass-shower": ("neo-angle-glass-shower-mosaic-tile", "Neo-angle frameless glass shower with grey wall tile, a mosaic border, recessed niche, corner seat and pebble floor", "Neo-angle glass shower with a mosaic border"),
    "glass-door-shower": ("tile-shower-glass-door-niche", "Tiled shower with a frameless glass door, recessed niche and pebble mosaic floor beside a vanity", "Tiled shower with a glass door and pebble floor"),
    "tub-surround": ("marble-look-tile-tub-surround", "Marble-look porcelain tile tub surround with a tiled ceiling, new tub still in its protective wrap", "Marble-look tile tub surround, just finished"),
    "porcelain-ensuite": ("glazed-porcelain-floor-tile-ensuite", "Ensuite with polished glazed porcelain floor tile, a frameless glass shower and a freestanding tub", "Glazed porcelain floor tile in an ensuite"),
    "kitchen": ("kitchen-backsplash-tile-island", "Kitchen with a tile backsplash, white shaker cabinets and a stone-wrapped island", "Kitchen backsplash and stone-wrapped island"),
    "stone-fireplace": ("stone-mosaic-tile-fireplace-wall", "Floor-to-ceiling stone mosaic tile wall around a wood-burning fireplace, during installation", "Stone mosaic fireplace wall, mid-install"),
    "fireplace-wall": ("large-format-tile-fireplace-feature-wall", "Large format marble-look tile feature wall with a recessed fireplace opening, during installation", "Large format tile feature wall, mid-install"),
}
# Free-licence stock (Unsplash licence, see _src/process_stock.py). Used for banners and cards only.
STOCK_ALT = {
    "home": "Modern bathroom with a walk-in glass shower, recessed niche, freestanding tub and double vanity",
    "home-subway": "White bevelled subway tile wall with a wood shelf",
    "bathroom-renovations": "Renovated bathroom with marble-look wall tile, a white double vanity and round mirrors",
    "custom-tile-showers": "Marble-look tile shower with a frameless glass panel, linear niche and matte black fixtures",
    "walk-in-showers": "Walk-in glass shower with a tiled bench beside a white vanity with a black stone top",
    "tub-to-shower-conversion": "Walk-in shower with large dark wall tile, a recessed niche and a rain head",
    "bathtub-shower-replacement": "Bright bathroom with a freestanding bathtub, vessel sinks and a wood vanity",
    "glass-shower-doors": "Frameless glass shower enclosure with a grey double vanity and a freestanding tub",
    "kitchen-backsplash-installation": "White subway tile kitchen backsplash behind a range with white shaker cabinets",
    "kitchen-renovations": "Renovated kitchen with a mosaic tile backsplash, stainless range hood and light cabinets",
    "tile-installation": "Large format porcelain tile on a bathroom floor and shower walls",
    "flooring-installation": "Living room with wide plank hardwood flooring and a fireplace",
    "heated-floors": "Bathroom with large format porcelain floor and wall tile, a tub and a floating vanity",
    "fireplace-tile": "Living room with a tiled fireplace surround and a wood mantel",
    "outdoor-tile": "Backyard patio with large porcelain pavers and outdoor furniture",
    "tile-grout-repair": "Close-up of hexagon mosaic tile and grout lines",
    "mold-moisture-assessments": "Wall with dark mold and moisture staining",
    "commercial-tile": "Hotel-style bathroom with patterned floor tile, a glass shower and a freestanding tub",
    "floor-store-at-your-door": "Fan of vinyl plank flooring samples in different wood tones",
    "bathroom-products": "Bathroom with a freestanding tub, glass shower, wood vanity and matte black fixtures",
}
from process_stock import STOCK
for _k, (_stem, _id) in STOCK.items():
    PHOTOS["s:" + _k] = (_stem, STOCK_ALT[_k], "")

IMG_DIR = ROOT / "assets" / "img"

def _sizes(stem):
    out = []
    for f in IMG_DIR.glob(f"{stem}-*.webp"):
        m = re.match(re.escape(stem) + r"-(\d+)\.webp$", f.name)
        if m:
            out.append(int(m.group(1)))
    return sorted(out)

def _dims(stem, w):
    from PIL import Image
    with Image.open(IMG_DIR / f"{stem}-{w}.webp") as im:
        return im.size

def photo(key, cls="", eager=False, sizes="(max-width: 960px) 100vw, 50vw", caption=False):
    if not key or key not in PHOTOS:
        return ""
    stem, alt, cap = PHOTOS[key]
    ws = _sizes(stem)
    w, h = _dims(stem, ws[-1])
    srcset = ", ".join(f"/assets/img/{stem}-{x}.webp {x}w" for x in ws)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    fc = f"<figcaption>Our work: {e(cap)}</figcaption>" if caption and cap else ""
    return (f'<figure class="photo {cls}"><img src="/assets/img/{stem}-{ws[-1]}.webp" srcset="{srcset}" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{e(alt)}" {load} decoding="async">{fc}</figure>')

def hero_bg(key):
    if not key or key not in PHOTOS:
        return ""
    stem, alt, _ = PHOTOS[key]
    ws = [w for w in _sizes(stem) if w >= 960] or _sizes(stem)
    srcset = ", ".join(f"/assets/img/{stem}-{x}.webp {x}w" for x in ws)
    return f'<img class="hero-bg" src="/assets/img/{stem}-{ws[-1]}.webp" srcset="{srcset}" sizes="100vw" alt="{e(alt)}" fetchpriority="high">'

def og_url(key):
    return f"{DOMAIN}/assets/img/og/{PHOTOS[key][0]}.jpg"

# service slug -> (hero photo, in-article photo)
SERVICE_PHOTO = {
    "bathroom-renovations": ("s:bathroom-renovations", "glass-door-shower"),
    "custom-tile-showers": ("s:custom-tile-showers", "niche-shower"),
    "walk-in-showers": ("s:walk-in-showers", "glass-door-shower"),
    "tub-to-shower-conversion": ("s:tub-to-shower-conversion", "niche-shower"),
    "bathtub-shower-replacement": ("s:bathtub-shower-replacement", "tub-surround"),
    "glass-shower-doors": ("s:glass-shower-doors", "glass-shower"),
    "kitchen-backsplash-installation": ("s:kitchen-backsplash-installation", "kitchen"),
    "kitchen-renovations": ("s:kitchen-renovations", "kitchen"),
    "tile-installation": ("s:tile-installation", "fireplace-wall"),
    "flooring-installation": ("s:flooring-installation", "porcelain-ensuite"),
    "heated-floors": ("s:heated-floors", "porcelain-ensuite"),
    "fireplace-tile": ("s:fireplace-tile", "stone-fireplace"),
    "outdoor-tile": ("s:outdoor-tile", None),
    "tile-grout-repair": ("s:tile-grout-repair", "niche-shower"),
    "mold-moisture-assessments": ("s:mold-moisture-assessments", None),
    "commercial-tile": ("s:commercial-tile", "porcelain-ensuite"),
    "floor-store-at-your-door": ("s:floor-store-at-your-door", None),
    "bathroom-products": ("s:bathroom-products", "glass-shower"),
}
AREA_PHOTOS = {
    "bathroom": ["s:home", "s:bathroom-renovations", "s:custom-tile-showers", "s:walk-in-showers", "s:glass-shower-doors", "s:bathroom-products", "s:bathtub-shower-replacement"],
    "tile": ["s:tile-installation", "s:fireplace-tile", "s:kitchen-backsplash-installation", "s:flooring-installation", "s:heated-floors", "s:custom-tile-showers"],
}
AREA_OWN = {
    "bathroom": ["niche-shower", "glass-door-shower", "glass-shower", "tub-surround", "porcelain-ensuite", "freestanding-shower"],
    "tile": ["fireplace-wall", "stone-fireplace", "kitchen", "porcelain-ensuite", "niche-shower"],
}

BUSINESS_LD = {
    "@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "@id": DOMAIN + "/#business",
    "name": "Pro Tile Solutions", "url": DOMAIN + "/", "telephone": "+1-705-772-7066", "email": EMAIL,
    "logo": DOMAIN + "/assets/logo/logo.png", "image": DOMAIN + "/assets/img/og/custom-tile-shower-niches-bench.jpg",
    "description": "Bathroom renovations, custom tile showers, tile and flooring installation across Haliburton, Minden and the surrounding towns.",
    "founder": {"@type": "Person", "name": "Jason Henry"},
    "address": {"@type": "PostalAddress", "addressLocality": "Haliburton", "addressRegion": "ON", "addressCountry": "CA"},
    "areaServed": [{"@type": "City", "name": f"{t}, ON"} for _, t in TOWNS],
    "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "18:00"}],
    "priceRange": "$$",
}

# ---------------------------------------------------------------- shell

def header():
    svc = "".join(f'<a href="/{s}/">{e(l)}</a>' for s, l in live_services())
    areas = "".join(f'<a href="/{area_slug(s, "bathroom")}/">{t}</a>' for s, t in TOWNS if area_slug(s, "bathroom") in AREAS)
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="topbar">Free on-site quotes in Haliburton, Minden and surrounding towns<span class="hide-sm">. Call or text </span> <a href="{TEL}">{PHONE}</a></div>
<header class="site-header"><div class="wrap header-inner">
<a class="brand" href="/" aria-label="Pro Tile Solutions home">{LOGO_DARK}</a>
<nav class="nav" aria-label="Main">
<ul>
<li class="has-drop"><button aria-expanded="false">Services<span class="caret"></span></button><div class="dropdown mega"><a class="all" href="/services/">All services</a>{svc}</div></li>
<li class="has-drop"><button aria-expanded="false">Service Areas<span class="caret"></span></button><div class="dropdown"><a class="all" href="/service-areas/">All service areas</a>{areas}</div></li>
<li><a href="/our-work/">Our Work</a></li>
<li><a href="/about/">About</a></li>
<li><a href="/faq/">FAQ</a></li>
</ul>
</nav>
<div class="header-cta"><a class="header-phone" href="{TEL}">{PHONE}</a><a class="btn btn-primary" href="/free-quote/">Free Quote</a>
<button class="menu-toggle" aria-label="Open menu" aria-expanded="false"><span></span><span></span><span></span></button></div>
</div></header>'''

def footer():
    svc = "".join(f'<li><a href="/{s}/">{e(l)}</a></li>' for s, l in live_services()[:10])
    areas = "".join(f'<li><a href="/{area_slug(s, "bathroom")}/">{t}</a></li>' for s, t in TOWNS if area_slug(s, "bathroom") in AREAS)
    return f'''<footer class="site-footer"><div class="wrap">
<div class="foot-grid">
<div class="foot-brand"><div class="foot-logo">{LOGO_LIGHT}</div><p>Family-run bathroom renovation and tile company based in Haliburton and Minden. Schluter certified and $2 million liability insured. The Henry family has over 45 years in tile.</p>
<p><a href="{TEL}"><strong>{PHONE}</strong></a> (call or text)<br><a href="mailto:{EMAIL}">{EMAIL}</a><br>Monday to Friday, 9am to 6pm</p></div>
<div><h4>Services</h4><ul>{svc}<li><a href="/services/">All services</a></li></ul></div>
<div><h4>Service Areas</h4><ul>{areas}<li><a href="/service-areas/">All service areas</a></li></ul></div>
<div><h4>Company</h4><ul><li><a href="/about/">About Us</a></li><li><a href="/our-work/">Our Work</a></li><li><a href="/faq/">FAQ</a></li><li><a href="/free-quote/">Free Quote</a></li><li><a href="/privacy/">Privacy Policy</a></li></ul></div>
</div>
<div class="foot-bottom"><span>&copy; <span id="yr">{datetime.date.today().year}</span> Pro Tile Solutions. All rights reserved.</span><span>Based in Haliburton and Minden, Ontario</span></div>
</div></footer>
<div class="mobile-bar"><a href="{TEL}">Call / Text</a><a href="/free-quote/">Free Quote</a></div>'''

def page(path, title, desc, body, ld=None, noindex=False, og="niche-shower"):
    canonical = DOMAIN + path
    ld_blocks = [BUSINESS_LD] + (ld or [])
    lds = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld_blocks)
    gtm_head = gtm_body = ""
    if GTM_ID:
        gtm_head = f"<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>"
        gtm_body = f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    return f'''<!DOCTYPE html>
<html lang="en-CA">
<head>
{gtm_head}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="Pro Tile Solutions"><meta property="og:locale" content="en_CA"><meta property="og:image" content="{og_url(og)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/logo/favicon.png" type="image/png"><link rel="apple-touch-icon" href="/assets/logo/favicon.png">
<link rel="preload" href="/assets/fonts/air-america-regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/static/style.css">
{lds}
</head>
<body>
{gtm_body}
{header()}
<main id="main">
{body}
</main>
{footer()}
<script src="/static/main.js" defer></script>
</body>
</html>
'''

# ---------------------------------------------------------------- blocks

def ph(label, cls=""):
    return f'<div class="ph {cls}" role="img" aria-label="{e(label)}"><span>Photo: {e(label)}</span></div>'

def crumbs(items):
    parts = ['<a href="/">Home</a>'] + [f'<a href="{u}">{e(n)}</a>' if u else e(n) for n, u in items]
    return '<div class="crumbs">' + " / ".join(parts) + "</div>"

def crumbs_ld(items):
    lst = [{"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"}]
    for i, (n, u) in enumerate(items, 2):
        lst.append({"@type": "ListItem", "position": i, "name": n, "item": DOMAIN + (u or "")})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": lst}

def faq_html(faqs, title="Frequently Asked Questions", eyebrow="FAQ", cls="section alt"):
    items = "".join(f"<details><summary>{e(f['q'])}</summary><p>{f['a']}</p></details>" for f in faqs)
    return f'<section class="{cls}"><div class="wrap"><div class="section-head"><span class="eyebrow">{eyebrow}</span><h2>{e(title)}</h2></div><div class="faq">{items}</div></div></section>'

def faq_ld(faqs):
    strip = lambda s: re.sub(r"<[^>]+>", "", s)
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": strip(f["q"]), "acceptedAnswer": {"@type": "Answer", "text": strip(f["a"])}} for f in faqs]}

def cta_band(h="Book Your Free On-Site Quote", p="We come to you, measure the space, bring tile and flooring options to look at, and give you a clear quote. No charge and no pressure."):
    return f'''<section class="cta-band"><div class="wrap"><h2>{e(h)}</h2><p>{e(p)}</p>
<div class="btn-row"><a class="btn btn-light" href="{TEL}">Call or Text {PHONE}</a><a class="btn btn-primary" href="/free-quote/">Get a Free Quote</a></div></div></section>'''

def service_cards(slugs, cols="g3"):
    cards = "".join(f'<a class="card has-img" href="/{s}/">{photo("s:" + s, "card-img", sizes="(max-width: 620px) 100vw, (max-width: 960px) 50vw, 380px")}<h3>{e(label(s))}</h3><p>{e(blurb(s))}</p><span class="more">Learn more &rarr;</span></a>' for s in slugs if s in SERVICES)
    return f'<div class="grid {cols}">{cards}</div>'

def area_links(kind="bathroom"):
    out = []
    for s, t in TOWNS:
        b, tl = area_slug(s, "bathroom"), area_slug(s, "tile")
        if kind == "both":
            links = []
            if b in AREAS: links.append(f'<a href="/{b}/">Bathroom renovations</a>')
            if tl in AREAS: links.append(f'<a href="/{tl}/">Tile installer</a>')
            if links:
                out.append(f'<div class="card"><h3>{t}</h3><p>{" &middot; ".join(links)}</p></div>')
        else:
            sl = area_slug(s, kind)
            if sl in AREAS:
                out.append(f'<a href="/{sl}/">{t}<span aria-hidden="true">&rarr;</span></a>')
    if kind == "both":
        return '<div class="grid g3">' + "".join(out) + "</div>"
    return '<div class="area-list">' + "".join(out) + "</div>"

def side(extra_links):
    links = "".join(f'<li><a href="/{s}/">{e(label(s) if s in SERVICES else AREAS.get(s, {}).get("h1", s))}</a></li>' for s in extra_links)
    return f'''<aside class="sidebar">
<div class="side-box cta"><h3>Free On-Site Quote</h3><p>We come to your home or cottage, measure, show you options and quote the job. No charge.</p><a class="btn btn-primary" href="/free-quote/">Get a Free Quote</a><a class="btn btn-light" href="{TEL}">{PHONE}</a></div>
<div class="side-box"><h3>Why Pro Tile</h3><ul class="checks"><li>Henry family, over 45 years in tile</li><li>Schluter certified installers</li><li>Lifetime leak warranty on custom tile shower bases</li><li>$2 million liability insured</li><li>Family-run crew</li></ul></div>
{f'<div class="side-box"><h3>Related</h3><ul>{links}</ul></div>' if links else ''}
</aside>'''

def sections_html(sections):
    out = []
    for s in sections:
        ps = "".join(f"<p>{p}</p>" for p in s.get("paragraphs", []))
        bl = s.get("bullets") or []
        ul = '<ul class="checks">' + "".join(f"<li>{b}</li>" for b in bl) + "</ul>" if bl else ""
        out.append(f"<h2>{e(s['h2'])}</h2>{ps}{ul}")
    return "".join(out)

def process_html(steps, title="How the Job Works"):
    st = "".join(f'<div class="step"><h3>{e(s["title"])}</h3><p>{s["text"]}</p></div>' for s in steps)
    return f'<section class="section"><div class="wrap"><div class="section-head"><span class="eyebrow">Our Process</span><h2>{e(title)}</h2></div><div class="steps">{st}</div></div></section>'

# ---------------------------------------------------------------- service + area pages

def render_service(d):
    path = f"/{d['slug']}/"
    hero_p, inline_p = SERVICE_PHOTO.get(d["slug"], (None, None))
    bc = [("Services", "/services/"), (label(d["slug"]), None)]
    price = f'<div class="price-box"><b>Pricing</b><p style="margin:.3em 0 0">{d["price_note"]}</p></div>' if d.get("price_note") else ""
    included = '<h2>What Is Included</h2><ul class="checks two">' + "".join(f"<li>{i}</li>" for i in d.get("included", [])) + "</ul>" if d.get("included") else ""
    body = f'''<section class="hero simple{' has-bg' if hero_p else ''}">{hero_bg(hero_p)}<div class="wrap"><div>{crumbs(bc)}<span class="kicker">{e(d.get("kicker",""))}</span><h1>{e(d["h1"])}</h1><p class="hero-sub">{e(d.get("hero_sub",""))}</p>
<div class="btn-row"><a class="btn btn-primary" href="/free-quote/">Get a Free Quote</a><a class="btn btn-light" href="{TEL}">Call or Text {PHONE}</a></div></div>
</div></section>
<section class="section"><div class="wrap layout"><article class="content">
{"".join(f"<p>{p}</p>" for p in d.get("intro", []))}
{price}
{photo(inline_p, "inline", sizes="(max-width: 960px) 100vw, 700px", caption=True)}
{sections_html(d.get("sections", []))}
{included}
</article>{side(d.get("related", []))}</div></section>
{process_html(d["process"]) if d.get("process") else ""}
{faq_html(d.get("faqs", []), f"{label(d['slug'])} Questions") if d.get("faqs") else ""}
<section class="section"><div class="wrap"><div class="section-head"><span class="eyebrow">Where We Work</span><h2>Serving Haliburton, Minden and Surrounding Towns</h2><p class="lead">We travel up to about two hours from our home base in Haliburton and Minden.</p></div>{area_links("bathroom")}</div></section>
{cta_band()}'''
    ld = [crumbs_ld(bc), {"@context": "https://schema.org", "@type": "Service", "name": label(d["slug"]), "serviceType": label(d["slug"]),
          "provider": {"@id": DOMAIN + "/#business"}, "areaServed": [t for _, t in TOWNS], "url": DOMAIN + path}]
    if hero_p: ld[1]["image"] = og_url(hero_p)
    if d.get("faqs"): ld.append(faq_ld(d["faqs"]))
    return path, page(path, d["meta_title"], d["meta_description"], body, ld, og=hero_p or "niche-shower")

def render_area(d):
    path = f"/{d['slug']}/"
    town = d["slug"].split("-")[-1]
    town_i = [t for t, _ in TOWNS].index(town) if town in [t for t, _ in TOWNS] else 0
    pics = AREA_PHOTOS["bathroom" if d["type"] == "bathroom" else "tile"]
    own = AREA_OWN["bathroom" if d["type"] == "bathroom" else "tile"]
    hero_p, inline_p = pics[town_i % len(pics)], own[town_i % len(own)]
    bc = [("Service Areas", "/service-areas/"), (d["h1"], None)]
    other = area_slug(d["slug"].split("-")[-1], "tile" if d["type"] == "bathroom" else "bathroom")
    other_link = f'<p>Looking for something else in {e(d["town"])}? See our <a href="/{other}/">{"tile installation" if d["type"]=="bathroom" else "bathroom renovation"} page for {e(d["town"])}</a>.</p>' if other in AREAS else ""
    local = d.get("local") or {}
    nearby = "".join(f'<a href="/{n}/">{e(AREAS[n]["town"])}<span aria-hidden="true">&rarr;</span></a>' for n in d.get("nearby", []) if n in AREAS)
    body = f'''<section class="hero simple has-bg">{hero_bg(hero_p)}<div class="wrap"><div>{crumbs(bc)}<span class="kicker">{e(d.get("kicker",""))}</span><h1>{e(d["h1"])}</h1><p class="hero-sub">{e(d.get("hero_sub",""))}</p>
<div class="btn-row"><a class="btn btn-primary" href="/free-quote/">Get a Free Quote</a><a class="btn btn-light" href="{TEL}">Call or Text {PHONE}</a></div></div>
</div></section>
<section class="section"><div class="wrap layout"><article class="content">
{"".join(f"<p>{p}</p>" for p in d.get("intro", []))}
{photo(inline_p, "inline", sizes="(max-width: 960px) 100vw, 700px", caption=True)}
{f"<h2>{e(local['h2'])}</h2>" + "".join(f"<p>{p}</p>" for p in local.get("paragraphs", [])) if local else ""}
{sections_html(d.get("sections", []))}
{other_link}
</article>{side(d.get("featured_services", [])[:4])}</div></section>
<section class="section alt"><div class="wrap"><div class="section-head"><span class="eyebrow">Services in {e(d["town"])}</span><h2>What We Do in {e(d["town"])}</h2></div>{service_cards(d.get("featured_services", []), "g4")}</div></section>
{faq_html(d.get("faqs", []), f"{d['town']} Questions", cls="section")}
{f'<section class="section alt"><div class="wrap"><div class="section-head"><span class="eyebrow">Nearby</span><h2>We Also Work Near {e(d["town"])}</h2></div><div class="area-list">{nearby}</div></div></section>' if nearby else ""}
{cta_band(f"Free On-Site Quotes in {d['town']}")}'''
    ld = [crumbs_ld(bc)]
    if d.get("faqs"): ld.append(faq_ld(d["faqs"]))
    return path, page(path, d["meta_title"], d["meta_description"], body, ld, og=hero_p)

# ---------------------------------------------------------------- core pages

HOME_FAQS = [
    {"q": "Do you charge for a quote?", "a": f"No. The on-site visit and quote are free. We come to your home or cottage, measure the space, talk through what you want, bring tile and flooring options to look at, and give you a clear price. Call or text <a href=\"{TEL}\">{PHONE}</a> to book a time."},
    {"q": "How long does a bathroom renovation take?", "a": "A typical 100 sq ft bathroom with a new shower, toilet and vanity takes about 3 to 4 days once we start. Many custom tile showers and tub or shower replacements are done in 2 to 3 days. We give you the schedule in your quote so you know what to expect."},
    {"q": "How much does a custom tile shower cost?", "a": "A custom tile shower for a standard 5 ft by 3 ft space starts at $4,000. An acrylic shower insert for the same size starts at $1,800, including labour and material. Your price depends on the tile, the layout, niches and benches, and what we find behind the old walls, so call for details."},
    {"q": "What areas do you serve?", "a": "We are based in Haliburton and Minden and travel up to about two hours. That covers Haliburton County, Bancroft, Bracebridge, Gravenhurst, Huntsville, Orillia, Lindsay, Lakefield, Bobcaygeon and Fenelon Falls, with Peterborough and Barrie on the outer edge. See our <a href=\"/service-areas/\">service areas</a> page."},
    {"q": "Do you warranty your work?", "a": "Yes. Our custom tile shower bases carry a lifetime warranty against leaking. That warranty covers the shower base we build. It does not cover plumbing work or clogged drains. We are also $2 million liability insured."},
    {"q": "Do I have to buy my own tile?", "a": "No. Our floor store at your door service brings tile and flooring options to your home. If nothing there suits you, you can pick something at a local flooring store and we either source it or you buy it there. Learn more on our <a href=\"/floor-store-at-your-door/\">floor store at your door</a> page."},
    {"q": "Do you work on cottages?", "a": "Yes. Cottage owners are a big part of our work. We know the issues cottages bring, like moisture in buildings that sit closed over winter, hard well water and tight access, and we plan the job around them."},
    {"q": "Do you do plumbing and electrical?", "a": "We bring in plumbers and electricians for that part of the job and schedule them as part of your renovation. Our own crew handles the demolition, drywall, waterproofing, tile, flooring, vanities, glass doors and finishing."},
]

def home():
    top = ["bathroom-renovations", "custom-tile-showers", "walk-in-showers", "tub-to-shower-conversion", "bathtub-shower-replacement",
           "kitchen-backsplash-installation", "tile-installation", "flooring-installation", "heated-floors"]
    body = f'''<section class="hero has-bg"><img class="hero-bg" src="/assets/img/large-format-bathroom-floor-tile-1600.webp" srcset="/assets/img/large-format-bathroom-floor-tile-960.webp 960w, /assets/img/large-format-bathroom-floor-tile-1600.webp 1600w" sizes="100vw" alt="" fetchpriority="high"><div class="wrap"><div>
<span class="kicker">Haliburton &middot; Minden &middot; Bracebridge &middot; Orillia</span>
<h1>Bathroom Renovations and Custom Tile in Haliburton and Minden</h1>
<p class="hero-sub">Pro Tile Solutions is run by the Henry family, with over 45 years of experience in tile. We are Schluter certified and build custom tile showers, full bathroom renovations, backsplashes and floors for homes and cottages across Haliburton County and the surrounding towns.</p>
<div class="btn-row"><a class="btn btn-primary" href="/free-quote/">Get a Free Quote</a><a class="btn btn-light" href="{TEL}">Call or Text {PHONE}</a></div>
<ul class="hero-points"><li><span class="tick"></span>Lifetime leak warranty on custom tile shower bases</li><li><span class="tick"></span>Schluter certified installers</li><li><span class="tick"></span>Most showers done in 2 to 3 days</li><li><span class="tick"></span>$2 million liability insured</li></ul>
</div>
<div class="hero-card"><h2>Free On-Site Quote</h2><p>We come to your home or cottage, measure the space, bring tile and flooring samples, and give you a clear price.</p>
<ul class="checks"><li>No charge, no pressure</li><li>Samples brought to your door</li><li>Clear quote with a schedule</li></ul>
<a class="btn btn-primary" href="/free-quote/">Book My Free Quote</a><a class="btn btn-outline" href="{TEL}">{PHONE}</a></div>
</div></section>
<section class="stats"><div class="wrap">
<div class="stat"><b>24</b><span>Years in tile and renovation</span></div>
<div class="stat"><b>120</b><span>Projects completed</span></div>
<div class="stat"><b>2 to 3</b><span>Days for most custom showers</span></div>
<div class="stat"><b>Lifetime</b><span>Leak warranty on tile shower bases</span></div>
</div></section>
<section class="section"><div class="wrap">
<div class="section-head"><span class="eyebrow">What We Do</span><h2>Bathroom, Shower, Tile and Flooring Services</h2><p class="lead">Bathrooms are what we do best. We handle the whole job from demolition to the last bead of caulk, and bring in plumbers and electricians when the job needs them.</p></div>
{service_cards(top)}
<div class="btn-row"><a class="btn btn-outline" href="/services/">See All Services</a></div>
</div></section>
<section class="section alt"><div class="wrap split">
{photo("s:floor-store-at-your-door", "tall")}
<div><span class="eyebrow">Floor Store at Your Door</span><h2>We Bring the Showroom to Your Home</h2>
<p>The nearest tile showroom can be a long drive from a cottage on a back lake. So we bring the options to you. At your on-site visit we show you tile and flooring samples in the room where they will go, in your own light.</p>
<p>If nothing we bring suits you, you can choose something at a local flooring store. We either source it for you or you buy it there, and we install it.</p>
<a class="btn btn-primary" href="/floor-store-at-your-door/">How It Works</a></div>
</div></section>
<section class="section"><div class="wrap">
<div class="section-head center"><span class="eyebrow">Why Pro Tile Solutions</span><h2>Why Homeowners and Cottage Owners Call Us</h2></div>
<div class="grid g3">
<div class="card"><h3>Over 45 Years in the Family</h3><p>Tile is the Henry family trade. Jason started tiling as a kid on his dad's job sites, then spent years in tile sales and installation in Toronto and Durham Region before bringing the business home to Haliburton.</p></div>
<div class="card"><h3>Schluter Certified</h3><p>We build showers with Schluter waterproofing systems and are certified to install them. That is what lets us put a lifetime leak warranty on our custom tile shower bases.</p></div>
<div class="card"><h3>Family-Run Crew</h3><p>Jason, his dad and his uncle are the main installers on a team of six.</p></div>
<div class="card"><h3>Fast Turnarounds</h3><p>Most custom tile showers and tub or shower replacements are done in 2 to 3 days. A typical 100 sq ft bathroom takes about 3 to 4 days.</p></div>
<div class="card"><h3>Moisture and Mold Know-How</h3><p>We offer moisture and mold assessments, so we check what is behind the old tile and fix the cause, not just the surface.</p></div>
<div class="card"><h3>One Call for the Whole Job</h3><p>Demo, drywall, waterproofing, tile, flooring, vanities and glass doors are done by our crew. We schedule the plumber and electrician for you.</p></div>
</div></div></section>
<section class="section dark"><div class="wrap split">
<div><span class="eyebrow" style="color:#abc0e4">Pricing</span><h2>Straightforward Starting Prices</h2><p class="lead">Every bathroom is different, so your final price comes from the on-site visit. Here are starting prices for two common jobs.</p>
<a class="btn btn-primary" href="/free-quote/">Get My Exact Price</a></div>
<div class="grid">
<div class="card"><h3>Custom Tile Shower</h3><p><strong style="font-size:1.6rem;color:#1a283b">From $4,000</strong><br>Standard 5 ft x 3 ft shower, built on a Schluter waterproofing system, with a lifetime leak warranty on the base.</p><a class="more" href="/custom-tile-showers/">Custom tile showers &rarr;</a></div>
<div class="card"><h3>Acrylic Shower Insert</h3><p><strong style="font-size:1.6rem;color:#1a283b">From $1,800</strong><br>Standard 5 ft x 3 ft insert, labour and material included. A fast, low-maintenance option.</p><a class="more" href="/bathtub-shower-replacement/">Tub and shower replacement &rarr;</a></div>
</div></div></section>
{process_html([
 {"title": "Call or Text", "text": f"Reach us at {PHONE} or send the quote form. Tell us about the room and the timeline."},
 {"title": "Free On-Site Visit", "text": "We measure, check the condition of the space, and bring tile and flooring samples to your door."},
 {"title": "Clear Quote", "text": "You get a clear price and a schedule. We explain what is included and what could change it."},
 {"title": "Build", "text": "Our crew does the work, with plumbing and electrical brought in when needed."},
 {"title": "Walkthrough", "text": "We walk the finished job with you, go over care and the warranty, and clean up."},
], "From First Call to Finished Bathroom")}
<section class="section alt"><div class="wrap">
<div class="section-head"><span class="eyebrow">Our Work</span><h2>Recent Showers, Bathrooms and Tile</h2><p class="lead">A look at the kind of work we do across Haliburton County and the surrounding towns.</p></div>
<div class="grid g3 gallery">{photo("glass-shower", "tile", sizes="(max-width: 620px) 100vw, 33vw", caption=True)}{photo("freestanding-shower", "tile", sizes="(max-width: 620px) 100vw, 33vw", caption=True)}{photo("kitchen", "tile", sizes="(max-width: 620px) 100vw, 33vw", caption=True)}</div>
<div class="btn-row"><a class="btn btn-outline" href="/our-work/">See Our Work</a></div>
</div></section>
<section class="section"><div class="wrap">
<div class="section-head"><span class="eyebrow">Service Areas</span><h2>Where We Work</h2><p class="lead">Based in Haliburton and Minden, we travel up to about two hours for bathroom renovations and tile work. Haliburton, Minden, Bracebridge and Orillia are our core areas.</p></div>
{area_links("bathroom")}
</div></section>
{faq_html(HOME_FAQS)}
{cta_band()}'''
    return "/", page("/", "Bathroom Renovations & Tile Haliburton | Pro Tile Solutions",
                     "Bathroom renovations, custom tile showers and tile installation in Haliburton and Minden. Schluter certified, 45+ years in the family. Free on-site quotes.",
                     body, [faq_ld(HOME_FAQS)])

def services_hub():
    groups = [
        ("Bathrooms and Showers", ["bathroom-renovations", "custom-tile-showers", "walk-in-showers", "tub-to-shower-conversion", "bathtub-shower-replacement", "glass-shower-doors"]),
        ("Kitchens, Tile and Flooring", ["kitchen-backsplash-installation", "kitchen-renovations", "tile-installation", "flooring-installation", "heated-floors", "fireplace-tile", "outdoor-tile"]),
        ("Repair, Commercial and More", ["tile-grout-repair", "mold-moisture-assessments", "commercial-tile", "floor-store-at-your-door", "bathroom-products"]),
    ]
    secs = "".join(f'<section class="section{" alt" if i % 2 else ""}"><div class="wrap"><div class="section-head"><h2>{g}</h2></div>{service_cards(s)}</div></section>' for i, (g, s) in enumerate(groups))
    bc = [("Services", None)]
    body = f'''<section class="hero simple"><div class="wrap"><div>{crumbs(bc)}<span class="kicker">Haliburton, Minden and surrounding towns</span><h1>Tile, Bathroom and Flooring Services</h1><p class="hero-sub">Everything we do, from full bathroom renovations and custom tile showers to backsplashes, heated floors and grout repair. Every job starts with a free on-site quote.</p>
<div class="btn-row"><a class="btn btn-primary" href="/free-quote/">Get a Free Quote</a><a class="btn btn-light" href="{TEL}">Call or Text {PHONE}</a></div></div></div></section>
{secs}{cta_band()}'''
    return "/services/", page("/services/", "Tile, Bathroom & Flooring Services | Pro Tile Solutions",
        "Bathroom renovations, custom tile showers, backsplashes, flooring, heated floors and tile repair across Haliburton, Minden and surrounding towns. Free quotes.", body, [crumbs_ld(bc)])

def areas_hub():
    bc = [("Service Areas", None)]
    body = f'''<section class="hero simple"><div class="wrap"><div>{crumbs(bc)}<span class="kicker">Up to two hours from Haliburton and Minden</span><h1>Service Areas</h1><p class="hero-sub">We are based in Haliburton and Minden and work across Haliburton County and the towns around it. Pick your town to see what we do there.</p></div></div></section>
<section class="section"><div class="wrap"><div class="section-head"><h2>Towns We Serve</h2><p class="lead">Haliburton, Minden, Bracebridge and Orillia are our core areas. Peterborough and Barrie are on the outer edge of our range.</p></div>{area_links("both")}</div></section>
<section class="section alt"><div class="wrap narrow content"><h2>Cottage Work Across the Region</h2><p>A large share of our work is on cottages and seasonal homes. Many are on back lakes or private roads, sit closed through the winter, and run on well water. We plan each job around the property, and we offer moisture and mold assessments for cottages that sit closed through the winter.</p><p>If your town is not listed but you are within about two hours of Haliburton, call or text <a href="{TEL}">{PHONE}</a> and ask. We will tell you straight whether we can do the job.</p></div></section>
{cta_band()}'''
    return "/service-areas/", page("/service-areas/", "Service Areas: Haliburton, Minden & Area | Pro Tile",
        "Pro Tile Solutions serves Haliburton, Minden, Bracebridge, Orillia, Lindsay, Huntsville, Gravenhurst, Bancroft, Lakefield, Bobcaygeon, Fenelon Falls, Peterborough and Barrie.", body, [crumbs_ld(bc)])

def about():
    bc = [("About", None)]
    body = f'''<section class="hero simple has-bg">{hero_bg("s:bathroom-renovations")}<div class="wrap"><div>{crumbs(bc)}<span class="kicker">Family Run</span><h1>About Pro Tile Solutions</h1><p class="hero-sub">The Henry family tile company from Haliburton, with over 45 years of experience, Schluter certified, and focused on bathrooms done right.</p>
<div class="btn-row"><a class="btn btn-primary" href="/free-quote/">Get a Free Quote</a></div></div></div></section>
<section class="stats"><div class="wrap">
<div class="stat"><b>45+</b><span>Years of Henry family experience</span></div><div class="stat"><b>7</b><span>Years as Pro Tile Solutions</span></div>
<div class="stat"><b>120</b><span>Projects completed</span></div><div class="stat"><b>6</b><span>People on the team</span></div>
</div></section>
<section class="section"><div class="wrap split top"><div class="content">
<span class="eyebrow">Our Story</span><h2>Learned on the Job Site, Brought Home to Haliburton</h2>
<p>Jason Henry got into tile by following his dad around job sites as a kid. Tile started as a summer job and turned into a career. He worked in tile sales and installation in Toronto and Durham Region, learning both sides of the business: what customers ask for, and what it takes to install it so it lasts.</p>
<p>About seven years ago he brought that experience home and started Pro Tile Solutions to serve Haliburton, Minden and the towns around them. Today the company is a team of six, and the main installers are still family: Jason, his dad and his uncle. The Henry name has been in tile for a long time, and the family has over 45 years of experience in the trade.</p>
<p>We are best at bathrooms. Custom tile showers, walk-in showers, tub replacements and full bathroom renovations make up most of our work, along with backsplashes, floors and fireplaces.</p>
</div>{photo("niche-shower", "", caption=True)}</div></section>
<section class="section alt"><div class="wrap">
<div class="section-head center"><span class="eyebrow">How We Work</span><h2>What You Can Count On</h2></div>
<div class="grid g3">
<div class="card"><h3>Waterproofing First</h3><p>A shower is only as good as what is behind the tile. We are Schluter certified and build our showers on Schluter systems, and our custom tile shower bases carry a lifetime leak warranty.</p></div>
<div class="card"><h3>Straight Answers</h3><p>You get a clear quote and a schedule after a free on-site visit. If we find something behind the walls that changes the job, we show you before we go further.</p></div>
<div class="card"><h3>Options at Your Door</h3><p>With our floor store at your door service, you choose tile and flooring in your own space instead of driving to a showroom.</p></div>
<div class="card"><h3>Trades Brought In When Needed</h3><p>Plumbing and electrical are done by trades we bring in and schedule. You still deal with one company.</p></div>
<div class="card"><h3>Built for Cottages</h3><p>We know cottages: seasonal moisture, hard well water and tricky access. We plan the job around them.</p></div>
<div class="card"><h3>Insured</h3><p>We carry $2 million in liability insurance on every job.</p></div>
</div></div></section>
<section class="section"><div class="wrap narrow content">
<span class="eyebrow">Who We Work With</span><h2>Homeowners, Cottage Owners, Designers and Businesses</h2>
<p>Most of our work is residential: homeowners and cottage owners updating a bathroom, kitchen or floor. We also work with designers who need an installer who follows a layout exactly.</p>
<p>About a fifth of our work is commercial, for hotels, resorts and real estate agents getting a property ready to list. See our <a href="/commercial-tile/">commercial tile</a> page for details.</p>
</div></section>
{cta_band("Talk to Jason About Your Project")}'''
    return "/about/", page("/about/", "About Pro Tile Solutions | Family Tile Crew in Haliburton",
        "Meet Pro Tile Solutions, a family-run, Schluter certified tile and bathroom renovation company in Haliburton led by Jason Henry.", body, [crumbs_ld(bc)])

def our_work():
    bc = [("Our Work", None)]
    groups = [
        ("Custom Tile Showers", "custom-tile-showers", ["niche-shower", "glass-shower", "glass-door-shower"]),
        ("Bathroom Renovations", "bathroom-renovations", ["freestanding-shower", "porcelain-ensuite", "tub-surround"]),
        ("Floors, Kitchens and Feature Walls", "tile-installation", ["kitchen", "stone-fireplace", "fireplace-wall"]),
    ]
    blocks = ""
    for i, (t, s, ks) in enumerate(groups):
        pics = "".join(photo(k, "tile", sizes="(max-width: 620px) 100vw, 33vw", caption=True) for k in ks)
        blocks += (f'<section class="section{" alt" if i % 2 else ""}"><div class="wrap"><div class="section-head"><h2>{t}</h2>'
                   f'<p class="lead"><a href="/{s}/">More about {t.lower()} &rarr;</a></p></div><div class="grid g3 gallery">{pics}</div></div></section>')
    body = (f"<!-- TODO: add more of Jason's photos as he sends them, with a short write-up per project (town, service, what was done, how long it took). -->"
            f'<section class="hero simple"><div class="wrap"><div>{crumbs(bc)}<span class="kicker">Showers, bathrooms, floors and fireplaces</span><h1>Our Work</h1>'
            f'<p class="hero-sub">A selection of custom tile showers, bathroom renovations, floors and feature walls from the 120 projects our crew has completed. Some photos were taken mid-install, before final clean-up.</p>'
            f'<div class="btn-row"><a class="btn btn-primary" href="/free-quote/">Get a Free Quote</a></div></div></div></section>'
            f'{blocks}{cta_band("Want Work Like This in Your Home?")}')
    gallery_ld = {"@context": "https://schema.org", "@type": "ImageGallery", "name": "Pro Tile Solutions project photos",
                  "image": [{"@type": "ImageObject", "contentUrl": og_url(k), "caption": PHOTOS[k][1]} for k in PHOTOS]}
    return "/our-work/", page("/our-work/", "Our Work: Tile Showers & Bathrooms | Pro Tile Solutions",
        "See custom tile showers, bathroom renovations, backsplashes and floors by Pro Tile Solutions across Haliburton, Minden and surrounding towns. Free quotes.",
        body, [crumbs_ld(bc), gallery_ld], og="glass-shower")

def faq_page():
    bc = [("FAQ", None)]
    extra = [
        {"q": "Do you have a minimum job size?", "a": "No. We take on small jobs like regrouting a shower or replacing a few cracked tiles, as well as full bathroom and kitchen renovations."},
        {"q": "Do you offer financing?", "a": "We do not offer financing. We accept all common payment methods. We go over payment terms with you when we quote the job."},
        {"q": "What are your hours?", "a": f"Monday to Friday, 9am to 6pm. You can call or text <a href=\"{TEL}\">{PHONE}</a>, or send the <a href=\"/free-quote/\">quote form</a> any time."},
        {"q": "Can I use a tile or waterproofing product I picked myself?", "a": "Usually, yes. We are happy to install tile you choose. For waterproofing we use Schluter systems. If you want a different system, we can talk about it, but our rates and guarantees may change because our lifetime leak warranty is based on the system we install."},
        {"q": "Do you sell showers, tubs and vanities?", "a": "Yes. We sell and install showers, bathtubs, glass shower and tub doors, fixtures and vanities. We do not have an online store, so ask at your on-site visit or see our <a href=\"/bathroom-products/\">bathroom products</a> page."},
        {"q": "When is your busy season?", "a": "Spring through fall is our busiest time, especially for cottages. We take on about 7 to 10 jobs a month, so booking your on-site visit early gives you the best choice of start dates."},
        {"q": "Do you do commercial work?", "a": "Yes. About 20% of our work is commercial, for hotels, resorts and real estate agents. See our <a href=\"/commercial-tile/\">commercial tile</a> page."},
    ]
    allf = HOME_FAQS + extra
    body = f'''<section class="hero simple"><div class="wrap"><div>{crumbs(bc)}<span class="kicker">Answers from Pro Tile Solutions</span><h1>Frequently Asked Questions</h1><p class="hero-sub">Common questions about bathroom renovations, tile showers, pricing, timelines and our service area. Each service page has more questions about that job.</p></div></div></section>
{faq_html(allf, "General Questions", cls="section")}
<section class="section alt"><div class="wrap"><div class="section-head"><h2>Questions About a Specific Service?</h2></div>{service_cards([s for s, _ in SERVICE_ORDER[:9]])}</div></section>
{cta_band("Still Have a Question?", "Call or text Jason directly. If it is easier to talk at your place, the on-site visit is free.")}'''
    return "/faq/", page("/faq/", "Tile & Bathroom Renovation FAQ | Pro Tile Solutions",
        "Answers about bathroom renovation costs, custom tile shower pricing, timelines, warranty and service areas from Pro Tile Solutions in Haliburton.", body, [crumbs_ld(bc), faq_ld(allf)])

def quote_page():
    bc = [("Free Quote", None)]
    body = f'''<section class="hero simple"><div class="wrap"><div>{crumbs(bc)}<span class="kicker">No charge, no pressure</span><h1>Get a Free On-Site Quote</h1><p class="hero-sub">Tell us about your project. We will confirm a time to visit, measure, bring samples, and give you a quote.</p></div></div></section>
<section class="section"><div class="wrap layout">
<div>
<div class="ghl-form"><iframe src="https://api.leadconnectorhq.com/widget/form/tthyAGz1eSDVwd5e64V9" style="width:100%;height:100%;border:none;border-radius:8px" id="inline-tthyAGz1eSDVwd5e64V9" data-layout="{{'id':'INLINE'}}" data-trigger-type="alwaysShow" data-trigger-value="" data-activation-type="alwaysActivated" data-activation-value="" data-deactivation-type="neverDeactivate" data-deactivation-value="" data-form-name="Request a Free Quote" data-height="1386" data-layout-iframe-id="inline-tthyAGz1eSDVwd5e64V9" data-form-id="tthyAGz1eSDVwd5e64V9" data-cookie-consent="true" data-cookie-consent-provider="auto" title="Request a Free Quote"></iframe>
<script src="https://link.msgsndr.com/js/form_embed.js"></script></div></div>
<aside class="sidebar"><div class="side-box cta"><h3>Rather Talk?</h3><p>Call or text Jason directly.</p><a class="btn btn-light" href="{TEL}">Call {PHONE}</a><a class="btn btn-primary" href="{SMS}">Text Us</a></div>
<div class="side-box"><h3>Contact</h3><p><strong>Phone (call or text):</strong><br><a href="{TEL}">{PHONE}</a></p><p><strong>Email:</strong><br><a href="mailto:{EMAIL}">{EMAIL}</a></p><p><strong>Hours:</strong><br>Monday to Friday, 9am to 6pm</p><p style="margin:0"><strong>Based in:</strong><br>Haliburton and Minden, Ontario. We come to you.</p></div>
<div class="side-box"><h3>What Happens Next</h3><ul class="checks"><li>We confirm your visit time</li><li>We measure and bring samples</li><li>You get a clear quote and schedule</li></ul></div></aside>
</div></section>'''
    return "/free-quote/", page("/free-quote/", "Free On-Site Quote | Pro Tile Solutions Haliburton",
        "Book a free on-site quote for your bathroom renovation, tile shower, backsplash or flooring project in Haliburton, Minden or the surrounding towns.", body, [crumbs_ld(bc)])

def privacy():
    body = f'''<section class="hero simple"><div class="wrap"><div>{crumbs([("Privacy Policy", None)])}<h1>Privacy Policy</h1></div></div></section>
<section class="section"><div class="wrap narrow content">
<p>Pro Tile Solutions collects the information you send us through our quote form, by phone, text or email, such as your name, phone number, email, town and project details. We use it only to respond to your request, prepare your quote and do the work you hire us for.</p>
<p>We do not sell your information. We may use service providers (for example, our website host, form and customer management software, and analytics tools) that process information on our behalf.</p>
<p>Our website may use cookies and analytics tools to understand how visitors use the site. You can control cookies in your browser settings.</p>
<p>To ask what information we hold about you, or to have it corrected or deleted, contact us at <a href="mailto:{EMAIL}">{EMAIL}</a> or <a href="{TEL}">{PHONE}</a>.</p>
<p>Last updated {TODAY}.</p></div></section>'''
    return "/privacy/", page("/privacy/", "Privacy Policy | Pro Tile Solutions", "How Pro Tile Solutions collects and uses the information you send through our website, phone, text or email.", body)

def not_found():
    body = f'''<section class="hero simple"><div class="wrap"><div><h1>Page Not Found</h1><p class="hero-sub">That page does not exist. Try one of these instead.</p>
<div class="btn-row"><a class="btn btn-light" href="/">Home</a><a class="btn btn-light" href="/services/">Services</a><a class="btn btn-primary" href="/free-quote/">Free Quote</a></div></div></div></section>'''
    return "/404.html", page("/404.html", "Page Not Found | Pro Tile Solutions", "The page you are looking for could not be found.", body, noindex=True)

# ---------------------------------------------------------------- write

# Preview build for a GitHub Pages project URL (e.g. PREVIEW_BASE=/protile-site):
# prefixes root-relative links, adds noindex, blocks robots and drops CNAME.
BASE = os.environ.get("PREVIEW_BASE", "").rstrip("/")

def preview(content):
    content = re.sub(r'(\s(?:href|src|action)=")/(?!/)', lambda m: m.group(1) + BASE + "/", content)
    content = re.sub(r'srcset="[^"]*"', lambda m: re.sub(r'(^|[",]\s*)/(?!/)', lambda n: n.group(1) + BASE + "/", m.group(0)), content)
    if 'name="robots"' not in content:
        content = content.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex, nofollow">', 1)
    return content

def write(path, content):
    if BASE: content = preview(content)
    out = ROOT / ("404.html" if path == "/404.html" else (path.strip("/") + "/index.html" if path != "/" else "index.html"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")
    return path

def main():
    paths = []
    for fn in (home, services_hub, areas_hub, about, our_work, faq_page, quote_page, privacy, not_found):
        paths.append(write(*fn()))
    for d in SERVICES.values():
        paths.append(write(*render_service(d)))
    for d in AREAS.values():
        paths.append(write(*render_area(d)))
    urls = [p for p in paths if p != "/404.html"]
    pri = lambda p: "1.0" if p == "/" else ("0.9" if p.strip("/") in SERVICES else ("0.5" if p == "/privacy/" else "0.8"))
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{DOMAIN}{p}</loc><lastmod>{TODAY}</lastmod><priority>{pri(p)}</priority></url>\n" for p in urls) + "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
    if BASE:
        (ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        (ROOT / "CNAME").unlink(missing_ok=True)
    else:
        (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
        (ROOT / "CNAME").write_text("protilesolutions.ca\n", encoding="utf-8")
    print(f"built {len(paths)} pages ({len(SERVICES)} services, {len(AREAS)} town pages)")

if __name__ == "__main__":
    main()
