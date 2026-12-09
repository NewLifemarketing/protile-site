"""Clean up Jason's photos and write web-ready versions.

python _src/process_photos.py <folder with original photos>

Writes assets/img/<seo-name>-<width>.webp (1600/960/480, capped at the source width),
assets/img/og/<seo-name>.jpg (1200x630 social share image) and the logo mark PNGs.
"""
import sys, pathlib
from PIL import Image, ImageOps, ImageEnhance, ImageFilter, ImageStat

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img"

# original filename -> SEO filename (must match PHOTOS in build.py)
MAP = {
    "Custom_Bathroom_Shower.png": "custom-tile-shower-freestanding-tub-bathroom-renovation",
    "Custom_FirePlace_Tile.png": "large-format-tile-fireplace-feature-wall",
    "Custom_Glass_Shower.jpg": "neo-angle-glass-shower-mosaic-tile",
    "Glazed_Porcelain_Tiles.png": "glazed-porcelain-floor-tile-ensuite",
    "High_End_Custom_Shower.jpg": "custom-tile-shower-niches-bench",
    "Kitchen_Backsplash_Custom_Kitchen.png": "kitchen-backsplash-tile-island",
    "TIle_Accent_Wall.png": "stone-mosaic-tile-fireplace-wall",
    "TIle_Shower_Custom_Bathroom_Tile.png": "tile-shower-glass-door-niche",
    "Tile_Tub_Enclosure.png": "marble-look-tile-tub-surround",
}

def white_balance(im, strength=0.6):
    r, g, b = ImageStat.Stat(im).mean
    avg = (r + g + b) / 3
    gains = [1 + strength * (avg / c - 1) for c in (r, g, b)]
    bands = [ch.point(lambda v, k=k: min(255, int(v * k))) for ch, k in zip(im.split(), gains)]
    return Image.merge("RGB", bands)

# How hard to pull each photo toward neutral. White/grey tile shot under warm light gets more;
# naturally warm stone and wood gets almost none, or it turns grey.
WB = {"Custom_Bathroom_Shower.png": 0.5, "Custom_Glass_Shower.jpg": 0.35, "Glazed_Porcelain_Tiles.png": 0.35,
      "High_End_Custom_Shower.jpg": 0.08, "TIle_Accent_Wall.png": 0.08}

def enhance(im, wb=0.15):
    im = ImageOps.exif_transpose(im).convert("RGB")
    im = white_balance(im, wb)
    im = ImageOps.autocontrast(im, cutoff=0.6)
    im = ImageEnhance.Color(im).enhance(1.06)
    im = ImageEnhance.Brightness(im).enhance(1.03)
    return im

def save_sizes(im, name):
    widths = sorted({min(w, im.width) for w in (1600, 960, 480)}, reverse=True)
    for w in widths:
        h = round(im.height * w / im.width)
        r = im.resize((w, h), Image.LANCZOS) if w != im.width else im
        r = r.filter(ImageFilter.UnsharpMask(radius=1.0, percent=55, threshold=3))
        r.save(OUT / f"{name}-{w}.webp", "WEBP", quality=80, method=6)
    print(name, im.size, widths)

def og(im, name):
    tw, th = 1200, 630
    s = max(tw / im.width, th / im.height)
    r = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (r.width - tw) // 2, (r.height - th) // 2
    r.crop((x, y, x + tw, y + th)).save(OUT / "og" / f"{name}.jpg", "JPEG", quality=82, optimize=True, progressive=True)

def logo_mark(src):
    im = Image.open(src).convert("L")
    mask = im.point(lambda v: 255 if v > 140 else 0)
    # the square mark sits in the upper part of the 1080px logo; take its bounding box above the text
    # the square mark is the first solid block of white rows; stop at the first empty row after it
    rows = [mask.crop((0, y, im.width, y + 1)).getbbox() is not None for y in range(im.height)]
    y0 = rows.index(True)
    y1 = y0 + rows[y0:].index(False)
    m = mask.crop((0, y0, im.width, y1))
    m = m.crop(m.getbbox())
    for colour, fn in (((26, 40, 59), "mark-navy.png"), ((255, 255, 255), "mark-white.png")):
        out = Image.new("RGBA", m.size, colour + (0,))
        out.putalpha(m)
        out = out.resize((160, round(160 * m.height / m.width)), Image.LANCZOS)
        out.save(ROOT / "assets" / "logo" / fn, optimize=True)
    print("logo mark", m.size)

def main(src):
    src = pathlib.Path(src)
    (OUT / "og").mkdir(parents=True, exist_ok=True)
    for orig, name in MAP.items():
        im = enhance(Image.open(src / orig), WB.get(orig, 0.15))
        save_sizes(im, name)
        og(im, name)
    logo_mark(src / "Studio-Project_PSTLOGO.png")

if __name__ == "__main__":
    main(sys.argv[1])
