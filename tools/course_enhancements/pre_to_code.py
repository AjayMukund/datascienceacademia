"""Move Python examples out of <pre><code> HTML inside text sections into real `code` sections.

    python tools/course_enhancements/pre_to_code.py <content-file.js> [--dry]

Why: code inside a text section is never run by tools/lesson_runner.py, gets no output or chart, and HTML in it
(for example Plotly's '<extra></extra>') is swallowed by the browser. A block becomes a code section when it parses as
Python (after HTML entities are decoded); shell commands, folder trees and ASCII wireframes stay as text.
"""
from __future__ import annotations

import ast
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEC = re.compile(r"\{ type: 'text', body: `")
PRE = re.compile(r"<pre><code>(.*?)</code></pre>", re.S)


def unjs(s: str) -> str:
    return re.sub(r"\\(.)", r"\1", s)


def is_python(js_code: str) -> bool:
    code = html.unescape(unjs(js_code))
    if not re.search(r"^\s*(import |from \w[\w.]* import |\w+\s*=|fig|plt\.|mpl\.|sns\.|px\.|app\.|@callback|def )", code, re.M):
        return False
    try:
        ast.parse(code)
        return True
    except SyntaxError:
        return False


def convert(text: str) -> tuple[str, int]:
    out, pos, n = [], 0, 0
    for m in SEC.finditer(text):
        start = m.end()
        i = start
        while True:                                   # find the closing back-tick of the template literal
            j = text.index("`", i)
            if text[j - 1] != "\\":
                break
            i = j + 1
        body = text[start:j]
        tail = text[j:j + 3]
        if not tail.startswith("` }"):
            continue
        pieces, last = [], 0
        for pm in PRE.finditer(body):
            if is_python(pm.group(1)):
                pieces.append(("text", body[last:pm.start()]))
                pieces.append(("code", html.unescape(pm.group(1)).strip("\n")))
                last = pm.end()
        if not pieces:
            continue
        pieces.append(("text", body[last:]))
        secs = []
        for kind, content in pieces:
            if kind == "text":
                if re.sub(r"<[^>]+>|\s", "", content):
                    secs.append("{ type: 'text', body: `" + content.strip("\n") + "` }")
            else:
                secs.append("{ type: 'code', lang: 'python', src: `" + content + "` }")
                n += 1
        out.append(text[pos:m.start()])
        out.append(",\n    ".join(secs))
        pos = j + 3
    out.append(text[pos:])
    return "".join(out), n


if __name__ == "__main__":
    p = ROOT / "content" / "lessons" / sys.argv[1]
    new, n = convert(p.read_text(encoding="utf-8"))
    assert new.count("`") % 2 == 0
    print(n, "code blocks moved into code sections")
    if "--dry" not in sys.argv:
        p.write_text(new, encoding="utf-8", newline="\n")
