"""Render the per-lesson teaching diagrams for one course and place each in its lesson (after the intro section).

    python tools/diagrams/lesson_figures.py <prefix>        e.g. python, nlp, excel, sql, fe, powerbi, tableau, ml, azure, aws

Specs live in tools/diagrams/figspecs/<prefix>.py as FIGS = [fig(key, name, svg, alt, caption), ...], where svg is built
with the layouts in figkit.py. Re-runnable: SVGs are rewritten, and a lesson that already shows the figure is left alone.
"""
from __future__ import annotations

import importlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "course_enhancements")]
from lessonkit import ROOT, LessonFile  # noqa: E402

FILES = {"python": "lesson-content.js"}


def main(prefix: str) -> None:
    specs = importlib.import_module(f"figspecs.{prefix}").FIGS
    out = ROOT / "assets" / "lessons" / prefix / "diagrams"
    out.mkdir(parents=True, exist_ok=True)
    lf = LessonFile(FILES.get(prefix, f"{prefix}-content.js"))
    added = 0
    for f in specs:
        (out / f"{f['name']}.svg").write_text(f["svg"], encoding="utf-8")
        src = f"assets/lessons/{prefix}/diagrams/{f['name']}.svg"
        if lf.has(f["key"], src):
            continue
        obj = {"type": "figure", "src": src, "alt": f["alt"], "caption": f["cap"]}
        if f.get("before") and lf.insert_before_heading(f["key"], f["before"], obj):
            pass
        else:
            lf.insert_after(f["key"], f.get("after", 0), obj)
        added += 1
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    txt = re.sub(r"\{ type:`figure`", "{ type:'figure'", txt)
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    print(f"{prefix}: {len(specs)} diagrams written, {added} inserted")


if __name__ == "__main__":
    main(sys.argv[1])
