import importlib.util
import sys
from concurrent.futures import ThreadPoolExecutor

import requests

spec = importlib.util.spec_from_file_location("m", sys.argv[1])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
urls = sorted({r["url"] for items in m.RESOURCES.values() for r in items})
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}


def get(u):
    try:
        r = requests.get(u, headers=H, timeout=25, allow_redirects=True)
        frag = u.split("#")[1] if "#" in u else None
        miss = frag and f'id="{frag}"' not in r.text
        return u, r.status_code, r.url if r.url.rstrip("/") != u.split("#")[0].rstrip("/") else "", "ANCHOR MISSING" if miss else ""
    except Exception as e:  # noqa
        return u, "ERR", str(e)[:80], ""


with ThreadPoolExecutor(8) as ex:
    for u, s, final, note in ex.map(get, urls):
        flag = "" if s == 200 and not note else "  <<<"
        print(s, u, ("→ " + final) if final else "", note, flag)
print(len(urls), "urls")
