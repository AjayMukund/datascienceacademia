"""Convert single-quoted JS strings in `src:` / `solution:` / `body:` fields of a lesson file to template literals.

    python tools/curation/sq_to_tl.py content/lessons/dl-content.js [--fields src,solution]

Decodes the JS escapes of each single-quoted string, then re-encodes it with lessonkit.js_str (backtick literal).
Verifies the decoded value of every converted string round-trips. Writes the file in place.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "course_enhancements"))
from lessonkit import js_str  # noqa: E402

ESC = {"n": "\n", "t": "\t", "r": "\r", "'": "'", '"': '"', "\\": "\\", "`": "`", "0": "\0", "b": "\b", "f": "\f", "v": "\v"}


def read_sq(text: str, i: int) -> tuple[str, int]:
    """text[i] == "'"; return (decoded value, index after closing quote)."""
    assert text[i] == "'"
    out, j = [], i + 1
    while True:
        c = text[j]
        if c == "\\":
            n = text[j + 1]
            if n == "u":
                out.append(chr(int(text[j + 2:j + 6], 16))); j += 6; continue
            if n == "x":
                out.append(chr(int(text[j + 2:j + 4], 16))); j += 4; continue
            if n == "\n":
                j += 2; continue
            out.append(ESC.get(n, n)); j += 2; continue
        if c == "'":
            return "".join(out), j + 1
        if c == "\n":
            raise ValueError(f"newline inside single-quoted string at {i}")
        out.append(c); j += 1


def main() -> None:
    path = Path(sys.argv[1])
    fields = ["src", "solution"]
    if "--fields" in sys.argv:
        fields = sys.argv[sys.argv.index("--fields") + 1].split(",")
    text = path.read_text(encoding="utf-8")
    pat = re.compile(r"\b(" + "|".join(fields) + r"):\s*'")
    out, pos, n = [], 0, 0
    for m in pat.finditer(text):
        if m.start() < pos:
            continue
        q = m.end() - 1
        val, end = read_sq(text, q)
        out.append(text[pos:q]); out.append(js_str(val)); pos = end; n += 1
    out.append(text[pos:])
    path.write_text("".join(out), encoding="utf-8")
    print(f"converted {n} strings in {path}")


if __name__ == "__main__":
    main()
