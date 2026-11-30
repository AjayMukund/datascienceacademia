import glob, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
S = Path(sys.argv[1]); R = Path(r'e:/Projects/Data_Science_Academia')
fs = sorted((R / f'assets/lessons/{sys.argv[2]}/diagrams').glob('*.svg'))   # usage: diag_sheet.py <out_dir> <course>
html = '<html><body style="margin:0;background:#bbb;display:grid;grid-template-columns:760px 760px;gap:8px;padding:8px;width:1540px">' + ''.join(f'<img src="{f.as_uri()}" style="width:760px;background:#fff">' for f in fs) + '</body></html>'
(S / 'diag.html').write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1556, 'height': 800})
    pg.goto((S / 'diag.html').as_uri()); pg.wait_for_timeout(800)
    pg.screenshot(path=str(S / 'diag1.png'), full_page=True); b.close()
im = Image.open(S / 'diag1.png'); h = im.height // 2
im.crop((0, 0, im.width, h + 20)).save(S / 'diagA.png'); im.crop((0, h - 20, im.width, im.height)).save(S / 'diagB.png')
print(im.size)
