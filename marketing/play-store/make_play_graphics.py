"""Google Play graphics: 512x512 app icon + 1024x500 feature graphic -> marketing/play-store/out/."""
import io, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
NAVY, GOLD, IVORY, TEAL = (16, 38, 61), (201, 169, 112), (248, 245, 237), (61, 156, 145)

def font(size, weight):
    f = TTFont(ROOT / "assets/fonts/outfit-var.woff2"); f.flavor = None
    buf = io.BytesIO(); f.save(buf); buf.seek(0)
    ft = ImageFont.truetype(buf, size)
    try: ft.set_variation_by_axes([weight])
    except Exception: pass
    return ft

# 1) icon: the app's own launcher art, flattened onto navy (Play wants 512x512 PNG)
ic = Image.open(ROOT / "apps/dsa_app/assets/dsa_icon.png").convert("RGBA").resize((512, 512), Image.LANCZOS)
bg = Image.new("RGB", (512, 512), NAVY); bg.paste(ic, (0, 0), ic); bg.save(OUT / "play-icon-512.png")

# 2) feature graphic 1024x500
W, H = 1024, 500
fg = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(fg)
d.rectangle([0, H - 10, W, H], fill=GOLD)
logo = Image.open(ROOT / "assets/brand/logo-h-dark-master.png").convert("RGBA")
lw = 560; logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
fg.paste(logo, ((W - lw) // 2, 122), logo)
y = 122 + logo.height + 46
t1 = "Your classes, lessons and attendance in one app"
f1 = font(36, 500); w1 = d.textlength(t1, font=f1); d.text(((W - w1) / 2, y), t1, font=f1, fill=IVORY)
t2 = "LESSONS  ·  QUIZZES  ·  ATTENDANCE  ·  CERTIFICATES"
f2 = font(21, 600); w2 = d.textlength(t2, font=f2); d.text(((W - w2) / 2, y + 62), t2, font=f2, fill=GOLD)
fg.save(OUT / "play-feature-graphic-1024x500.png")
print("saved", *sorted(p.name for p in OUT.iterdir()))
