"""r_lesson_runner.py — run the R code blocks of a portal lesson file and check / fix their shown output.

    python tools/r_lesson_runner.py r-content.js                 report blocks whose shown output differs from a real run
    python tools/r_lesson_runner.py r-content.js --fix --add-out --charts-dir assets/lessons/r/charts
    options: --only r-w1-l1,r-w1-l2   --skip KEYS   --once (one run, error report only)   --rlib E:/dsa-scratch/rlib

Each lesson runs in its own Rscript process; its blocks run in order in one environment, like a console session:
source(print.eval = TRUE) prints every visible top-level value, stdout only (package messages and warnings are left out,
as with knitr's message = FALSE). Plots drawn by a block are saved as WebP (blank pages skipped). Each lesson runs twice
and only identical output is written. Blocks whose first line names a file ("# app.R …") are not run.
With --fix, a shown output that the real run does not produce (e.g. a "[Chart: …]" placeholder) is removed.
"""
from __future__ import annotations

import argparse
import io
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lesson_runner import CODE, KEY, LANG, NEXT, OUT, SRC, norm, tojs, unjs  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LESSONS = ROOT / "content" / "lessons"
RSCRIPT = r"C:\Program Files\R\R-4.6.2\bin\Rscript.exe"
PANDOC = r"E:\dsa-scratch\pandoc\pandoc-3.14"
FILE_BLOCK = re.compile(r"#\s*([\w-]+\.(R|Rmd|qmd))\b")

DRIVER = r'''
args <- commandArgs(TRUE)
manifest <- read.delim(args[1], header = FALSE, sep = "\t", quote = "", colClasses = "character")
options(width = 80, warn = 1, cli.num_colors = 1, crayon.enabled = FALSE, pillar.bold = FALSE)
env <- new.env(parent = globalenv())
for (i in seq_len(nrow(manifest))) {
  id <- manifest[i, 1]; src <- manifest[i, 2]; outdir <- manifest[i, 3]
  png(file.path(outdir, paste0(id, "-%d.png")), width = 980, height = 600, res = 110, type = "cairo")
  con <- file(file.path(outdir, paste0(id, ".out")), open = "wt", encoding = "UTF-8")
  sink(con)
  err <- tryCatch({
    source(src, local = env, echo = FALSE, print.eval = TRUE, encoding = "UTF-8"); ""
  }, error = function(e) paste0("Error: ", conditionMessage(e)))
  sink(); close(con)
  while (dev.cur() > 1) dev.off()
  writeLines(err, file.path(outdir, paste0(id, ".err")), useBytes = TRUE)
}
'''


def blocks(text: str):
    """Yield (key, n, src, out_span|None, out_text|None, section_start, section_end) for R code sections."""
    keys = [(m.group(1), m.end()) for m in KEY.finditer(text)]
    for i, (key, start) in enumerate(keys):
        end = keys[i + 1][1] if i + 1 < len(keys) else len(text)
        n = 0
        for cm in CODE.finditer(text, start, end):
            nm = NEXT.search(text, cm.end(), end)
            sec_end = nm.start() if nm else end
            region = text[cm.start():sec_end]
            lang = (LANG.search(region) or [None, ""])[1]
            sm = SRC.search(region)
            if not sm or lang.lower() != "r":
                continue
            om = OUT.search(region)
            ospan = (cm.start() + om.start(1), cm.start() + om.end(1)) if om else None
            close = cm.start() + region.rstrip().rstrip(",").rstrip().rfind("}")
            yield key, n, unjs(sm.group(1)), ospan, (unjs(om.group(1)) if om else None), cm.start(), close
            n += 1


def blank(png: Path) -> bool:
    from PIL import Image
    ext = Image.open(png).convert("L").getextrema()
    return ext[0] == ext[1]


