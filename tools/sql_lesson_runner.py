"""sql_lesson_runner.py — run the SQL examples of a portal lesson file on a real PostgreSQL and check their shown output.

    python tools/sql_lesson_runner.py sql-content.js              report: MISMATCH / ERROR / MANUAL per block
    python tools/sql_lesson_runner.py sql-content.js --fix        rewrite mismatching result tables from the real result
    options: --skip key1,key2      --setup-file path.sql (default: the SQL_SETUP constant in the lesson file)
             --solutions           also run every exercise solution (reported, never rewritten)

Needs `pip install pgserver psycopg2-binary sqlparse` (pgserver bundles a private PostgreSQL 16 — nothing to install
system-wide). Every lesson starts from a freshly loaded sample database; its blocks then run in order, statement by
statement, like a student would run them. Values come back as PostgreSQL's own text (NULL shown as NULL).

Shown outputs are psql-style tables (│ / ┼), possibly several per block (one per result-returning statement, with
'-- label' lines between them). A table may stop early with a '...' row — only the rows shown are checked and --fix keeps
the same cut. Numbers are compared at the precision shown (75000 ≙ 75000.00). A block whose comments contain
'-- ERROR' is a deliberate error: it passes when PostgreSQL raises an error, and --fix shows the real message.
EXPLAIN output (plans, timings) is never compared.
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LESSONS = ROOT / "content" / "lessons"
sys.path.insert(0, str(ROOT / "tools"))
from lesson_runner import CODE, KEY, LANG, NEXT, OUT, SRC, tojs, unjs  # noqa: E402

BT = chr(96)
SETUP_RE = re.compile(r"const SQL_SETUP\s*=\s*" + BT + r"((?:[^" + BT + r"\\]|\\.)*)" + BT, re.S)
NUM = re.compile(r"^-?\d+(?:\.\d+)?$")
SOL = re.compile(r"solution:\s*" + BT + r"((?:[^" + BT + r"\\]|\\.)*)" + BT, re.S)


def sql_blocks(text: str):
    keys = [(m.group(1), m.end()) for m in KEY.finditer(text)]
    for i, (key, start) in enumerate(keys):
        end = keys[i + 1][1] if i + 1 < len(keys) else len(text)
        n = 0
        for cm in CODE.finditer(text, start, end):
            nm = NEXT.search(text, cm.end(), end)
            region = text[cm.start():(nm.start() if nm else end)]
            lang = (LANG.search(region) or [None, ""])[1]
            sm = SRC.search(region)
            if lang != "sql" or not sm:
                continue
            om = OUT.search(region)
            ospan = (cm.start() + om.start(1), cm.start() + om.end(1)) if om else None
            close = cm.start() + region.rstrip().rstrip(",").rstrip().rfind("}")
            yield key, n, unjs(sm.group(1)), ospan, (unjs(om.group(1)) if om else None), close
            n += 1


# ── shown tables ─────────────────────────────────────────────────────────────
def is_sep(line: str) -> bool:
    s = line.strip()
    return len(s) > 2 and set(s) <= set("─┼-+")


def find_tables(out: str):
    """→ list of dicts {start, end (line indexes, end exclusive), header, rows, truncated, footer}."""
    lines = out.split("\n")
    tables, i = [], 0
    while i < len(lines) - 1:
        if is_sep(lines[i + 1]) and lines[i].strip() and not lines[i].strip().startswith("--"):
            header = [c.strip() for c in lines[i].split("│")]
            j, rows, truncated, footer = i + 2, [], False, None
            while j < len(lines):
                s = lines[j].strip()
                if re.match(r"^\(\d+ rows?\)$", s):
                    footer = s
                    j += 1
                    break
                if not s or s.startswith("--"):
                    break
                if s.startswith("...") or s == "…" or set(s.replace("│", "").strip()) <= {".", " ", "…"}:
                    truncated = True
                    j += 1
                    continue
                if truncated or ("│" not in lines[j] and len(header) > 1):
                    break
                rows.append([c.strip() for c in lines[j].split("│")])
                j += 1
            tables.append(dict(start=i, end=j, header=header, rows=rows, truncated=truncated, footer=footer))
            i = j
        else:
            i += 1
    return tables


def same(shown: str, real: str) -> bool:
    real = real.strip()                       # shown cells are read without their padding
    if shown == real or (shown.upper() == "NULL" and real == "NULL"):
        return True
    if NUM.match(shown) and NUM.match(real):
        d = len(shown.split(".")[1]) if "." in shown else 0
        return abs(round(float(real), d) - float(shown)) < 10 ** -d / 2 + 1e-9
    return False


def render(cols, rows, show=None):
    """psql-style table in the course's format; show = rows to show before a '...' line."""
    body = rows if show is None else rows[:show]
    num = [bool(rows) and all(r[i] in ("", "NULL") or NUM.match(r[i]) for r in rows) for i in range(len(cols))]
    w = [max([len(c)] + [len(r[i]) for r in body]) for i, c in enumerate(cols)]
    fmt = lambda vals, head=False: "│".join(" " + (v.ljust(w[i]) if head or not num[i] else v.rjust(w[i])) + " " for i, v in enumerate(vals)).rstrip()
    out = [fmt(cols, True), "┼".join("─" * (x + 2) for x in w)] + [fmt(r) for r in body]
    if show is not None and show < len(rows):
        out.append(" ...")
    out.append(f"({len(rows)} row{'s' if len(rows) != 1 else ''})")
    return out


