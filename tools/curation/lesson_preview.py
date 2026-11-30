"""Build a local-only preview page that renders portal lessons with the real renderer, then screenshot lessons.

usage: python lesson_preview.py <content-file.js> <out_dir> key1 key2 ...
Writes student/_preview-lesson.html (delete after), validates the JS file loads, screenshots each lesson full-page.
"""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

R = Path(r'e:/Projects/Data_Science_Academia')
content, out = sys.argv[1], Path(sys.argv[2]); keys = sys.argv[3:]
src = (R / 'student/lesson.html').read_text(encoding='utf-8')
start = src.index('/* ── Text lesson renderer')
end = src.index('/* ── ', src.index('function highlight', start))
funcs = src[start:end]
style = src[src.index('<style>')+7:src.index('</style>')]
html = f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="../assets/css/portal.css">
<style>{style}</style><style>body{{background:var(--ink,#F6F3EC);margin:0}} #player-embed{{max-width:920px;margin:0 auto;padding:1rem 1.5rem;height:auto!important;max-height:none!important;overflow:visible!important;position:static!important;aspect-ratio:auto!important}} .tl-wrap{{height:auto!important;overflow:visible!important;max-height:none!important}}</style></head>
<body><div id="player-embed" class="text-mode"></div>
{"".join(f'<script src="../content/lessons/{c}"></script>' for c in content.split(","))}
<script>
{funcs}
function copyCode(){{}}
const k=new URLSearchParams(location.search).get('k');
window.__keys=Object.keys(window.DSA_LESSON_CONTENT||{{}}).length;
document.getElementById('player-embed').innerHTML=buildTextLesson(k,{{_module:new URLSearchParams(location.search).get('m')||''}});
</script></body></html>'''
(R / 'student/_preview-lesson.html').write_text(html, encoding='utf-8')
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    for vw, tag in ((1100, 'd'), (390, 'm')):
        pg = b.new_page(viewport={'width': vw, 'height': 900}, device_scale_factor=1)
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        for k in keys:
            pg.goto(f'http://localhost:8765/student/_preview-lesson.html?k={k}&m=Preview'); pg.wait_for_timeout(700)
            n = pg.evaluate('window.__keys')
            pg.screenshot(path=str(out / f'{k}-{tag}.png'), full_page=True)
            print(tag, k, 'lessons loaded:', n, 'errors:', errs[:2])
        pg.close()
        if tag == 'd' and '--desktop-only' in sys.argv: break
    b.close()
