import sys
from playwright.sync_api import sync_playwright
out = sys.argv[1]; keys = sys.argv[2:]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1100, 'height': 900})
    for k in keys:
        pg.goto('file:///E:/Projects/Data_Science_Academia/student/_preview-lesson.html?k='+k+'&m=Preview'); pg.wait_for_timeout(800)
        pg.add_style_tag(content='html,body,#player-embed,.tl-wrap,.text-mode{height:auto!important;max-height:none!important;overflow:visible!important}')
        h = pg.evaluate("Math.max(document.querySelector('.tl-wrap').scrollHeight, document.body.scrollHeight)")
        pg.set_viewport_size({'width': 1100, 'height': int(h) + 40}); pg.wait_for_timeout(400)
        pg.screenshot(path=f'{out}/{k}.png'); print(k, h)
    b.close()
