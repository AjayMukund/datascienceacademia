"""lesson_runner.py — execute the Python code blocks of a portal lesson file and check / fix their shown output.

    python tools/lesson_runner.py lesson-content.js            report blocks whose shown output differs from a real run
    python tools/lesson_runner.py lesson-content.js --fix      rewrite those outputs (only when two runs agree) and
                                                               add the charts the code draws as figure sections
    options: --charts-dir assets/lessons/python/charts   --skip python-w6-l4,python-w6-l5 (lessons with deliberate errors)
             --add-out   with --fix, also add the real output to blocks that show none (only when both runs agree)

Blocks run in order inside one namespace per lesson (later blocks may use earlier variables), in a temp folder,
with input() answering "42" and plt.show() disabled. Matplotlib figures left open after a block are saved as WebP.
"""
from __future__ import annotations

import argparse
import builtins
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LESSONS = ROOT / "content" / "lessons"
CODE = re.compile(r"\{\s*type:\s*'code'")
NEXT = re.compile(r"\{\s*type:\s*'")
TL = lambda name: re.compile(name + r":\s*`((?:[^`\\]|\\.)*)`", re.S)
SRC, OUT = TL("src"), TL("out")
LANG = re.compile(r"lang:\s*'([^']+)'")
KEY = re.compile(r"\nL\['([^']+)'\]\s*=\s*\{")
FILE_BLOCK = re.compile(r"#\s*([\w-]+\.py)\b")   # first line names a file, e.g. "# serve.py — run with uvicorn"


def unjs(t: str) -> str:
    return re.sub(r"\\(.)", r"\1", t)


def tojs(t: str) -> str:
    return t.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")


def blocks(text: str):
    """Yield (lesson_key, block_no, src, out_span|None, out_text|None, section_end) for python code sections."""
    keys = [(m.group(1), m.end()) for m in KEY.finditer(text)]
    for i, (key, start) in enumerate(keys):
        end = keys[i + 1][1] if i + 1 < len(keys) else len(text)
        n = 0
        for cm in CODE.finditer(text, start, end):
            nm = NEXT.search(text, cm.end(), end)
            sec_end = nm.start() if nm else end
            region = text[cm.start():sec_end]
            lang = (LANG.search(region) or [None, "python"])[1]
            sm = SRC.search(region)
            if not sm or lang not in ("python", "py"):
                continue
            om = OUT.search(region)
            ospan = (cm.start() + om.start(1), cm.start() + om.end(1)) if om else None
            close = cm.start() + region.rstrip().rstrip(",").rstrip().rfind("}")
            yield key, n, unjs(sm.group(1)), ospan, (unjs(om.group(1)) if om else None), close
            n += 1


def run_file(name: str, charts: Path | None, skip: set[str]) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    text = (LESSONS / name).read_text(encoding="utf-8")
    os.chdir(tempfile.mkdtemp(prefix="lessonrun_"))
    sys.path.insert(0, os.getcwd())   # like a notebook: files saved by '# x.py' blocks are importable
    builtins.input = lambda prompt="": (print(prompt, end=""), "42")[1]
    plt.show = lambda *a, **k: None
    prelude = Path(os.environ["LESSON_PRELUDE"]).read_text(encoding="utf-8") if os.environ.get("LESSON_PRELUDE") else ""
    if prelude:   # e.g. cap Trainer at a few steps for a smoke test on a CPU (set via --prelude)
        exec(compile(prelude, "prelude", "exec"), {"__name__": "prelude"})
    res, ns, cur = {}, {}, None
    for key, n, src, _, _, _ in blocks(text):
        if key != cur:   # a fresh __main__ per lesson, so classes defined in a lesson can be pickled
            mod = types.ModuleType("__main__")
            sys.modules["__main__"] = mod
            ns, cur = mod.__dict__, key
            plt.close("all")
            here = os.path.normcase(os.getcwd())   # forget modules imported from saved files of the previous lesson
            for name, m in list(sys.modules.items()):
                f = getattr(m, "__file__", None)
                if f and os.path.normcase(os.path.dirname(os.path.abspath(f))) == here:
                    del sys.modules[name]
            os.chdir(tempfile.mkdtemp(prefix="lessonrun_"))   # a clean folder per lesson (no mlflow.db / model files leak)
            sys.path[0] = os.getcwd()
        buf, err, figs = io.StringIO(), None, []
        if key not in skip:
            try:
                code = compile(src, f"{key}#{n}", "exec")
                fm = FILE_BLOCK.match(src)
                if fm:   # '# serve.py …' blocks are files to save (like %%writefile in the notebooks), not cells to run
                    Path(fm.group(1)).write_text(src, encoding="utf-8")
                else:
                    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                        exec(code, ns)
            except SystemExit:
                pass
            except Exception as e:  # noqa: BLE001
                err = f"{type(e).__name__}: {e}"
            if charts is not None:
                for j, num in enumerate(plt.get_fignums()):
                    fig = plt.figure(num)
                    path = charts / f"{key}-{n}{'-' + str(j + 1) if j else ''}.webp"
                    path.parent.mkdir(parents=True, exist_ok=True)
                    b = io.BytesIO()
                    fig.savefig(b, format="png", dpi=110, bbox_inches="tight", facecolor="white")
                    from PIL import Image
                    Image.open(b).save(path, "WEBP", quality=86, method=6)
                    titles = [a.get_title() for a in fig.axes if a.get_title()] or ([fig._suptitle.get_text()] if fig._suptitle else [])
                    figs.append({"src": str(path.relative_to(ROOT)).replace("\\", "/"), "titles": titles})
                plt.close("all")
        res[f"{key}#{n}"] = {"got": buf.getvalue(), "err": err, "figs": figs}
    return res


