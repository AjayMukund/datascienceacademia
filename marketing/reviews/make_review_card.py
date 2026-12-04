"""Google review request card — QR straight to the DSA "write a review" page.

    python marketing/reviews/make_review_card.py

Writes to exports/review-card/ (git-ignored):
  review-card-square.png   1080×1080, for WhatsApp chats, Status and Instagram
  review-card-a6.pdf       A6 (105×148 mm) print card for the classroom desk / reception
Wording follows Google's review policy: ask everyone for an honest review, no incentives, no "only if you're happy".
"""
from __future__ import annotations

import base64
import io
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "exports/review-card"
LOGO = ROOT / "Logo Design/Final_PNG_Logo_RGB/DSA-Logo-Horizontal-Colour-OnLight-GoldDivider-RGB.png"
FONTS = ROOT / "tools/.fonts-ttf"
REVIEW_URL = "https://g.page/r/CZYQoW1hzglDEBM/review"   # same link as the site's "Write a review" buttons
NAVY, TEAL, TEAL_TXT, GOLD, GOLD_TXT, IVORY, INK, MUTED = "#10263D", "#499A91", "#2E7A72", "#C9A970", "#6E5420", "#F6F3EC", "#282D30", "#5B6670"


def uri(data: bytes, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(data).decode()


def logo_uri() -> str:
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(LOGO)
    im.thumbnail((1400, 1400))
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return uri(b.getvalue(), "image/png")


def qr_uri() -> str:
    import segno
    b = io.BytesIO()
    segno.make(REVIEW_URL, error="q").save(b, kind="svg", scale=10, border=0, dark=NAVY, xmldecl=False, svgns=True)
    return uri(b.getvalue(), "image/svg+xml")


STAR = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l2.75 5.57 6.15.9-4.45 4.33 1.05 6.12L12 16.83'
        'l-5.5 2.89 1.05-6.12L3.1 9.27l6.15-.9z" fill="' + GOLD + '"/></svg>')


def card_html(fmt: str, logo: str, qr: str) -> str:
    fonts = "".join(
        f"@font-face{{font-family:'Outfit';font-weight:{w};src:url({uri((FONTS / f).read_bytes(), 'font/ttf')}) format('truetype');}}"
        for w, f in [(400, "outfit-400.ttf"), (600, "outfit-600.ttf"), (700, "outfit-700.ttf")])
    square = fmt == "square"
    # sizes: the square card is 1080 px; the A6 card is laid out in mm
    u = (lambda px, mm: f"{px}px") if square else (lambda px, mm: f"{mm}mm")
    page = "@page{size:1080px 1080px;margin:0}" if square else "@page{size:105mm 148mm;margin:0}"
    w, h = ("1080px", "1080px") if square else ("105mm", "148mm")
    tips = ("Which course or programme you took", "What you built or learned", "How the classes and support felt")
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{fonts}{page}
*{{box-sizing:border-box}} body{{margin:0;font-family:Outfit,Arial,sans-serif;color:{INK}}}
.card{{width:{w};height:{h};background:{IVORY};position:relative;overflow:hidden;display:flex;flex-direction:column;align-items:center;
  padding:{u(70, 9)} {u(80, 8)} {u(60, 7)};text-align:center}}
.card::before{{content:"";position:absolute;inset:0 0 auto;height:{u(16, 2.2)};background:{NAVY};border-bottom:{u(6, .8)} solid {GOLD}}}
.logo{{height:{u(92, 12)};margin-top:{u(10, 1.5)}}}
.stars{{display:flex;gap:{u(8, 1)};margin:{u(42, 5)} 0 {u(14, 2)}}} .stars svg{{width:{u(44, 5.5)};height:{u(44, 5.5)}}}
h1{{margin:0;font-size:{u(62, 7.6)};line-height:1.08;font-weight:700;color:{NAVY};letter-spacing:-.01em}}
.sub{{margin:{u(16, 2.2)} 0 0;font-size:{u(27, 3.6)};line-height:1.4;color:{MUTED};max-width:{u(760, 85)}}}
.mid{{display:flex;align-items:center;gap:{u(54, 0)};margin-top:{u(46, 5)};{'' if square else 'flex-direction:column;'}}}
.qr{{background:#fff;padding:{u(26, 3)};border-radius:{u(26, 3)};border:{u(3, .4)} solid {GOLD};box-shadow:0 {u(10, 1)} {u(30, 3)} rgba(16,38,61,.10)}}
.qr img{{display:block;width:{u(300, 40)};height:{u(300, 40)}}}
.scan{{margin-top:{u(14, 2)};font-size:{u(21, 3)};font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:{TEAL_TXT}}}
.tips{{text-align:left;{'' if square else 'display:none;'}}}
.tips .t{{font-size:{u(22, 3)};font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:{GOLD_TXT};margin-bottom:{u(14, 2)}}}
.tips ul{{margin:0;padding:0;list-style:none}} .tips li{{font-size:{u(27, 3.4)};line-height:1.35;margin:0 0 {u(14, 2)};padding-left:{u(34, 4)};position:relative;color:{INK}}}
.tips li::before{{content:"";position:absolute;left:0;top:{u(10, 1.3)};width:{u(14, 1.8)};height:{u(14, 1.8)};border-radius:50%;background:{TEAL}}}
.foot{{margin-top:auto;font-size:{u(23, 3)};color:{MUTED}}} .foot b{{color:{NAVY};font-weight:600}}
</style></head><body><div class="card">
<img class="logo" src="{logo}" alt="Data Science Academia">
<div class="stars">{STAR * 5}</div>
<h1>How was your time<br>at DSA?</h1>
<p class="sub">Your honest Google review helps other students in Chennai find the right place to learn.</p>
<div class="mid">
  <div><div class="qr"><img src="{qr}" alt="QR code to write a Google review"></div><div class="scan">Scan to review</div></div>
  <div class="tips"><div class="t">You could mention</div><ul>{''.join(f'<li>{t}</li>' for t in tips)}</ul></div>
</div>
<div class="foot">Takes a minute &nbsp;·&nbsp; <b>Thank you!</b> &nbsp;– Team DSA</div>
</div></body></html>"""


def main() -> None:
    from playwright.sync_api import sync_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    logo, qr = logo_uri(), qr_uri()
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": 1080, "height": 1080})
        pg.set_content(card_html("square", logo, qr)); pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / "review-card-square.png"), clip={"x": 0, "y": 0, "width": 1080, "height": 1080})
        pg.set_content(card_html("a6", logo, qr)); pg.wait_for_timeout(300)
        pg.pdf(path=str(OUT / "review-card-a6.pdf"), width="105mm", height="148mm", print_background=True)
        pg.set_viewport_size({"width": 397, "height": 560})
        pg.screenshot(path=str(OUT / "review-card-a6-preview.png"), full_page=True)
        br.close()
    for f in sorted(OUT.iterdir()):
        print(f.relative_to(ROOT))


if __name__ == "__main__":
    main()
