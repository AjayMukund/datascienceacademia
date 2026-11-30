"""pycheck_pre.py <content.js> — ast-parse every Python-looking <pre><code> block and exercise solution; report failures."""
import ast
import html
import re
import sys
from pathlib import Path

t = Path(r'e:/Projects/Data_Science_Academia/content/lessons') .joinpath(sys.argv[1]).read_text(encoding='utf-8')
keys = [(m.group(1), m.start()) for m in re.finditer(r"\nL\['([^']+)'\]", t)]


def key_at(pos):
    k = None
    for kk, s in keys:
        if s <= pos:
            k = kk
    return k


def unjs(s):
    return re.sub(r"\\(.)", r"\1", s)


blocks = [(m.start(), html.unescape(unjs(m.group(1)))) for m in re.finditer(r"<pre><code>(.*?)</code></pre>", t, re.S)]
blocks += [(m.start(), unjs(m.group(1))) for m in re.finditer(r"solution:\s*`((?:[^`\\]|\\.)*)`", t, re.S)]
bad = 0
for pos, code in blocks:
    if not re.search(r"^\s*(import |from \w+ import|def |\w+ = \w+\.client|\w+\s*=\s*boto3|\w+\s*=\s*\w+Client\()", code, re.M):
        continue
    try:
        ast.parse(code)
    except SyntaxError as e:
        bad += 1
        line = code.splitlines()[e.lineno - 1] if e.lineno and e.lineno <= len(code.splitlines()) else ''
        print(f"{key_at(pos)}: line {e.lineno}: {e.msg} | {line.strip()[:90]}")
print(len(blocks), "blocks;", bad, "not plain Python")
