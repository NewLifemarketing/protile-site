"""Resize free-licence stock photos (Unsplash licence) into the site's WebP sizes + og image.
Usage: python _src/process_stock.py <folder with <key>.jpg files>
Stock photos are used for banners and cards only, never presented as Pro Tile's own work.
"""
import sys
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"
OG = IMG / "og"

# key -> (seo file stem, unsplash photo id for the credit list)
STOCK = {
    "home": ("modern-bathroom-walk-in-shower-freestanding-tub", "photo-1771372012124-f7696f374a5a"),
    "home-subway": ("white-subway-tile-wall-wood-shelf", "photo-1524577292111-146a2d0e85a6"),
    "bathroom-renovations": ("bathroom-renovation-marble-tile-walls", "photo-1564540579594-0930edb6de43"),
    "custom-tile-showers": ("marble-tile-shower-glass-niche", "photo-1771929662486-f793e08f0f16"),
    "walk-in-showers": ("walk-in-glass-shower-bench", "photo-1760546120487-ccb54df9838c"),
    "tub-to-shower-conversion": ("walk-in-tile-shower-niche", "photo-1611066415956-91ab6f1f57cc"),
    "bathtub-shower-replacement": ("freestanding-bathtub-bathroom", "photo-1770941450515-50f2b8ca380b"),
    "glass-shower-doors": ("frameless-glass-shower-enclosure", "photo-1744869524920-f0efc925b82f"),
    "kitchen-backsplash-installation": ("white-subway-tile-kitchen-backsplash", "photo-1582667407868-07060cb5e61f"),
    "kitchen-renovations": ("renovated-kitchen-mosaic-backsplash", "photo-1613545564248-3dee90e4d4b6"),
    "tile-installation": ("large-format-porcelain-floor-wall-tile", "photo-1656646523907-97b094c7e63a"),
    "flooring-installation": ("hardwood-flooring-living-room", "photo-1560184897-1ee3713708ee"),
    "heated-floors": ("large-format-bathroom-floor-tile", "photo-1631889993959-41b4e9c6e3c5"),
    "fireplace-tile": ("tiled-fireplace-surround-living-room", "photo-1768488674723-2bf98b0a0515"),
    "outdoor-tile": ("porcelain-patio-tile-outdoor", "photo-1711098256574-7b497260cdc9"),
    "tile-grout-repair": ("hexagon-tile-grout-lines", "photo-1708919268852-7e55fa1a6f42"),
    "mold-moisture-assessments": ("mold-moisture-damage-wall", "photo-1627718564762-f11a2cbd300d"),
    "commercial-tile": ("hotel-bathroom-tile", "photo-1776525433347-13ffc965601a"),
    "floor-store-at-your-door": ("flooring-sample-swatches", "photo-1655457397686-4dd23e78a918"),
    "bathroom-products": ("bathroom-freestanding-tub-glass-shower-vanity", "photo-1723258339959-61093d7d86d3"),
}

def main(src):
    src = Path(src)
    OG.mkdir(parents=True, exist_ok=True)
    for key, (stem, _) in STOCK.items():
        f = src / f"{key}.jpg"
        if not f.exists():
            print("missing", f); continue
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        for w in (1600, 960, 480):
            if im.width < w and w != 480:
                continue
            r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            r.save(IMG / f"{stem}-{w}.webp", "WEBP", quality=80, method=6)
        og = ImageOps.fit(im, (1200, 630), Image.LANCZOS)
        og.save(OG / f"{stem}.jpg", "JPEG", quality=82, optimize=True)
        print("ok", stem)

if __name__ == "__main__":
    main(sys.argv[1])