def compare(t, cols, rows):
    problems = []
    keep = [i for i, c in enumerate(cols) if not c.lower().endswith('_at')]   # timestamps such as refreshed_at change every run
    if len(keep) < len(cols) and len(t['header']) == len(cols):
        cols = [cols[i] for i in keep]
        rows = [[r[i] for i in keep] for r in rows]
        t = dict(t, header=[t['header'][i] for i in keep], rows=[[r[i] for i in keep] if len(r) == len(t['header']) else r for r in t['rows']])
    if [h.lower() for h in t["header"]] != [c.lower() for c in cols]:
        problems.append(f"columns shown {t['header']} real {cols}")
    if not t["truncated"] and len(t["rows"]) != len(rows):
        problems.append(f"rows shown {len(t['rows'])} real {len(rows)}")
    for i, sr in enumerate(t["rows"]):
        if i >= len(rows):
            problems.append(f"row {i + 1} shown, query returns {len(rows)}")
            break
        if len(sr) != len(rows[i]) or not all(same(s, r) for s, r in zip(sr, rows[i])):
            problems.append(f"row {i + 1} shown {sr} real {rows[i]}")
            break
    return problems


# ── database ────────────────────────────────────────────────────────────────
class DB:
    def __init__(self, setup: str):
        import pgserver
        import psycopg2
        import psycopg2.extensions as ext
        import sqlparse
        self.split = sqlparse.split
        self.srv = pgserver.get_server(tempfile.mkdtemp(prefix="sqllesson_"), cleanup_mode="stop")
        self.conn = psycopg2.connect(self.srv.get_uri())
        self.conn.autocommit = True
        with self.conn.cursor() as c:            # every value as PostgreSQL's own text output
            c.execute("SELECT array_agg(oid) FROM pg_type")
            oids = tuple(c.fetchone()[0])
        ext.register_type(ext.new_type(oids, "PGTEXT", lambda v, cur: v))
        self.setup = setup

    def reset(self):
        with self.conn.cursor() as c:
            c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
            c.execute(self.setup)

    def run(self, sql: str):
        """→ (results, error): results = [(cols, rows, is_explain)] for statements that return rows."""
        results = []
        for stmt in self.split(sql):
            body = re.sub(r"--[^\n]*", "", stmt).strip()
            if not body or body == ";":
                continue
            try:
                with self.conn.cursor() as c:
                    c.execute(stmt)
                    if c.description is not None:
                        cols = [d.name for d in c.description]
                        rows = [["NULL" if v is None else str(v) for v in r] for r in c.fetchall()]
                        results.append((cols, rows, body.upper().startswith("EXPLAIN")))
            except Exception as e:  # noqa: BLE001
                return results, e
        return results, None