def run_once(text: str, keys: set[str], rlib: str | None) -> dict:
    work = Path(tempfile.mkdtemp(prefix="rlesson_"))
    res: dict = {}
    by_key: dict[str, list] = {}
    for key, n, src, *_ in blocks(text):
        if key in keys:
            by_key.setdefault(key, []).append((n, src))
    (work / "driver.R").write_text(DRIVER, encoding="utf-8")
    env = dict(os.environ, LANG="en_US.UTF-8")
    if rlib:      # an extra library searched first (keeps the user's own library too)
        env["R_LIBS"] = rlib
    if Path(PANDOC).is_dir():   # portable pandoc for rmarkdown::render (no system install)
        env["RSTUDIO_PANDOC"] = PANDOC
    for key, items in by_key.items():
        lw = work / key
        lw.mkdir()
        rows = []
        for n, src in items:
            if FILE_BLOCK.match(src):
                res[f"{key}#{n}"] = {"got": "", "err": "", "figs": [], "file": True}
                continue
            f = lw / f"b{n}.R"
            f.write_text(src + "\n", encoding="utf-8")
            rows.append(f"{key}-{n}\t{f.as_posix()}\t{lw.as_posix()}")
        if not rows:
            continue
        (lw / "manifest.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
        p = subprocess.run([RSCRIPT, str(work / "driver.R"), str(lw / "manifest.tsv")], cwd=lw, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", env=env, timeout=1800)
        for n, src in items:
            if FILE_BLOCK.match(src):
                continue
            stem = f"{key}-{n}"
            out_f, err_f = lw / f"{stem}.out", lw / f"{stem}.err"
            got = out_f.read_text(encoding="utf-8", errors="replace") if out_f.exists() else ""
            err = err_f.read_text(encoding="utf-8", errors="replace").strip() if err_f.exists() else f"(no result — R exited: {p.stderr[-400:]})"
            figs = [png for png in sorted(lw.glob(f"{stem}-*.png"), key=lambda q: int(q.stem.rsplit('-', 1)[1])) if not blank(png)]
            res[f"{key}#{n}"] = {"got": got, "err": err, "figs": figs}
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--add-out", action="store_true")
    ap.add_argument("--charts-dir")
    ap.add_argument("--only", default="")
    ap.add_argument("--skip", default="")
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--rlib", default=r"E:/dsa-scratch/rlib")
    a = ap.parse_args()
    path = LESSONS / a.file
    text = path.read_text(encoding="utf-8")
    all_keys = {k for k, *_ in blocks(text)}
    keys = set(filter(None, a.only.split(","))) or all_keys
    keys -= set(filter(None, a.skip.split(",")))
    r1 = run_once(text, keys, a.rlib)
    r2 = r1 if a.once else run_once(text, keys, a.rlib)
    charts = ROOT / a.charts_dir if a.charts_dir else None
    edits, report = [], []
    for key, n, src, ospan, shown, sec_start, close in blocks(text):
        b1, b2 = r1.get(f"{key}#{n}"), r2.get(f"{key}#{n}")
        if key not in keys or not b1 or b1.get("file"):
            continue
        stable = b1["got"] == b2["got"] and not b1["err"]
        got = b1["got"].rstrip("\n")
        if b1["err"]:
            report.append(f"{key}#{n} ERROR {b1['err'][:200]}")
        elif shown is not None and norm(shown) != norm(got):
            if not got.strip():
                report.append(f"{key}#{n} REMOVED shown output (real run prints nothing) {norm(shown)[:1]}")
                if a.fix:
                    om = re.search(r",\s*out:\s*`(?:[^`\\]|\\.)*`", text[sec_start:close])
                    edits.append((sec_start + om.start(), sec_start + om.end(), ""))
            else:
                report.append(f"{key}#{n} {'FIXED' if stable else 'VARIES (left as is)'}  shown {norm(shown)[:1]} → real {norm(got)[:1]}")
                if a.fix and stable:
                    edits.append((ospan[0], ospan[1], tojs(got)))
        elif shown is None and a.add_out and got.strip():
            if stable:
                at = len(text[:close].rstrip())
                edits.append((at, at, ", out: `" + tojs(got) + "`"))
                report.append(f"{key}#{n} + output ({len(norm(got))} lines)")
            else:
                report.append(f"{key}#{n} output VARIES between runs (not added)")
        if a.fix and charts is not None and b1["figs"] and not b1["err"]:
            from PIL import Image
            new = []
            for j, png in enumerate(b1["figs"]):
                rel = f"{a.charts_dir.rstrip('/')}/{key}-{n}{'-' + str(j + 1) if j else ''}.webp"
                (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
                Image.open(png).convert("RGB").save(ROOT / rel, "WEBP", quality=86, method=6)
                if f"src:'{rel}'" not in text:
                    new.append(rel)
            if new:
                fig_js = "".join(f",\n    {{ type:'figure', src:'{r}', alt:'Chart produced by the R code above', "
                                 f"caption:'What you should see when you run the code above.' }}" for r in new)
                edits.append((close + 1, close + 1, fig_js))
                report.append(f"{key}#{n} + {len(new)} chart(s)")
    for s, e, new in sorted(edits, key=lambda x: (x[0], x[1]), reverse=True):
        text = text[:s] + new + text[e:]
    if a.fix and edits:
        path.write_text(text, encoding="utf-8", newline="\n")
    print("\n".join(report))
    print(f"{len(report)} notes; {len(edits)} edits {'applied' if a.fix else '(dry run)'}")


if __name__ == "__main__":
    main()
