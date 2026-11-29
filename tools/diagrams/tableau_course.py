"""Teaching diagrams for the Tableau portal course → assets/lessons/tableau/diagrams/*.svg

    python tools/diagrams/tableau_course.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, INK, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)
from powerbi_course import mini_table, pill  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "tableau" / "diagrams"
GRID = "#C9CED4"
BLUE, BLUE_BG = "#3E6FA8", "#E3ECF6"      # Tableau's discrete (blue) pill
GREEN, GREEN_BG = "#3F8A4C", "#E4F1E5"    # Tableau's continuous (green) pill


def tpill(x, y, label, discrete=True, w=None):
    w = w or (len(label) * 7.6 + 26)
    c, bg = (BLUE, BLUE_BG) if discrete else (GREEN, GREEN_BG)
    return box(x, y, w, 26, bg, c, 13, 1.4) + t(x + w / 2, y + 17.5, label, 12, c, 700)


# ── 1. dimensions/measures × discrete/continuous ───────────────────────────────────────────────────────
def pills():
    W, H = 780, 360
    b = heading(W, "Two separate questions about every field", "Dimension or measure? (what it is)   ·   Discrete or continuous? (blue or green — how it is drawn)")
    x0, y0, cw, rh = 170, 92, 300, 112
    b += t(x0 + cw / 2, y0 - 8, "Discrete (blue pill)", 13.5, BLUE, 800) + t(x0 + cw * 1.5, y0 - 8, "Continuous (green pill)", 13.5, GREEN, 800)
    b += t(x0 - 14, y0 + rh / 2 + 5, "Dimension", 14, NAVY, 800, anchor="end") + t(x0 - 14, y0 + rh * 1.5 + 5, "Measure", 14, NAVY, 800, anchor="end")
    cells = [((0, 0), ["Region", "MONTH(Order Date)"], True, "headers: one per member"),
             ((1, 0), ["DAY(Order Date) on a timeline", "Latitude"], False, "an axis: a continuous range"),
             ((0, 1), ["SUM(Sales) as discrete", "a bin of Sales"], True, "headers made from values"),
             ((1, 1), ["SUM(Sales)", "AVG(Discount)"], False, "an axis — the usual measure")]
    for (cx, cy), labels, disc, note in cells:
        x, y = x0 + cx * cw, y0 + cy * rh
        usual = (cx, cy) in ((0, 0), (1, 1))
        b += box(x + 4, y + 4, cw - 8, rh - 8, "#fff" if not usual else (BLUE_BG if disc else GREEN_BG), GRID if not usual else (BLUE if disc else GREEN), 10, 1.2)
        for i, lab in enumerate(labels):
            b += tpill(x + 22, y + 16 + i * 32, lab, disc)
        b += t(x + cw - 20, y + rh - 16, note, 11.5, MUTED, anchor="end", italic=True)
    b += t(W / 2, 340, "The shaded cells are the usual case. Right-click any pill → Discrete / Continuous to switch; a date's choice changes the whole chart.", 12, NAVY, 600)
    return svg(W, H, b, "Grid of dimension and measure against discrete and continuous, with example pills such as Region, SUM(Sales) and date parts")


# ── 2. joins, unions, blends ───────────────────────────────────────────────────────────────────────────
def combine():
    W, H = 780, 330
    b = heading(W, "Three ways to combine data", "Join / relationship: add columns · Union: add rows · Blend: combine two sources in one view")
    b += t(154, 92, "Join on Order ID", 13.5, NAVY, 700)
    b += mini_table(16, 104, ["Order ID", "Sales"], [["CA-101", "261.96"], ["CA-102", "731.94"]], [74, 60])
    b += mini_table(156, 104, ["Order ID", "Returned"], [["CA-102", "Yes"]], [74, 64], [[GOLD_BG] * 2])
    b += line(100, 176, 100, 192)
    b += mini_table(16, 196, ["Order ID", "Sales", "Returned"], [["CA-101", "261.96", "null"], ["CA-102", "731.94", "Yes"]], [74, 60, 64],
                    [["#fff", "#fff", GOLD_BG]] * 2)
    b += t(115, 282, "left join keeps every order", 11.5, MUTED, italic=True)
    b += f'<line x1="304" y1="84" x2="304" y2="300" stroke="{GRID}" stroke-width="1.2"/>'
    b += t(384, 92, "Union", 13.5, NAVY, 700)
    b += mini_table(322, 104, ["Month", "Sales"], [["Jan", "4,200"]], [60, 64])
    b += mini_table(322, 152, ["Month", "Sales"], [["Feb", "3,900"]], [60, 64], [[TEAL_BG] * 2])
    b += line(384, 200, 384, 214)
    b += mini_table(322, 218, ["Month", "Sales"], [["Jan", "4,200"], ["Feb", "3,900"]], [60, 64], [["#fff"] * 2, [TEAL_BG] * 2])
    b += f'<line x1="464" y1="84" x2="464" y2="300" stroke="{GRID}" stroke-width="1.2"/>'
    b += t(622, 92, "Blend on Region", 13.5, NAVY, 700)
    b += pill(484, 104, 130, 46, "", NAVY_BG, NAVY) + t(549, 123, "Superstore", 12.5, NAVY, 700) + t(549, 140, "SUM(Sales)", 11.5, INK, mono=True)
    b += pill(630, 104, 130, 46, "", GOLD_BG, GOLD) + t(695, 123, "targets.csv", 12.5, NAVY, 700) + t(695, 140, "SUM(Target)", 11.5, INK, mono=True)
    b += line(549, 152, 595, 186) + line(695, 152, 649, 186)
    b += mini_table(520, 190, ["Region", "Sales", "Target"], [["East", "678,781", "720,000"], ["West", "725,458", "700,000"]], [64, 68, 70])
    b += t(622, 282, "each source is aggregated first", 11.5, MUTED, italic=True)
    return svg(W, H, b, "A join adds a Returned column to orders, a union stacks January and February rows, a blend shows Superstore sales next to targets from a CSV")


# ── 3. order of operations ─────────────────────────────────────────────────────────────────────────────
def filter_order():
    W, H = 780, 380
    b = heading(W, "Tableau's order of operations: which filter runs first", "Anything higher up is applied before — and therefore affects — everything below it")
    steps = [("Extract filters", "rows kept in the .hyper file", NAVY_BG, NAVY),
             ("Data source filters", "apply to every sheet", NAVY_BG, NAVY),
             ("Context filters (grey pills)", "make a smaller table for what follows", GOLD_BG, GOLD),
             ("Sets, Top N, FIXED LOD", "computed on what context leaves", TEAL_BG, TEAL),
             ("Dimension filters (blue pills)", "", NAVY_BG, NAVY),
             ("INCLUDE / EXCLUDE LOD", "", TEAL_BG, TEAL),
             ("Measure filters (green pills)", "", NAVY_BG, NAVY),
             ("Table calculations, then table calc filters", "e.g. RANK() <= 10, LAST() = 0 — they only hide marks", GOLD_BG, GOLD)]
    for i, (name, note, bg, c) in enumerate(steps):
        y = 74 + i * 36
        b += box(150, y, 330, 28, bg, c, 7) + t(165, y + 19, name, 12.5, NAVY, 700, anchor="start")
        if note:
            b += t(494, y + 19, note, 11.5, MUTED, anchor="start", italic=True)
        if i < len(steps) - 1:
            b += line(315, y + 28, 315, y + 35, NAVY, 1.4)
    b += path("M146 160 C 138 168, 138 188, 146 196", GOLD, 1.8)
    b += t(132, 174, "Top 10 within South?", 11, GOLD, 700, anchor="end") + t(132, 190, "put Region in context", 11, GOLD, 700, anchor="end")
    return svg(W, H, b, "Order of operations: extract, data source and context filters, then sets, Top N and FIXED, then dimension filters, INCLUDE/EXCLUDE, measure filters and table calculations")


# ── 4. box plot anatomy ────────────────────────────────────────────────────────────────────────────────
def box_plot():
    W, H = 780, 300
    b = heading(W, "Reading a box plot", "Half of the values sit inside the box; points beyond the whiskers are possible outliers")
    y, x0, sc = 160, 90, 1.0
    q = {"min": 120, "q1": 260, "med": 330, "q3": 430, "max": 610}
    b += f'<line x1="{q["min"]}" y1="{y}" x2="{q["q1"]}" y2="{y}" stroke="{NAVY}" stroke-width="2"/>'
    b += f'<line x1="{q["q3"]}" y1="{y}" x2="{q["max"]}" y2="{y}" stroke="{NAVY}" stroke-width="2"/>'
    for k in ("min", "max"):
        b += f'<line x1="{q[k]}" y1="{y - 14}" x2="{q[k]}" y2="{y + 14}" stroke="{NAVY}" stroke-width="2"/>'
    b += box(q["q1"], y - 30, q["q3"] - q["q1"], 60, TEAL_BG, TEAL, 4, 2)
    b += f'<line x1="{q["med"]}" y1="{y - 30}" x2="{q["med"]}" y2="{y + 30}" stroke="{GOLD}" stroke-width="3"/>'
    for x in (668, 700):
        b += f'<circle cx="{x}" cy="{y}" r="6" fill="#fff" stroke="{RED}" stroke-width="2"/>'
    labels = [(q["min"], "lower whisker", "lowest value within 1.5×IQR"), (q["q1"], "Q1", "25th percentile"), (q["med"], "median", "50th percentile"),
              (q["q3"], "Q3", "75th percentile"), (q["max"], "upper whisker", "highest value within 1.5×IQR"), (684, "outliers", "beyond the whiskers")]
    for i, (x, a, c) in enumerate(labels):
        yy = 104 if i % 2 else 222
        b += t(x, yy, a, 12.5, RED if a == "outliers" else NAVY, 700) + t(x, yy + 16, c, 11, MUTED)
    b += f'<line x1="{q["q1"]}" y1="254" x2="{q["q3"]}" y2="254" stroke="{TEAL}" stroke-width="1.4" marker-end="url(#a)" marker-start="url(#a)"/>'
    b += t((q["q1"] + q["q3"]) / 2, 274, "IQR = Q3 − Q1", 12, TEAL, 700)
    return svg(W, H, b, "Box plot with whiskers, quartiles Q1 and Q3, the median line and two outlier points beyond the upper whisker")


# ── 5. table calculation addressing / partitioning ─────────────────────────────────────────────────────
def table_calc():
    W, H = 780, 330
    b = heading(W, "Table calculations: addressing moves, partitioning restarts",
                "Running total of SUM(Sales) · Compute Using: Month (address) · restarting every Year (partition)")
    months = ["Jan", "Feb", "Mar", "Apr"]
    data = {"2023": [10, 12, 9, 14], "2024": [11, 13, 12, 15]}
    x0, y0, cw, rh = 170, 96, 112, 40
    for j, m in enumerate(months):
        b += t(x0 + j * cw + cw / 2, y0 - 8, m, 13, NAVY, 700)
    for i, (yr, vals) in enumerate(data.items()):
        y = y0 + i * (rh * 2 + 22)
        b += t(x0 - 14, y + rh + 5, yr, 14, NAVY, 800, anchor="end")
        run = 0
        for j, v in enumerate(vals):
            run += v
            x = x0 + j * cw
            b += box(x + 3, y, cw - 6, rh, "#fff", GRID, 6, 1) + t(x + cw / 2, y + 25, f"{v}", 13, INK, mono=True)
            b += box(x + 3, y + rh + 4, cw - 6, rh - 6, TEAL_BG, TEAL, 6, 1.2) + t(x + cw / 2, y + rh + 25, f"{run}", 13, TEAL, 700, mono=True)
            if j < 3:
                b += line(x + cw - 4, y + rh + 17, x + cw + 4, y + rh + 17, TEAL, 1.4)
        b += t(x0 + 4 * cw + 12, y + 25, "SUM(Sales)", 11.5, MUTED, anchor="start", italic=True)
        b += t(x0 + 4 * cw + 12, y + rh + 22, "running total", 11.5, TEAL, 700, anchor="start")
    b += t(W / 2, 312, "Arrows = addressing (along months). The total starts again for 2024 = partitioning by Year.", 12.5, NAVY, 600)
    return svg(W, H, b, "Two rows for 2023 and 2024 with monthly sales and a running total that moves across months and restarts each year")


# ── 6. LOD levels ──────────────────────────────────────────────────────────────────────────────────────
def lod_levels():
    W, H = 780, 330
    b = heading(W, "Level of detail: the same SUM(Sales) at three levels", "The view shows Region × Category")
    levels = [("{ FIXED [Region] : SUM([Sales]) }", "Region only — ignores Category in the view", 80, NAVY_BG, NAVY),
              ("SUM([Sales])  (the view's level)", "Region × Category", 150, GOLD_BG, GOLD),
              ("{ INCLUDE [Customer ID] : SUM([Sales]) }", "Region × Category × Customer → then aggregated back", 220, TEAL_BG, TEAL)]
    for code, note, y, bg, c in levels:
        b += box(40, y, 420, 50, bg, c, 8) + t(56, y + 22, code, 12.5, NAVY, 700, anchor="start", mono=True) + t(56, y + 40, note, 11.5, INK, anchor="start")
    b += t(610, 92, "coarser", 13, NAVY, 700)
    b += line(610, 270, 610, 104, NAVY, 2)
    b += t(610, 290, "finer", 13, TEAL, 700)
    b += t(640, 130, "EXCLUDE [Category]", 12, NAVY, 700, anchor="start", mono=True) + t(640, 146, "= one step coarser", 11.5, MUTED, anchor="start")
    b += t(W / 2, 312, "LOD results are row-level: combine them with an aggregate — SUM([Sales]) / MIN({ FIXED [Region] : SUM([Sales]) }).", 12, NAVY, 600)
    return svg(W, H, b, "FIXED Region is coarser than the Region by Category view; INCLUDE Customer ID is finer; EXCLUDE removes a dimension from the view's level")


# ── 7. dashboard containers ────────────────────────────────────────────────────────────────────────────
def containers():
    W, H = 780, 340
    b = heading(W, "Dashboard layout: one vertical container, horizontal rows inside", "Tiled objects share the space; floating objects sit on top")
    b += box(40, 70, 560, 250, "#fff", NAVY, 8, 2) + t(48, 86, "Vertical container (root)", 11.5, NAVY, 700, anchor="start")
    b += box(56, 94, 528, 40, GOLD_BG, GOLD, 6) + t(320, 119, "Title text · KPI row (fixed height)", 12.5, NAVY, 700)
    b += box(56, 142, 528, 92, "#fff", TEAL, 6, 1.4, dash=True) + t(64, 156, "Horizontal container", 11, TEAL, 700, anchor="start")
    b += box(66, 162, 300, 64, TEAL_BG, TEAL, 6) + t(216, 199, "Sales trend (60%)", 12.5, NAVY, 700)
    b += box(374, 162, 200, 64, TEAL_BG, TEAL, 6) + t(474, 199, "Sales by region", 12.5, NAVY, 700)
    b += box(56, 242, 528, 70, "#fff", TEAL, 6, 1.4, dash=True) + t(64, 256, "Horizontal container", 11, TEAL, 700, anchor="start")
    b += box(66, 262, 250, 44, TEAL_BG, TEAL, 6) + t(191, 289, "Treemap", 12.5, NAVY, 700)
    b += box(324, 262, 250, 44, TEAL_BG, TEAL, 6) + t(449, 289, "Customer scatter", 12.5, NAVY, 700)
    b += box(470, 116, 110, 34, "#fff", RED, 6, 1.6) + t(525, 138, "floating legend", 11.5, RED, 700)
    b += t(690, 120, "Tiled", 13, TEAL, 800) + t(690, 138, "snaps into the grid,", 11.5, INK) + t(690, 154, "resizes with it", 11.5, INK)
    b += t(690, 210, "Floating", 13, RED, 800) + t(690, 228, "fixed x, y, w, h —", 11.5, INK) + t(690, 244, "Shift + drag", 11.5, INK)
    return svg(W, H, b, "A vertical root container holding a title row and two horizontal containers of charts, with a floating legend on top")


# ── 8. live vs extract ─────────────────────────────────────────────────────────────────────────────────
def live_extract():
    W, H = 780, 300
    b = heading(W, "Live connection or extract?", "Live asks the source on every click · an extract asks a fast local copy, refreshed on a schedule")
    b += pill(40, 90, 150, 56, "", NAVY_BG, NAVY) + t(115, 114, "Dashboard", 13.5, NAVY, 800) + t(115, 132, "a click", 11.5, INK)
    b += pill(40, 190, 150, 56, "", NAVY_BG, NAVY) + t(115, 214, "Dashboard", 13.5, NAVY, 800) + t(115, 232, "a click", 11.5, INK)
    b += line(192, 118, 560, 118, NAVY, 1.8) + t(376, 108, "Live: query sent to the database every time", 12, NAVY, 700)
    b += pill(564, 90, 180, 56, "", "#fff", NAVY) + t(654, 114, "Source database", 13, NAVY, 800) + t(654, 132, "always current", 11.5, INK)
    b += line(192, 218, 330, 218, TEAL, 1.8)
    b += pill(334, 190, 150, 56, "", TEAL_BG, TEAL) + t(409, 214, ".hyper extract", 13, NAVY, 800) + t(409, 232, "fast, columnar", 11.5, INK)
    b += path("M654 148 C 654 190, 560 218, 488 218", GOLD, 1.8, gold=True) + t(668, 190, "scheduled refresh", 11.5, GOLD, 700, anchor="start")
    b += t(W / 2, 282, "Tableau Public always uses extracts. Develop on an extract; go live only when the data must be up to the minute.", 12, NAVY, 600)
    return svg(W, H, b, "A live connection queries the source database on every click; an extract answers from a local hyper file refreshed on a schedule")


DIAGRAMS = {"pills": pills, "combine-data": combine, "order-of-operations": filter_order, "box-plot": box_plot,
            "table-calc": table_calc, "lod-levels": lod_levels, "containers": containers, "live-extract": live_extract}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)