def norm(t: str | None) -> list[str]:
    return [l.rstrip() for l in (t or "").strip().splitlines() if l.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--charts-dir")
    ap.add_argument("--skip", default="")
    ap.add_argument("--add-out", action="store_true")
    ap.add_argument("--once", action="store_true", help="one run only — quick error report; never use with --fix")
    ap.add_argument("--prelude", help="Python file run once before the lessons (e.g. monkeypatches for a smoke test)")
    ap.add_argument("--_child", action="store_true")
    a = ap.parse_args()
    skip = set(filter(None, a.skip.split(",")))
    if a._child:                                   # one isolated run → JSON on stdout
        charts = ROOT / a.charts_dir if a.charts_dir else None
        print(json.dumps(run_file(a.file, charts, skip)))
        return
    runs = []
    assert not (a.once and a.fix), "--once is for error reports only"
    for seed in (("1",) if a.once else ("1", "2")):   # two runs with different hash seeds expose order-dependent output
        env = dict(os.environ, PYTHONHASHSEED=seed, PYTHONIOENCODING="utf-8", MPLBACKEND="Agg")
        if a.prelude:
            env["LESSON_PRELUDE"] = str(Path(a.prelude).resolve())
        cmd = [sys.executable, __file__, a.file, "--_child", "--skip", a.skip]
        if a.charts_dir and seed == "1":
            cmd += ["--charts-dir", a.charts_dir]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env)
        if p.returncode:
            sys.exit(p.stderr[-3000:])
        runs.append(json.loads(p.stdout.strip().splitlines()[-1]))
    r1, r2 = runs if len(runs) == 2 else (runs[0], runs[0])
    path = LESSONS / a.file
    text = path.read_text(encoding="utf-8")
    edits, report = [], []
    for key, n, src, ospan, shown, close in blocks(text):
        b1, b2 = r1.get(f"{key}#{n}"), r2.get(f"{key}#{n}")
        if not b1 or key in skip:
            continue
        if FILE_BLOCK.match(src) and not b1["err"]:   # saved, not run: its shown output (if any) is an explanation
            continue
        stable = b1["got"] == b2["got"] and not b1["err"]
        if b1["err"]:
            report.append(f"{key}#{n} ERROR {b1['err'][:120]}")
        elif shown is not None and norm(shown) != norm(b1["got"]):
            report.append(f"{key}#{n} {'FIXED' if stable else 'VARIES (left as is)'}  shown {norm(shown)[:1]} → real {norm(b1['got'])[:1]}")
            if a.fix and stable:
                edits.append((ospan[0], ospan[1], tojs(b1["got"].rstrip("\n"))))
        elif shown is None and a.add_out and b1["got"].strip():
            if stable:                             # insert  , out: `...`  just before the section's closing brace
                at = len(text[:close].rstrip())
                edits.append((at, at, ", out: `" + tojs(b1["got"].rstrip("\n")) + "`"))
                report.append(f"{key}#{n} + output ({len(norm(b1['got']))} lines)")
            else:
                report.append(f"{key}#{n} output VARIES between runs (not added)")
        b1["figs"] = [f for f in b1["figs"] if f"src:'{f['src']}'" not in text]   # already added on an earlier run
        if a.fix and b1["figs"]:
            fig_js = "".join(
                f",\n    {{ type:'figure', src:'{f['src']}', alt:'{tojs(('Chart: ' + ' / '.join(' '.join(x.split()) for x in f['titles'])) if f['titles'] else 'Chart produced by the code above').replace(chr(39), chr(8217))}', "
                f"caption:'What you should see when you run the code above.' }}" for f in b1["figs"])
            edits.append((close + 1, close + 1, fig_js))
            report.append(f"{key}#{n} + {len(b1['figs'])} chart(s)")
    for s, e, new in sorted(edits, reverse=True):
        text = text[:s] + new + text[e:]
    if a.fix and edits:
        path.write_text(text, encoding="utf-8", newline="\n")
    print("\n".join(report))
    print(f"{len(report)} notes; {len(edits)} edits {'applied' if a.fix else '(dry run)'}")


if __name__ == "__main__":
    main()
