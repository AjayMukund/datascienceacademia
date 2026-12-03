"""r_run_solutions.py <content.js> [key …] — run each R exercise solution after its lesson's code, in one R session per lesson.

Prints each solution's output (or error). Solutions that only contain a file (Shiny app.R, an .Rmd template written as
comments) are skipped when their first line names a file. Uses tools/r_lesson_runner.py's driver, R library and pandoc.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from lesson_runner import KEY, unjs  # noqa: E402
from r_lesson_runner import DRIVER, FILE_BLOCK, PANDOC, RSCRIPT, blocks  # noqa: E402

SOL = re.compile(r"solution:\s*`((?:[^`\\]|\\.)*)`", re.S)


def main() -> None:
    text = (ROOT / "content/lessons" / sys.argv[1]).read_text(encoding="utf-8")
    want = set(sys.argv[2:])
    keys = [(m.group(1), m.end()) for m in KEY.finditer(text)]
    code = {}
    for k, n, src, *_ in blocks(text):
        code.setdefault(k, []).append(src)
    work = Path(tempfile.mkdtemp(prefix="rsol_"))
    (work / "driver.R").write_text(DRIVER, encoding="utf-8")
    env = dict(os.environ, R_LIBS=r"E:/dsa-scratch/rlib", RSTUDIO_PANDOC=PANDOC, LANG="en_US.UTF-8")
    failed = []
    for i, (k, s) in enumerate(keys):
        if want and k not in want:
            continue
        e = keys[i + 1][1] if i + 1 < len(keys) else len(text)
        sols = [unjs(m.group(1)) for m in SOL.finditer(text, s, e)]
        if not sols:
            continue
        lw = work / k
        lw.mkdir()
        rows = []
        for j, src in enumerate(code.get(k, [])):
            if not FILE_BLOCK.match(src):
                (lw / f"b{j}.R").write_text(src + "\n", encoding="utf-8")
                rows.append(f"b{j}\t{(lw / f'b{j}.R').as_posix()}\t{lw.as_posix()}")
        sol = sols[0]
        if FILE_BLOCK.match(sol) or "shinyApp(" in sol:
            print(f"\n===== {k} SKIPPED (file / Shiny app)")
            continue
        (lw / "sol.R").write_text(sol + "\n", encoding="utf-8")
        rows.append(f"sol\t{(lw / 'sol.R').as_posix()}\t{lw.as_posix()}")
        (lw / "m.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
        subprocess.run([RSCRIPT, str(work / "driver.R"), str(lw / "m.tsv")], cwd=lw, capture_output=True, env=env, timeout=1800)
        out = (lw / "sol.out").read_text(encoding="utf-8", errors="replace") if (lw / "sol.out").exists() else ""
        err = (lw / "sol.err").read_text(encoding="utf-8", errors="replace").strip() if (lw / "sol.err").exists() else "no result"
        plots = len([p for p in lw.glob("sol-*.png")])
        status = "FAIL " + err if err else "OK"
        if err:
            failed.append(k)
        print(f"\n===== {k} {status}  ({plots} plot file(s))\n{out[-1800:]}")
    print("\nFAILED:", failed)


if __name__ == "__main__":
    main()
