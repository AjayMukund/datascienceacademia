"""brand_assets.py — turn the designer's logo files into every logo/icon the site and profiles need.

    python tools/brand_assets.py

Source: "Logo Design/Final_PNG_Logo_RGB/DSA-Logo-<Layout>-<Version>-RGB.png" (huge transparent PNGs, git-ignored).
Each role below lists preferred files first; the first one that exists is used, so dropping in the designer's
tagline-free horizontal logo or square icon (named as in ROLES) upgrades everything on the next run.

Writes
  assets/brand/   web logos (header/footer, light + dark), emblem, icon mark, masters for make_og.py
  assets/icons/   favicon-32/192, apple-touch-icon, icon-192/512 (PWA, maskable)  +  favicon.ico in the root
  exports/brand-kit/   profile pictures, covers and banners for Google Business, LinkedIn, YouTube, WhatsApp,
                       AICTE portal, email signature (git-ignored; upload by hand)
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "Logo Design" / "Final_PNG_Logo_RGB"
BRAND = ROOT / "assets" / "brand"
ICONS = ROOT / "assets" / "icons"
KIT = ROOT / "exports" / "brand-kit"

NAVY = (16, 38, 61, 255)
IVORY = (246, 243, 236, 255)
GOLD = (201, 169, 112, 255)

ROLES = {   # role → candidate file names (without -RGB.png), best first
    "header-light": ["DSA-Logo-Horizontal-NoTagline-Colour-OnLight", "DSA-Logo-Horizontal-Colour-OnLight-GoldDivider",
                     "DSA-Logo-Horizontal-Colour-OnLight"],
    "header-dark": ["DSA-Logo-Horizontal-NoTagline-Colour-OnDark", "DSA-Logo-Horizontal-Colour-OnDark-GoldDivider",
                    "DSA-Logo-Horizontal-Colour-OnDark"],
    "full-light": ["DSA-Logo-Horizontal-Colour-OnLight-GoldDivider", "DSA-Logo-Horizontal-Colour-OnLight"],
    "full-dark": ["DSA-Logo-Horizontal-Colour-OnDark-GoldDivider", "DSA-Logo-Horizontal-Colour-OnDark"],
    "emblem-light": ["DSA-Logo-Emblem-Colour-OnLight"],
    "emblem-dark": ["DSA-Logo-Emblem-Colour-OnDark"],
    "vertical-light": ["DSA-Logo-Vertical-Colour-OnLight"],
    "vertical-dark": ["DSA-Logo-Vertical-Colour-OnDark"],
    "icon-light": ["DSA-Logo-Icon-Colour-OnLight"],
    "icon-dark": ["DSA-Logo-Icon-Colour-OnDark"],
}
_cache: dict[str, Image.Image] = {}
USED: dict[str, str] = {}


def load(role: str) -> Image.Image | None:
    if role not in _cache:
        for name in ROLES[role]:
            p = SRC / f"{name}-RGB.png"
            if p.exists():
                im = Image.open(p).convert("RGBA")
                im = im.crop(im.getbbox())
                if im.width > 6000:                                    # 20k-px artboards → workable master
                    im = im.resize((6000, round(im.height * 6000 / im.width)), Image.LANCZOS)
                _cache[role], USED[role] = im, p.name
                break
        else:
            _cache[role] = None
    return _cache[role]


def mark_from_emblem(em: Image.Image) -> Image.Image:
    """Stopgap icon: the DSA mark without the 'DATA SCIENCE ACADEMIA' line under it."""
    a = em.getchannel("A")
    rows = [max(a.crop((0, y, em.width, y + 1)).getdata()) > 40 for y in range(em.height)]
    y = em.height - 1
    while y > 0 and rows[y]:          # name line
        y -= 1
    while y > 0 and not rows[y]:      # gap above it
        y -= 1
    m = em.crop((0, 0, em.width, y + 1))
    return m.crop(m.getbbox())


def icon(role: str) -> Image.Image:
    im = load(role)
    return im if im is not None else mark_from_emblem(load(role.replace("icon", "emblem")))


def fit(im: Image.Image, box_w: int, box_h: int) -> Image.Image:
    s = min(box_w / im.width, box_h / im.height)
    return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)


def by_height(im: Image.Image, h: int) -> Image.Image:
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def canvas(w: int, h: int, bg=(0, 0, 0, 0), art: Image.Image | None = None, frac: float = .8,
           frac_h: float | None = None, radius: int = 0) -> Image.Image:
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if bg[3]:
        if radius:
            ImageDraw.Draw(c).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=bg)
        else:
            c.paste(Image.new("RGBA", (w, h), bg))
    if art is not None:
        a = fit(art, int(w * frac), int(h * (frac_h or frac)))
        c.alpha_composite(a, ((w - a.width) // 2, (h - a.height) // 2))
    return c


def save(im: Image.Image, path: Path, webp: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if webp:
        im.save(path, "WEBP", quality=80, alpha_quality=80, method=6)
    elif path.suffix == ".jpg":
        im.convert("RGB").save(path, "JPEG", quality=92, optimize=True)
    else:
        im.save(path, optimize=True)


def web_logos() -> dict:
    out = {}
    for theme in ("light", "dark"):
        hz = load(f"header-{theme}")
        for h in (48, 96, 144):                                       # header 48 px (1x/2x/3x)
            save(by_height(hz, h), BRAND / f"logo-h-{theme}-{h}.webp", webp=True)
        save(by_height(hz, 240), BRAND / f"logo-h-{theme}-master.png")  # make_og / brochure / certificates
        save(by_height(hz, 96), BRAND / f"logo-h-{theme}-96.png")        # emails (many clients can't show WebP)
        save(by_height(load(f"full-{theme}"), 240), BRAND / f"logo-full-{theme}-master.png")
        em = load(f"emblem-{theme}")
        save(fit(em, 600, 600), BRAND / f"emblem-{theme}-600.png")
        # wide DSA mark: certificate seal, OG fallback, brochures (kept as issued)
        save(fit(mark_from_emblem(em), 512, 512), BRAND / f"mark-{theme}-512.png")
        save(fit(icon(f"icon-{theme}"), 512, 512), BRAND / f"icon-a-{theme}-512.png")   # square "A" mark (Dec 2026 pack)
        out[theme] = hz.width / hz.height
    return out


def favicons() -> None:
    mk = icon("icon-dark")                                          # ivory/gold "A" mark on a navy tile
    # browser tabs: the designer's navy "A" on a white tile, filling it (owner's choice, Dec 2026; clearer at 16 px)
    navy_a = icon("icon-light")
    tab = lambda s: canvas(s * 8, s * 8, (255, 255, 255, 255), navy_a, .97, radius=int(s * 8 * .12)).resize((s, s), Image.LANCZOS)
    save(tab(32), ICONS / "favicon-32.png")
    save(tab(192), ICONS / "favicon-192.png")
    save(canvas(180, 180, NAVY, mk, .7), ICONS / "apple-touch-icon.png")         # iOS rounds the corners itself
    for s in (192, 512):                                            # maskable: keep art inside the 80 % safe circle
        save(canvas(s, s, NAVY, mk, .56), ICONS / f"icon-{s}.png")
    ico = [tab(s) for s in (48, 32, 16)]
    ico[0].save(ROOT / "favicon.ico", sizes=[i.size for i in ico], append_images=ico[1:])


APP = ROOT / "apps" / "dsa_app"
RES = APP / "android" / "app" / "src" / "main" / "res"
DENSITY = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def app_icons() -> None:
    """Student app: legacy + adaptive launcher icons, in-app logo, Play Store icon."""
    mk = icon("icon-dark")
    for d, k in DENSITY.items():
        save(canvas(round(48 * k), round(48 * k), NAVY, mk, .66), RES / f"mipmap-{d}" / "ic_launcher.png")
        # adaptive foreground: 108 dp canvas, launchers show the middle 72 dp and may cut to a 66 dp circle
        save(canvas(round(108 * k), round(108 * k), (0, 0, 0, 0), mk, .44), RES / f"mipmap-{d}" / "ic_launcher_foreground.png")
    save(canvas(512, 512, NAVY, mk, .66), APP / "assets" / "dsa_icon.png")              # splash + login (rounded in code)
    save(canvas(512, 512, NAVY, mk, .62), ROOT / "marketing" / "play-store" / "out" / "play-icon-512.png")


def brand_kit() -> None:
    mk_d, mk_l = icon("icon-dark"), icon("icon-light")
    full_d, full_l = load("full-dark"), load("full-light")
    vert_d = load("vertical-dark")
    # square profile pictures — art kept inside the circle crop most platforms apply
    save(canvas(1080, 1080, NAVY, mk_d, .6), KIT / "profile-navy-1080.png")             # the one to use everywhere
    save(canvas(800, 800, NAVY, mk_d, .6), KIT / "profile-navy-800.png")
    save(canvas(800, 800, IVORY, mk_l, .6), KIT / "profile-ivory-800.png")
    save(canvas(800, 800, NAVY, vert_d, .62), KIT / "profile-navy-vertical-800.png")
    save(canvas(720, 720, NAVY, mk_d, .6), KIT / "google-business-logo-720.png")
    save(canvas(640, 640, NAVY, mk_d, .6), KIT / "whatsapp-profile-640.png")
    save(canvas(400, 400, NAVY, mk_d, .62), KIT / "linkedin-logo-400.png")
    save(canvas(800, 800, NAVY, mk_d, .6), KIT / "youtube-avatar-800.png")
    save(canvas(800, 800, IVORY, load("vertical-light"), .8), KIT / "aicte-portal-logo-800.png")
    # covers / banners
    save(canvas(1080, 608, NAVY, full_d, .7, .4), KIT / "google-business-cover-1080x608.jpg")
    lb = canvas(1128, 191, NAVY)
    a = fit(full_d, 520, 120); lb.alpha_composite(a, (1128 - a.width - 70, (191 - a.height) // 2))   # logo avatar overlaps lower-left
    save(lb, KIT / "linkedin-banner-1128x191.png")
    yt = canvas(2560, 1440, NAVY)
    a = fit(full_d, 1300, 330); yt.alpha_composite(a, ((2560 - a.width) // 2, (1440 - a.height) // 2))   # inside 1546×423 safe area
    save(yt, KIT / "youtube-banner-2560x1440.jpg")
    # email signature (shown ~240 px wide; 2x for sharp screens)
    save(fit(full_l, 480, 140), KIT / "email-signature-logo-480.png")
    # full-resolution transparent logos for anyone who asks (press, partners, printers until vectors arrive)
    for role in ("full-light", "full-dark", "emblem-light", "emblem-dark", "vertical-light", "vertical-dark"):
        save(fit(load(role), 3000, 3000), KIT / "transparent" / f"DSA-{role}-3000.png")


def main() -> None:
    if not SRC.exists():
        raise SystemExit(f"Logo source folder not found: {SRC}")
    ratios = web_logos()
    favicons()
    app_icons()
    brand_kit()
    print("Used:")
    for role, f in sorted(USED.items()):
        print(f"  {role:15s} {f}")
    for role in ("icon-light", "icon-dark"):
        if role not in USED:
            print(f"  {role:15s} (derived from emblem — replace with the designer's square icon when it arrives)")
    print("Header logo aspect (w/h):", {k: round(v, 3) for k, v in ratios.items()})


if __name__ == "__main__":
    main()
