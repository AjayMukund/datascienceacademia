"""
optimize_images.py — convert the site's source images (Website Images/, Intern Testimonials/,
roadmap PNG, logo) into responsive WebP variants under assets/img/ and write
assets/img/manifest.json (used by build.py for width/height/srcset attributes).

Run:  python tools/optimize_images.py            (skips up-to-date outputs)
      python tools/optimize_images.py --force    (regenerate everything)

Requires Pillow (pip install Pillow).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img"
SRC_IMG = ROOT / "source-images"          # originals; data files reference paths relative to this folder
ICONS = ROOT / "assets" / "icons"
FORCE = "--force" in sys.argv

# (source glob, output subdir, widths)
JOBS = [
    ("Website Images/Courses/*.jpeg", "courses", (480, 720, 960, 1600)),
    ("Website Images/Projects/*.jpeg", "projects", (480, 720, 960)),
    ("Website Images/Code Champs/*.jpeg", "codechamps", (480, 720, 960, 1600)),
    ("Website Images/*.jpeg", "", (480, 720, 960, 1600)),
    ("Intern Testimonials/*.png", "testimonials", (480, 960)),
    ("12 Month AI Mastery Programme Roadmap.png", "", (960, 1600, 2400)),
]

QUALITY = {480: 76, 720: 74, 960: 72, 1600: 70, 2400: 66}


def slugify(name: str) -> str:
    s = name.lower()
    s = s.replace("&", " and ")
    s = re.sub(r"\(.*?\)", " ", s)             # drop parenthetical descriptions
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    s = s.replace("intern-testominal-", "").replace("intern-testimonial-", "")
    return s


def convert(src: Path, subdir: str, widths: tuple[int, ...], manifest: dict) -> None:
    key = (subdir + "/" if subdir else "") + slugify(src.stem)
    im = Image.open(src)
    im = ImageOps.exif_transpose(im)
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    im = im.convert("RGBA" if has_alpha else "RGB")
    w0, h0 = im.size
    entry = {"src": str(src.relative_to(SRC_IMG)).replace("\\", "/"), "w": w0, "h": h0, "variants": {}}
    for width in widths:
        if width > w0:
            width = w0
        height = round(h0 * width / w0)
        out = OUT / subdir / f"{slugify(src.stem)}-{width}.webp"
        out.parent.mkdir(parents=True, exist_ok=True)
        entry["variants"][str(width)] = {"file": str(out.relative_to(ROOT)).replace("\\", "/"), "w": width, "h": height}
        if out.exists() and not FORCE and out.stat().st_mtime >= src.stat().st_mtime:
            continue
        resized = im if width == w0 else im.resize((width, height), Image.LANCZOS)
        resized.save(out, "WEBP", quality=QUALITY.get(width, 80), method=6)
        print(f"  {out.relative_to(ROOT)}  {out.stat().st_size // 1024} KB")
    manifest[key] = entry


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest: dict = {}
    for pattern, subdir, widths in JOBS:
        for src in sorted(SRC_IMG.glob(pattern)):
            print(src.name)
            convert(src, subdir, widths, manifest)
    # logo, favicons and app icons are made by tools/brand_assets.py (designer artwork) — not here
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    total = sum(f.stat().st_size for f in OUT.rglob("*.webp"))
    print(f"\n{len(manifest)} images -> {total / 1024 / 1024:.1f} MB of WebP variants in assets/img/")


if __name__ == "__main__":
    main()