def err_text(e) -> str:
    msg = getattr(getattr(e, "diag", None), "message_primary", None) or str(e).splitlines()[0]
    det = getattr(getattr(e, "diag", None), "message_detail", None)
    return f"ERROR:  {msg}" + (f"\nDETAIL:  {det}" if det else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--solutions", action="store_true")
    ap.add_argument("--skip", default="")
    ap.add_argument("--setup-file")
    a = ap.parse_args()
    skip = set(filter(None, a.skip.split(",")))
    path = LESSONS / a.file
    text = path.read_text(encoding="utf-8")
    setup = Path(a.setup_file).read_text(encoding="utf-8") if a.setup_file else unjs(SETUP_RE.search(text).group(1))
    db = DB(setup)
    edits, report, cur = [], [], None
    for key, n, src, ospan, shown, close in sql_blocks(text):
        if key in skip:
            continue
        if key != cur:
            db.reset()
            cur = key
        tag = f"{key}#{n}"
        results, err = db.run(src)
        expected_error = "-- ERROR" in src
        if err is not None:
            if not expected_error:
                report.append(f"{tag} ERROR {err_text(err).splitlines()[0][:160]}")
                continue
            if a.fix and ospan and err_text(err) not in (shown or ""):
                edits.append((ospan[0], ospan[1], tojs(err_text(err))))
                report.append(f"{tag} expected error — real message written")
            elif a.fix and not ospan:
                at = len(text[:close].rstrip())
                edits.append((at, at, ", out:" + BT + tojs(err_text(err)) + BT))
                report.append(f"{tag} expected error — real message added")
            continue
        if shown is None:
            continue
        results = [r for r in results if not r[2]]                 # EXPLAIN output is never compared
        tables = find_tables(shown)
        if not tables:
            if results and re.search(r"\(0 rows", shown) and all(len(r[1]) == 0 for r in results):
                continue
            if results and any(r[1] for r in results):
                report.append(f"{tag} MANUAL shown output has no table but the query returns rows")
            continue
        if len(tables) == len(results):
            pairs = list(zip(tables, results))
        elif len(tables) == 1 and results:
            match = [r for r in results if [c.lower() for c in r[0]] == [h.lower() for h in tables[0]["header"]]]
            pairs = [(tables[0], (match or results)[-1])]
        else:
            if results:                                          # (EXPLAIN-only blocks have none left)
                report.append(f"{tag} MANUAL {len(tables)} tables shown, {len(results)} result sets")
            continue
        lines = shown.split("\n")
        bad = False
        for t, (cols, rows, _) in reversed(pairs):
            problems = compare(t, cols, rows)
            if problems:
                bad = True
                report.append(f"{tag} MISMATCH " + " | ".join(problems)[:260])
                lines[t["start"]:t["end"]] = render(cols, rows, len(t["rows"]) if t["truncated"] else None)
        if bad and a.fix:
            edits.append((ospan[0], ospan[1], tojs("\n".join(lines))))
    if a.solutions:
        keys = [(m.group(1), m.end()) for m in KEY.finditer(text)]
        for i, (key, s) in enumerate(keys):
            e = keys[i + 1][1] if i + 1 < len(keys) else len(text)
            for j, m in enumerate(SOL.finditer(text, s, e)):
                sol = unjs(m.group(1))
                if re.search(r"^\s*(import|from)\s+\w+|^\s*def ", sol, re.M):
                    continue                      # a Python solution (psycopg2 / pandas lessons)
                db.reset()
                results, err = db.run(sol)
                if err is not None:
                    report.append(f"{key} solution{j} ERROR {err_text(err).splitlines()[0][:160]}")
    for s, e, new in sorted(edits, reverse=True):
        text = text[:s] + new + text[e:]
    if a.fix and edits:
        path.write_text(text, encoding="utf-8", newline="\n")
    print("\n".join(report))
    print(f"{len(report)} notes; {len(edits)} outputs rewritten {'' if a.fix else '(dry run)'}")


if __name__ == "__main__":
    main()
