"""Serve a Dash app made of lesson code blocks and screenshot it in Chromium.

    python dash_shot.py OUT.webp WIDTH HEIGHT key#n [key#n ...]
"""
import io
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(r'e:/Projects/Data_Science_Academia')
sys.path.insert(0, str(ROOT / 'tools'))
from lesson_runner import blocks  # noqa: E402
from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

out, W, H, keys = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
text = (ROOT / 'content/lessons/dataviz-content.js').read_text(encoding='utf-8')
srcs = {f'{k}#{n}': s for k, n, s, *_ in blocks(text)}
code = '\n\n'.join(srcs[k] for k in keys)
code = re.sub(r"app\.run\([^)]*\)", "app.run(debug=False, port=8071)", code)
d = Path(tempfile.mkdtemp(prefix='dashshot_'))
shutil.copy(r'E:\dsa-scratch\superstore_dl\superstore.csv', d / 'superstore.csv')
(d / 'app.py').write_text(code, encoding='utf-8')
p = subprocess.Popen([r'E:\dsa-scratch\dvvenv\Scripts\python.exe', 'app.py'], cwd=d,
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
try:
    for _ in range(60):
        try:
            urllib.request.urlopen('http://127.0.0.1:8071/', timeout=2)
            break
        except Exception:
            if p.poll() is not None:
                sys.exit(p.stdout.read().decode(errors='replace')[-3000:])
            time.sleep(1)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1.5)
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.goto('http://127.0.0.1:8071/', wait_until='networkidle')
        pg.wait_for_selector('.js-plotly-plot .main-svg, .dash-spreadsheet, .dash-table-container', timeout=30000)
        time.sleep(3)
        png = pg.screenshot(full_page=True)
        n_graphs = pg.locator('.js-plotly-plot').count()
        b.close()
    Image.open(io.BytesIO(png)).convert('RGB').save(out, 'WEBP', quality=86, method=6)
    print('saved', out, 'graphs', n_graphs, 'console errors', errs[:3])
finally:
    p.kill()
