"""Find a JS syntax error: parse the file in Chromium and bisect by lesson blocks."""
import json
import re
import sys
from playwright.sync_api import sync_playwright

src = open(sys.argv[1], encoding='utf-8').read()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()

    def ok(code):
        return pg.evaluate("c => { try { new Function(c); return null } catch (e) { return String(e) } }", code)
    err = ok(src)
    print('whole file:', err)
    if err:
        parts = re.split(r"(?=\nL\[')", src)
        head = parts[0]
        for part in parts[1:]:
            e = ok("const L={};" + part.replace("\n})();", ""))
            if e:
                key = re.search(r"L\['([^']+)'\]", part).group(1)
                print('BAD', key, e)
                lines = part.split('\n')
                # bisect sections by trying to cut at each section start
                for i in range(len(lines)):
                    pass
    b.close()
