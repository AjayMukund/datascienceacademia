"""Teaching diagrams for the R Programming portal course → assets/lessons/r/diagrams/*.svg

    python tools/diagrams/r_course.py

Same palette and helpers as the other course diagram scripts.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)
from dl_course import GRID, lines, pill  # noqa: E402
from cv_course import rect  # noqa: E402
from genai_course import RED_BG, flow  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "r" / "diagrams"


def cells(x, y, vals, w=46, h=34, hi=(), mono=True, fill=NAVY_BG, hfill=GOLD_BG, size=12.5):
    b = ""
    for i, v in enumerate(vals):
        gold = i in hi
        b += box(x + i * w, y, w - 4, h, hfill if gold else fill, GOLD if gold else NAVY, 5) + t(x + i * w + (w - 4) / 2, y + h / 2 + 4.5, str(v), size, NAVY, 700, mono=mono)
    return b


# 1. RStudio panes
def rstudio_panes():
    W, H = 760, 336
    b = heading(W, "The four RStudio panes", "write in Source, run in Console, watch Environment, see output in Plots/Help")
    panes = [(30, 76, "Source", "your .R / .Rmd files\nCtrl+Enter runs a line", GOLD_BG, GOLD),
             (390, 76, "Environment / History", "every object in memory\nand past commands", NAVY_BG, NAVY),
             (30, 196, "Console", "R runs code here, live\n> prompt", TEAL_BG, TEAL),
             (390, 196, "Files / Plots / Packages / Help", "charts appear here;\n?mean opens help", NAVY_BG, NAVY)]
    for x, y, n, d, f, s in panes:
        b += box(x, y, 340, 108, f, s, 10) + t(x + 170, y + 34, n, 14, NAVY, 800) + lines(x + 170, y + 60, d, 12, MUTED, 400, 16)
    b += t(380, 326, "shortcuts: Ctrl+Enter run · Alt+- inserts <- · Ctrl+Shift+M inserts the pipe", 11.5, NAVY, 700)
    return svg(W, H, b, "RStudio's four panes: Source, Console, Environment and Files/Plots/Help")


# 2. vector indexing
def vector_indexing():
    W, H = 760, 300
    b = heading(W, "Four ways to pick from a vector", "R counts from 1 — there is no element 0")
    names = ["priya", "rajan", "ananya", "bala", "chitra"]
    vals = [88, 92, 76, 85, 91]
    b += t(30, 88, "students", 12, MUTED, 700, "start")
    for i, (n, v) in enumerate(zip(names, vals)):
        x = 110 + i * 70
        b += t(x + 32, 82, f"[{i + 1}]", 11, MUTED, 400, mono=True)
        b += box(x, 88, 64, 40, NAVY_BG, NAVY, 6) + t(x + 32, 106, str(v), 13, NAVY, 800, mono=True) + t(x + 32, 121, n, 9.5, MUTED, 400)
    rows = [("students[c(1, 3)]", "by position", (0, 2)), ("students[-2]", "drop position 2", (0, 2, 3, 4)),
            ("students[students >= 85]", "by a TRUE/FALSE test", (0, 1, 3, 4)), ("students[\"bala\"]", "by name", (3,))]
    for r, (code, what, keep) in enumerate(rows):
        y = 148 + r * 36
        b += t(30, y + 20, code, 12, NAVY, 700, "start", mono=True) + t(300, y + 20, what, 11.5, MUTED, 400, "start")
        for i in range(5):
            x = 460 + i * 56
            on = i in keep
            b += box(x, y + 4, 50, 24, GOLD_BG if on else "#F7F8FA", GOLD if on else GRID, 5) + t(x + 25, y + 21, str(vals[i]) if on else "·", 11, NAVY if on else MUTED, 700, mono=True)
    return svg(W, H, b, "Indexing a named vector by position, by negative position, by a logical test and by name")


# 3. type coercion
def type_coercion():
    W, H = 760, 260
    b = heading(W, "Mix types in c() and R promotes everything upwards", "logical → integer → double → character")
    steps = [("logical", "TRUE"), ("integer", "1L"), ("double", "3.14"), ("character", "\"hello\"")]
    for i, (n, ex) in enumerate(steps):
        x = 40 + i * 180
        b += box(x, 92, 140, 66, GOLD_BG if i == 3 else NAVY_BG, GOLD if i == 3 else NAVY, 10) + t(x + 70, 120, n, 14, NAVY, 800) + t(x + 70, 142, ex, 12.5, MUTED, 400, mono=True)
        if i < 3:
            b += line(x + 142, 125, x + 178, 125)
    b += t(380, 188, "c(TRUE, 1L, 3.14) → 1.00 1.00 3.14", 12, NAVY, 700, mono=True) + t(380, 208, "c(TRUE, 1L, 3.14, \"hello\") → \"TRUE\" \"1\" \"3.14\" \"hello\"", 12, NAVY, 700, mono=True)
    b += t(380, 238, "as.integer(3.9) → 3 (truncates)   ·   as.logical(\"yes\") → NA   ·   NA has a type too", 11.5, MUTED)
    return svg(W, H, b, "R's coercion order: logical, integer, double, character")


# 4. apply family
def apply_family():
    W, H = 760, 290
    b = heading(W, "Loop or apply? Pick the tool by its output", "all of these run a function on every element")
    rows = [("for (x in v) { … }", "anything (you build the result)", "when each step needs the previous one", NAVY_BG, NAVY),
            ("ifelse(test, a, b)", "a vector the same length", "vectorised if/else", TEAL_BG, TEAL),
            ("sapply(v, f)", "a vector (or matrix) if it can", "quick interactive work", GOLD_BG, GOLD),
            ("vapply(v, f, numeric(1))", "exactly the type you declare", "production code — fails loudly", GOLD_BG, GOLD),
            ("lapply(v, f)", "always a list", "results of different shapes", NAVY_BG, NAVY)]
    for i, (c, ret, when, f, s) in enumerate(rows):
        y = 76 + i * 40
        b += box(30, y, 250, 32, f, s, 6) + t(155, y + 21, c, 12, NAVY, 700, mono=True)
        b += t(296, y + 21, ret, 11.5, NAVY, 700, "start") + t(530, y + 21, when, 10.5, MUTED, 400, "start")
    return svg(W, H, b, "for loops, ifelse, sapply, vapply and lapply compared by what they return and when to use them")


# 5. string toolkit
def stringr_toolkit():
    W, H = 760, 310
    b = heading(W, "The everyday string toolkit", "stringr: every function starts with str_ and takes the string first")
    rows = [("clean", "str_trim · str_squish · str_to_lower / title", "trimws · tolower"),
            ("detect", "str_detect(x, \"@dsa\\\\.in$\")", "grepl"),
            ("extract", "str_extract(x, \"^[^@]+\")", "regmatches"),
            ("replace", "str_replace_all(x, \"DSA\", \"dsa\")", "gsub"),
            ("split / join", "str_split(x, \",\") · str_c(…, sep = \" \")", "strsplit · paste")]
    b += t(140, 84, "job", 11.5, MUTED, 700) + t(400, 84, "stringr", 11.5, MUTED, 700) + t(650, 84, "base R", 11.5, MUTED, 700)
    for i, (job, s, base) in enumerate(rows):
        y = 94 + i * 38
        b += pill(90, y, 100, 30, job, TEAL_BG, TEAL, 12) + t(400, y + 20, s, 12, NAVY, 700, mono=True) + t(650, y + 20, base, 12, MUTED, 400, mono=True)
    b += t(380, 300, "in R strings a regex backslash is written twice: \"\\\\.\" means a literal dot", 11.5, RED, 700)
    return svg(W, H, b, "stringr functions and their base R equivalents for cleaning, detecting, extracting, replacing and splitting strings")


# 6. matrix fill
def matrix_fill():
    W, H = 760, 270
    b = heading(W, "matrix(1:12, nrow = 3) fills column by column", "add byrow = TRUE to fill row by row instead")
    for k, (x0, byrow, title) in enumerate([(60, False, "default (column-major)"), (430, True, "byrow = TRUE")]):
        b += t(x0 + 130, 84, title, 13, NAVY, 800)
        for r in range(3):
            for c in range(4):
                v = r * 4 + c + 1 if byrow else c * 3 + r + 1
                hi = (c == 0) if not byrow else (r == 0)
                b += box(x0 + 20 + c * 56, 96 + r * 44, 50, 38, GOLD_BG if hi else NAVY_BG, GOLD if hi else NAVY, 6) + t(x0 + 45 + c * 56, 120 + r * 44, str(v), 13, NAVY, 800, mono=True)
    b += t(380, 254, "apply(m, 1, f) works across each ROW · apply(m, 2, f) works down each COLUMN", 12, NAVY, 700)
    return svg(W, H, b, "matrix filled column by column by default, and row by row with byrow = TRUE")


# 7. list access
def list_access():
    W, H = 760, 290
    b = heading(W, "[ ] keeps the box, [[ ]] and $ take the item out", "the most common list confusion in R")
    b += box(40, 90, 180, 150, NAVY_BG, NAVY, 12) + t(130, 112, "student (a list)", 13, NAVY, 800)
    for i, (k, v) in enumerate([("id", "\"DSA001\""), ("name", "\"Priya\""), ("scores", "c(88, 92, …)")]):
        b += box(56, 124 + i * 36, 148, 30, "white", GRID, 6) + t(66, 144 + i * 36, f"{k} = {v}", 11, NAVY, 600, "start", mono=True)
    rows = [("student[\"name\"]", "a list of length 1", "list(name = \"Priya\")", NAVY_BG, NAVY),
            ("student[[\"name\"]]", "the element itself", "\"Priya\"", GOLD_BG, GOLD),
            ("student$name", "the element itself", "\"Priya\"", GOLD_BG, GOLD)]
    for i, (c, what, res, f, s) in enumerate(rows):
        y = 96 + i * 50
        b += line(222, 165, 268, y + 18) + box(270, y, 170, 36, f, s, 8) + t(355, y + 23, c, 12, NAVY, 700, mono=True)
        b += t(456, y + 16, what, 11.5, MUTED, 400, "start") + t(456, y + 32, res, 12, NAVY, 700, "start", mono=True)
    return svg(W, H, b, "Single brackets return a sub-list; double brackets and the dollar sign return the element")


# 8. data frame anatomy
def dataframe_anatomy():
    W, H = 760, 300
    b = heading(W, "A data frame is a list of equal-length columns", "each column has one type; each row is one observation")
    cols = [("id", "chr", ["DSA001", "DSA002", "DSA003"]), ("name", "chr", ["Priya", "Rajan", "Ananya"]),
            ("score", "dbl", ["88", "72", "91"]), ("active", "lgl", ["TRUE", "TRUE", "FALSE"])]
    for c, (n, ty, vals) in enumerate(cols):
        x = 150 + c * 120
        b += box(x, 84, 112, 34, GOLD_BG, GOLD, 6) + t(x + 56, 100, n, 12.5, NAVY, 800, mono=True) + t(x + 56, 113, f"<{ty}>", 10, MUTED, 400, mono=True)
        for r, v in enumerate(vals):
            b += box(x, 122 + r * 36, 112, 32, NAVY_BG, NAVY, 5) + t(x + 56, 143 + r * 36, v, 12, NAVY, 600, mono=True)
    for r in range(3):
        b += t(130, 143 + r * 36, str(r + 1), 11, MUTED, 400, "end", mono=True)
    b += t(380, 254, "df$score → one column (a vector)   ·   df[2, ] → one row   ·   df[df$score > 80, \"name\"] → filter + pick", 11.5, NAVY, 700, mono=True)
    b += t(380, 280, "a tibble is the same thing with stricter rules and friendlier printing", 11.5, MUTED)
    return svg(W, H, b, "Anatomy of a data frame: named columns of one type each, rows as observations")


# 9. file formats
def file_formats():
    W, H = 760, 290
    b = heading(W, "Which reader for which file?", "read the data in with the right tool and types")
    rows = [("CSV / TSV", "readr::read_csv()", "fast, reports column types", NAVY_BG, NAVY),
            ("Excel .xlsx / .xls", "readxl::read_excel()", "pick sheet and range", NAVY_BG, NAVY),
            ("R objects", "saveRDS() / readRDS()", "exact round trip, keeps factors and dates", GOLD_BG, GOLD),
            ("Very large tables", "data.table::fread() · arrow", "multi-threaded / columnar Parquet", TEAL_BG, TEAL),
            ("Databases", "DBI + odbc / RPostgres", "query instead of loading everything", TEAL_BG, TEAL)]
    for i, (fmt, fn, note, f, s) in enumerate(rows):
        y = 76 + i * 40
        b += pill(30, y, 190, 32, fmt, f, s, 12) + t(240, y + 21, fn, 12, NAVY, 700, "start", mono=True) + t(500, y + 21, note, 11.5, MUTED, 400, "start")
    return svg(W, H, b, "Readers for CSV, Excel, RDS, very large files and databases")


# 10. data audit
def data_audit():
    W, H = 760, 250
    b = heading(W, "The first-look audit, before any analysis", "five questions to answer about every new dataset")
    b += flow([("Shape", "dim() · glimpse()"), ("Types", "str() · class()"), ("Missing", "colSums(is.na())"),
               ("Duplicates", "nrow − nrow(distinct)"), ("Distributions", "summary() · outliers")], 92, 24, 128, 18, 80, hi=(2,))
    b += t(380, 212, "then decide: drop, impute or flag — and write the decision down", 12, NAVY, 700)
    return svg(W, H, b, "Data audit steps: shape, types, missing values, duplicates, distributions")


# 11. pipe
def pipe_flow():
    W, H = 760, 260
    b = heading(W, "The pipe reads like a recipe", "x |> f(y) is the same as f(x, y)")
    b += t(380, 90, "arrange(filter(select(mtcars, mpg, cyl), cyl == 6), desc(mpg))   ← read inside-out", 12, MUTED, 400, mono=True)
    b += flow([("mtcars", "the data"), ("select()", "mpg, cyl"), ("filter()", "cyl == 6"), ("arrange()", "desc(mpg)")],
              118, 70, 140, 30, 70, hi=(3,))
    b += t(380, 222, "mtcars |> select(mpg, cyl) |> filter(cyl == 6) |> arrange(desc(mpg))   ← read top to bottom", 12, NAVY, 700, mono=True)
    return svg(W, H, b, "The native pipe turns nested function calls into a left-to-right sequence")


# 12. dplyr verbs
def dplyr_verbs():
    W, H = 760, 280
    b = heading(W, "Five dplyr verbs cover most data wrangling", "each takes a data frame and returns a data frame")
    rows = [("filter()", "keep rows", "rows ↓"), ("select()", "keep columns", "columns ↓"), ("mutate()", "add / change columns", "columns ↑"),
            ("arrange()", "sort rows", "order"), ("summarise()", "collapse to one row per group", "rows ↓↓")]
    for i, (v, what, eff) in enumerate(rows):
        x = 30 + i * 144
        b += box(x, 92, 134, 110, GOLD_BG if i == 2 else NAVY_BG, GOLD if i == 2 else NAVY, 10)
        b += t(x + 67, 124, v, 14, NAVY, 800, mono=True) + lines(x + 67, 152, what.replace(" / ", " /\n").replace(" to ", "\nto "), 11, MUTED, 400, 14) + t(x + 67, 192, eff, 12, TEAL, 700)
    b += t(380, 240, "+ group_by() to do any of them per group · case_when() inside mutate() for multi-way if/else", 12, NAVY, 700)
    return svg(W, H, b, "The five core dplyr verbs: filter, select, mutate, arrange, summarise")


# 13. split-apply-combine
def split_apply_combine():
    W, H = 760, 290
    b = heading(W, "group_by() + summarise() = split, apply, combine", "the R version of SQL's GROUP BY")
    data = [("North", 120), ("South", 95), ("North", 145), ("South", 110), ("North", 132), ("South", 98)]
    for i, (r, v) in enumerate(data):
        b += box(30, 78 + i * 30, 150, 26, GOLD_BG if r == "North" else TEAL_BG, GOLD if r == "North" else TEAL, 5) + t(105, 96 + i * 30, f"{r}  {v}", 11.5, NAVY, 700, mono=True)
    b += line(184, 165, 236, 120) + line(184, 165, 236, 210) + t(205, 100, "split", 11, MUTED, 700)
    b += box(240, 96, 170, 50, GOLD_BG, GOLD, 8) + t(325, 126, "North: 120 145 132", 11.5, NAVY, 700, mono=True)
    b += box(240, 186, 170, 50, TEAL_BG, TEAL, 8) + t(325, 216, "South: 95 110 98", 11.5, NAVY, 700, mono=True)
    b += line(412, 121, 470, 121) + line(412, 211, 470, 211) + t(441, 112, "sum()", 11, MUTED, 700) + t(441, 202, "sum()", 11, MUTED, 700)
    b += pill(472, 104, 100, 34, "397", GOLD_BG, GOLD, 13) + pill(472, 194, 100, 34, "303", TEAL_BG, TEAL, 13)
    b += line(574, 121, 620, 160) + line(574, 211, 620, 172) + t(598, 236, "combine", 11, MUTED, 700)
    b += box(622, 138, 120, 56, NAVY_BG, NAVY, 8) + lines(682, 160, "North 397\nSouth 303", 11.5, NAVY, 700, 16)
    b += t(380, 280, "sales |> group_by(region) |> summarise(total = sum(sales), .groups = \"drop\")", 11.5, NAVY, 700, mono=True)
    return svg(W, H, b, "Split-apply-combine: rows split by region, summed within each group, combined into a summary table")


# 14. pivot
def pivot_diagram():
    W, H = 760, 316
    b = heading(W, "Wide ⇄ long with pivot_longer() and pivot_wider()", "ggplot2 and most models want the long (tidy) form")
    b += t(150, 84, "wide", 13, NAVY, 800)
    for r, row in enumerate([["student", "Python", "R"], ["Priya", "88", "82"], ["Rajan", "72", "68"]]):
        b += cells(40, 94 + r * 38, row, w=76, hi=(1, 2) if r == 0 else (), size=11.5)
    b += path("M290,140 C330,110 370,110 410,140", GOLD, 2, True, gold=True) + t(350, 106, "pivot_longer()", 11.5, GOLD, 800, mono=True)
    b += path("M410,190 C370,220 330,220 290,190", TEAL, 2, True) + t(350, 238, "pivot_wider()", 11.5, TEAL, 800, mono=True)
    b += t(560, 84, "long (tidy)", 13, NAVY, 800)
    for r, row in enumerate([["student", "subject", "score"], ["Priya", "Python", "88"], ["Priya", "R", "82"], ["Rajan", "Python", "72"], ["Rajan", "R", "68"]]):
        b += cells(440, 94 + r * 38, row, w=96, hi=(1, 2) if r == 0 else (), size=11.5)
    b += t(380, 306, "one variable per column · one observation per row · one value per cell", 12, NAVY, 700)
    return svg(W, H, b, "pivot_longer turns subject columns into rows; pivot_wider turns them back")


# 15. joins
def joins():
    W, H = 760, 290
    b = heading(W, "Joins: which rows survive?", "students ⨝ batches on batch_id")
    kinds = [("inner_join", "both", (1, 1, 0)), ("left_join", "all students", (1, 1, 0.35)),
             ("full_join", "everything", (1, 1, 1)), ("anti_join", "students with no batch", (0.0, 0, 1))]
    for i, (n, keep, (lft, mid, rgt)) in enumerate(kinds):
        x = 40 + i * 180
        cx = x + 70
        lf = GOLD if (n != "anti_join") else GOLD
        b += f'<circle cx="{cx - 18}" cy="160" r="40" fill="{GOLD_BG if n in ("left_join", "full_join", "anti_join") else "white"}" stroke="{NAVY}" stroke-width="1.6"/>'
        b += f'<circle cx="{cx + 18}" cy="160" r="40" fill="{TEAL_BG if n == "full_join" else "white"}" stroke="{NAVY}" stroke-width="1.6" fill-opacity="0.85"/>'
        if n != "anti_join":
            b += f'<path d="M{cx},{125} A40,40 0 0,1 {cx},{195} A40,40 0 0,1 {cx},{125} Z" fill="{GOLD}" opacity="0.55"/>'
        else:
            b += f'<path d="M{cx},{125} A40,40 0 0,1 {cx},{195} A40,40 0 0,1 {cx},{125} Z" fill="white" stroke="{NAVY}" stroke-width="1.2"/>'
        b += t(cx, 222, n + "()", 13, NAVY, 800, mono=True) + t(cx, 242, keep, 11.5, MUTED)
        b += t(cx - 40, 108, "students", 10, MUTED) + t(cx + 40, 108, "batches", 10, MUTED)
    b += t(380, 280, "after a left_join, check nrow(result) == nrow(left) — more rows means duplicate keys on the right", 11.5, RED, 700)
    return svg(W, H, b, "Venn-style diagrams of inner, left, full and anti joins between students and batches")


# 16. choosing a test
def test_choice():
    W, H = 760, 312
    b = heading(W, "Which test answers your question?", "match the question and the data type to the test")
    rows = [("Is one mean different from a value?", "one numeric sample", "t.test(x, mu = 70)"),
            ("Do two groups differ?", "numeric × 2 groups", "t.test(a, b)  (Welch)"),
            ("Do 3+ groups differ?", "numeric × 3+ groups", "aov() → TukeyHSD()"),
            ("Are two categories related?", "counts in a table", "chisq.test(table)"),
            ("Do two numbers move together?", "two numeric columns", "cor.test(x, y)")]
    for i, (q, d, fn) in enumerate(rows):
        y = 76 + i * 42
        b += box(30, y, 290, 34, NAVY_BG, NAVY, 6) + t(175, y + 22, q, 12, NAVY, 700)
        b += t(340, y + 22, d, 11.5, MUTED, 400, "start") + box(510, y, 220, 34, GOLD_BG, GOLD, 6) + t(620, y + 22, fn, 12, NAVY, 700, mono=True)
    b += t(380, 302, "report the effect size and confidence interval, not just the p-value", 11.5, RED, 700)
    return svg(W, H, b, "Choosing between one-sample t-test, Welch t-test, ANOVA, chi-squared and correlation tests")


# 17. descriptive stats
def descriptive_stats():
    W, H = 760, 270
    b = heading(W, "Centre, spread and shape", "three questions to answer before any model")
    cols = [("Centre", "mean() — pulled by outliers\nmedian() — robust\nmode — via table()", NAVY_BG, NAVY),
            ("Spread", "sd() · var()\nIQR() · range()\ncv = sd / mean × 100", GOLD_BG, GOLD),
            ("Shape", "quantile() / summary()\nskewness() > 0 → right tail\nkurtosis() > 3 → heavy tails", TEAL_BG, TEAL)]
    for i, (n, d, f, s) in enumerate(cols):
        x = 30 + i * 240
        b += box(x, 84, 220, 140, f, s, 12) + t(x + 110, 114, n, 15, NAVY, 800) + lines(x + 110, 146, d, 12, NAVY, 500, 22)
    b += t(380, 254, "group_by() |> summarise(...) gives the same table for every group at once", 12, NAVY, 700)
    return svg(W, H, b, "Descriptive statistics for centre, spread and shape")


# 18. R Markdown anatomy
def rmd_anatomy():
    W, H = 760, 320
    b = heading(W, "One .Rmd file → a finished report", "text, code and results stay in sync because they are the same file")
    parts = [("YAML header", "title · output: html_document\nparams: batch: \"A\"", GOLD_BG, GOLD),
             ("Markdown text", "## Introduction\n**bold**, lists, links", NAVY_BG, NAVY),
             ("Code chunk", "```{r, echo=FALSE}\nggplot(...)\n```", TEAL_BG, TEAL),
             ("Inline code", "mean was `r round(m, 1)`", NAVY_BG, NAVY)]
    for i, (n, d, f, s) in enumerate(parts):
        y = 74 + i * 58
        b += box(30, y, 330, 50, f, s, 8) + t(42, y + 20, n, 12.5, NAVY, 800, "start") + lines(200, y + 20, d, 10.5, NAVY, 600, 14, "start")
    b += line(362, 190, 420, 190) + box(422, 150, 120, 80, NAVY_BG, NAVY, 10) + lines(482, 182, "knit /\nrender()", 13, NAVY, 800, 18)
    for i, fmt in enumerate(["HTML", "Word", "PDF (LaTeX)", "slides"]):
        b += line(544, 190, 600, 110 + i * 54) + pill(602, 94 + i * 54, 130, 32, fmt, GOLD_BG if i == 0 else "white", GOLD if i == 0 else GRID, 12)
    return svg(W, H, b, "An R Markdown file with YAML, text, chunks and inline code renders to HTML, Word, PDF or slides")


# 19. Shiny reactive graph
def shiny_reactive():
    W, H = 760, 280
    b = heading(W, "Shiny's reactive graph", "change an input and only the outputs that depend on it re-run")
    ins = [("input$n", 90), ("input$mean", 140), ("input$sd", 190), ("input$show_mean", 240)]
    for n, y in ins:
        b += pill(30, y - 16, 150, 32, n, NAVY_BG, NAVY, 11.5, mono=True)
    b += box(300, 110, 150, 60, GOLD_BG, GOLD, 10) + t(375, 136, "scores()", 13, NAVY, 800, mono=True) + t(375, 156, "reactive({ rnorm(...) })", 9.5, MUTED, 400, mono=True)
    for y in (90, 140, 190):
        b += line(182, y, 298, 140)
    outs = [("output$histogram", 100), ("output$summary_text", 160), ("output$percentiles", 220)]
    for n, y in outs:
        b += line(452, 140, 548, y) + pill(550, y - 16, 180, 32, n, TEAL_BG, TEAL, 11.5, mono=True)
    b += path("M182,240 C380,270 450,120 548,104", NAVY, 1.4, True)
    b += t(380, 272, "inputs (sidebar) → reactive expressions (cached) → render*() outputs (main panel)", 11.5, NAVY, 700)
    return svg(W, H, b, "Shiny inputs feed a reactive expression, which feeds the histogram, text and table outputs")


# 20. tidymodels workflow
def tidymodels_flow():
    W, H = 760, 250
    b = heading(W, "A tidymodels workflow", "the same steps as scikit-learn's pipeline, in tidyverse style")
    b += flow([("rsample", "initial_split()\nvfold_cv()"), ("recipes", "step_dummy()\nstep_normalize()"), ("parsnip", "rand_forest() |>\nset_engine()"),
               ("workflows", "workflow() + fit()"), ("yardstick", "metrics(truth,\nestimate)")], 92, 24, 128, 18, 86, hi=(3,))
    b += t(380, 216, "tune::tune_grid() searches hyper-parameters over the cross-validation folds", 12, NAVY, 700)
    return svg(W, H, b, "tidymodels packages in order: rsample, recipes, parsnip, workflows, yardstick")


DIAGRAMS = {
    "rstudio-panes": rstudio_panes, "vector-indexing": vector_indexing, "type-coercion": type_coercion, "apply-family": apply_family,
    "stringr-toolkit": stringr_toolkit, "matrix-fill": matrix_fill, "list-access": list_access, "dataframe-anatomy": dataframe_anatomy,
    "file-formats": file_formats, "data-audit": data_audit, "pipe-flow": pipe_flow, "dplyr-verbs": dplyr_verbs,
    "split-apply-combine": split_apply_combine, "pivot": pivot_diagram, "joins": joins, "test-choice": test_choice,
    "descriptive-stats": descriptive_stats, "rmd-anatomy": rmd_anatomy, "shiny-reactive": shiny_reactive, "tidymodels-flow": tidymodels_flow,
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print(f"{len(DIAGRAMS)} diagrams → {OUT}")
