"""Fetch official doc pages and show the text around each claim's key phrase.

    python tools/curation/doccheck.py claims_file.py [label-filter ...]

claims_file.py defines CLAIMS = [(label, url, [regex, ...]), ...] — see claims_azure.py for an example."""
import concurrent.futures as cf
import html
import re
import sys
import urllib.request

import runpy
CLAIMS = runpy.run_path(sys.argv[1])['CLAIMS']
sys.argv = sys.argv[1:]




def text(u):
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120', 'Accept-Language': 'en-US'})
    r = urllib.request.urlopen(req, timeout=40)
    b = r.read().decode('utf-8', 'replace')
    b = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', b, flags=re.S)
    return r.geturl(), re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', b)))


def check(c):
    label, u, pats = c
    try:
        final, t = text(u)
    except Exception as e:
        return f"### {label}\n   FETCH FAILED {u}: {e}"
    out = [f"### {label}" + (f"  (redirect → {final})" if final.rstrip('/') != u.rstrip('/') else "")]
    for p in pats:
        m = re.search(p, t)
        out.append(f"   [{p}] " + (t[max(0, m.start() - 160):m.end() + 160] if m else "NOT FOUND"))
    return "\n".join(out)


sel = [c for c in CLAIMS if len(sys.argv) < 2 or any(k.lower() in c[0].lower() for k in sys.argv[1:])]
with cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(check, sel):
        print(r)
