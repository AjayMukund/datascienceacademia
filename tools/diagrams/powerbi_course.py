"""Teaching diagrams + two real charts for the Power BI portal course → assets/lessons/powerbi/

    python tools/diagrams/powerbi_course.py

Diagrams (SVG) go to assets/lessons/powerbi/diagrams/. The two charts (PNG) are drawn from the practice workbook
assets/data/powerbi/dsa-retail-sales.xlsx (run tools/course_enhancements/powerbi_data.py first), so they show what the
student's own Power BI visual should look like.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, INK, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "lessons" / "powerbi" / "diagrams"
CHARTS = ROOT / "assets" / "lessons" / "powerbi" / "charts"
GRID, RED_BG = "#C9CED4", "#F8E5E3"


def pill(x, y, w, h, label, fill=NAVY_BG, stroke=NAVY, size=14, mono=False, weight=600, color=NAVY):
    return box(x, y, w, h, fill, stroke, 8) + t(x + w / 2, y + h / 2 + size * 0.35, label, size, color, weight, mono=mono)


def entity(x, y, w, name, fields, head=NAVY, key_cols=()):
    h = 28 + 18 * len(fields)
    o = box(x, y, w, h, "#fff", head, 8) + f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="8" fill="{head}"/>'
    o += t(x + w / 2, y + 16.5, name, 13, "#fff", 700, mono=True)
    for i, f in enumerate(fields):
        col = GOLD if f in key_cols else INK
        o += t(x + 10, y + 42 + 18 * i, f, 11.5, col, 700 if f in key_cols else 400, anchor="start", mono=True)
    return o, h


# ── 1. the Power BI workflow ────────────────────────────────────────────────────────────────────────────
def workflow():
    W, H = 780, 290
    b = heading(W, "The Power BI workflow: five steps, two places", "Desktop builds the report · the Service shares and refreshes it")
    steps = [("Get data", ["Excel, CSV", "SQL, Web", "100+ connectors"], NAVY_BG, NAVY),
             ("Power Query", ["clean & shape", "Applied Steps", "M language"], TEAL_BG, TEAL),
             ("Model", ["relationships", "star schema", "DAX measures"], TEAL_BG, TEAL),
             ("Report", ["visuals", "slicers, pages", "bookmarks"], GOLD_BG, GOLD),
             ("Service", ["publish, share", "refresh, RLS", "apps"], NAVY_BG, NAVY)]
    for i, (name, lines, bg, c) in enumerate(steps):
        x = 22 + i * 152
        b += box(x, 104, 128, 118, bg, c, 10) + t(x + 64, 130, name, 15, NAVY, 800)
        for j, ln in enumerate(lines):
            b += t(x + 64, 158 + j * 20, ln, 12.5, INK)
        if i < 4:
            b += line(x + 130, 163, x + 150, 163)
    b += path("M22 92 L22 82 L602 82 L602 92", NAVY, 1.4, arrow=False) + t(312, 76, "Power BI Desktop (free, Windows)", 12.5, NAVY, 700)
    b += path("M630 92 L630 82 L754 82 L754 92", GOLD, 1.4, arrow=False) + t(692, 76, "app.powerbi.com", 12.5, GOLD, 700)
    b += t(W / 2, 258, "Fix data problems as early as possible: a clean Power Query step beats a clever DAX workaround.", 12.5, NAVY, 600)
    return svg(W, H, b, "Power BI workflow: get data, Power Query, model, report in Desktop, then publish to the Service")


# ── 2. applied steps ───────────────────────────────────────────────────────────────────────────────────
def applied_steps():
    W, H = 780, 340
    b = heading(W, "Applied Steps: each step is one M expression that uses the step before it",
                "Click a step to see the data at that point · the last step is what loads into the model")
    steps = [("Source", 'Csv.Document(File.Contents("transactions.csv"))'),
             ("Promoted Headers", "Table.PromoteHeaders(Source)"),
             ("Changed Type", 'Table.TransformColumnTypes(#"Promoted Headers", …)'),
             ("Filtered Rows", 'Table.SelectRows(#"Changed Type", each [Status] = "Completed")'),
             ("Removed Duplicates", 'Table.Distinct(#"Filtered Rows", {"OrderID"})')]
    for i, (name, m) in enumerate(steps):
        y = 82 + i * 46
        last = i == len(steps) - 1
        b += pill(30, y, 170, 32, name, GOLD_BG if last else TEAL_BG, GOLD if last else TEAL, 13)
        b += t(222, y + 21, m, 12, INK, anchor="start", mono=True)
        if i:
            b += path(f"M30 {y - 30} C 8 {y - 22}, 8 {y + 8}, 28 {y + 16}", TEAL, 1.4)
    b += t(W / 2, 322, "Delete or edit an early step and every later step reruns on the new result — rename steps so the list reads like a recipe.", 12, NAVY, 600)
    return svg(W, H, b, "Five Power Query applied steps, each M expression referring to the previous step")


# ── 3. merge vs append ─────────────────────────────────────────────────────────────────────────────────
def mini_table(x, y, cols, rows, widths, fills=None, rh=22):
    o = ""
    cx = x
    for c, w in zip(cols, widths):
        o += box(cx, y, w, rh, NAVY_BG, NAVY, 0, 1) + t(cx + 6, y + 15, c, 11, NAVY, 700, anchor="start", mono=True)
        cx += w
    for r, row in enumerate(rows):
        cx = x
        for k, (v, w) in enumerate(zip(row, widths)):
            f = (fills[r][k] if fills else "#fff")
            o += box(cx, y + rh * (r + 1), w, rh, f, GRID, 0, 1) + t(cx + 6, y + rh * (r + 1) + 15, v, 11, INK, anchor="start", mono=True)
            cx += w
    return o


def merge_append():
    W, H = 780, 330
    b = heading(W, "Merge adds columns · Append adds rows", "Merge = a SQL JOIN on a key · Append = UNION ALL of tables with the same columns")
    b += t(195, 92, "Merge Queries (Left Outer on ProductID)", 13.5, NAVY, 700)
    b += mini_table(20, 104, ["ProductID", "Amount"], [["P101", "58,000"], ["P107", "1,800"], ["P101", "116,000"]], [76, 70])
    b += mini_table(196, 104, ["ProductID", "Category"], [["P101", "Technology"], ["P107", "Technology"]], [76, 88], [[GOLD_BG] * 2] * 2)
    b += line(110, 200, 110, 222)
    T, G = "#fff", GOLD_BG
    b += mini_table(20, 226, ["ProductID", "Amount", "Category"], [["P101", "58,000", "Technology"], ["P107", "1,800", "Technology"], ["P101", "116,000", "Technology"]],
                    [76, 70, 88], [[T, T, G]] * 3)
    b += t(330, 268, "same rows,", 12, MUTED, italic=True) + t(330, 285, "one more column", 12, MUTED, italic=True)
    b += f'<line x1="400" y1="84" x2="400" y2="316" stroke="{GRID}" stroke-width="1.2"/>'
    b += t(590, 92, "Append Queries", 13.5, NAVY, 700)
    b += mini_table(430, 104, ["Date", "Amount"], [["2025-01-02", "4,200"], ["2025-01-02", "900"]], [96, 70])
    b += mini_table(600, 104, ["Date", "Amount"], [["2025-02-01", "21,000"], ["2025-02-03", "1,450"]], [96, 70], [[TEAL_BG] * 2] * 2)
    b += line(515, 178, 515, 196)
    b += mini_table(430, 200, ["Date", "Amount"], [["2025-01-02", "4,200"], ["2025-01-02", "900"], ["2025-02-01", "21,000"], ["2025-02-03", "1,450"]],
                    [96, 70], [[T, T], [T, T], [TEAL_BG] * 2, [TEAL_BG] * 2])
    b += t(690, 260, "same columns,", 12, MUTED, italic=True) + t(690, 277, "more rows", 12, MUTED, italic=True)
    return svg(W, H, b, "Merge joins Products onto Sales by ProductID adding a Category column; Append stacks January and February rows")


# ── 4. star schema ─────────────────────────────────────────────────────────────────────────────────────
def star_schema():
    W, H = 780, 420
    b = heading(W, "A star schema: one fact table in the middle, dimension tables around it",
                "Each line is many-to-one (* → 1) · filters flow from the 1 side to the * side, as the arrows show")
    fx, fy, fw = 300, 150, 180
    fact, fh = entity(fx, fy, fw, "Sales  (fact)", ["OrderID", "OrderDate", "CustomerID", "ProductID", "Quantity", "Amount", "Cost"], GOLD,
                      ("OrderDate", "CustomerID", "ProductID"))
    dims = [("Products", ["ProductID", "ProductName", "Category"], 40, 84, "ProductID", (fx, fy + 42)),
            ("Customers", ["CustomerID", "CustomerName", "City, State", "Region"], 560, 84, "CustomerID", (fx + fw, fy + 60)),
            ("DateTable", ["Date", "Year", "Month", "Quarter"], 40, 270, "Date", (fx, fy + 96)),
            ("Targets", ["MonthStart", "Region", "Target"], 560, 290, "MonthStart", None)]
    for name, fields, x, y, key, anchor in dims:
        o, h = entity(x, y, 180, name, fields, NAVY, (key,))
        b += o
        if anchor:
            ex = x + 180 if x < fx else x
            ey = y + 42
            ax, ay = anchor
            b += line(ex, ey, ax + (-4 if ax == fx else 4), ay, TEAL, 2)
            b += t(ex + (10 if x < fx else -10), ey - 6, "1", 13, TEAL, 800)
            b += t(ax + (-14 if ax == fx else 14), ay - 6, "*", 16, TEAL, 800)
    b += fact
    b += line(222, 330, 556, 340, TEAL, 1.6, dash=True)
    b += t(390, 356, "DateTable also filters Targets (Date → MonthStart)", 11.5, MUTED, italic=True)
    b += t(W / 2, 402, "Facts are long and narrow (keys + numbers). Dimensions are short and wide (descriptions to slice by).", 12.5, NAVY, 600)
    return svg(W, H, b, "Star schema with the Sales fact table linked many-to-one to Products, Customers and DateTable, and Targets linked to DateTable")


# ── 5. filter direction ────────────────────────────────────────────────────────────────────────────────
def filter_direction():
    W, H = 780, 300
    b = heading(W, "Single-direction relationships: filters flow downhill, from 1 to *",
                "A slicer on Products[Category] filters Sales — but does not reach Customers")
    b += pill(40, 120, 170, 60, "", GOLD_BG, GOLD) + t(125, 144, "Products", 15, NAVY, 800) + t(125, 166, "slicer: Technology", 12, INK)
    b += pill(305, 120, 170, 60, "", TEAL_BG, TEAL) + t(390, 144, "Sales", 15, NAVY, 800) + t(390, 166, "only Technology rows", 12, INK)
    b += pill(570, 120, 170, 60, "", NAVY_BG, NAVY) + t(655, 144, "Customers", 15, NAVY, 800) + t(655, 166, "all 260 still shown", 12, INK)
    b += line(212, 150, 302, 150, TEAL, 2.4) + t(257, 140, "1 → *", 12, TEAL, 700)
    b += line(568, 150, 478, 150, NAVY, 1.6) + t(523, 140, "* ← 1", 12, NAVY, 700)
    b += f'<line x1="478" y1="196" x2="568" y2="196" stroke="{RED}" stroke-width="2" stroke-dasharray="5 4"/>' + t(523, 214, "✗ no filter back up", 12, RED, 700)
    b += t(W / 2, 252, "Need \"customers who bought Technology\"? Use a measure (it counts through Sales) — e.g. DISTINCTCOUNT(Sales[CustomerID]) —", 12, NAVY, 600)
    b += t(W / 2, 272, "rather than switching the relationship to Both directions, which slows the model and can make filters ambiguous.", 12, NAVY, 600)
    return svg(W, H, b, "A Category slicer on Products filters Sales through a one-to-many relationship but not Customers on the other side")


# ── 6. calculated column vs measure ────────────────────────────────────────────────────────────────────
def column_vs_measure():
    W, H = 780, 330
    b = heading(W, "Calculated column vs measure: when it is calculated decides what it can do")
    b += box(24, 70, 356, 236, TEAL_BG, TEAL, 12) + t(202, 98, "Calculated column", 16, NAVY, 800)
    b += t(202, 122, "Profit = Sales[Amount] - Sales[Cost]", 12, INK, mono=True)
    rows = [("58,000", "47,500", "10,500"), ("1,800", "1,250", "550"), ("116,000", "95,000", "21,000")]
    b += mini_table(70, 138, ["Amount", "Cost", "Profit"], rows, [90, 90, 82], [["#fff", "#fff", GOLD_BG]] * 3)
    for i, s in enumerate(["• computed once per row, at refresh", "• stored in the model (uses memory)", "• can go on an axis, legend or slicer",
                           "• slicers never change it"]):
        b += t(44, 248 + i * 15, s, 12, INK, anchor="start")
    b += box(400, 70, 356, 236, GOLD_BG, GOLD, 12) + t(578, 98, "Measure", 16, NAVY, 800)
    b += t(578, 122, "Total Profit = SUM(Sales[Profit])", 12, INK, mono=True)
    for i, (ctx, v) in enumerate([("whole report", "20.2M"), ("Region = South", "9.0M"), ("South, 2025", "3.5M")]):
        y = 140 + i * 30
        b += pill(430, y, 150, 24, ctx, "#fff", GRID, 11.5) + line(584, y + 12, 616, y + 12, GOLD, 1.6) + pill(620, y, 100, 24, v, "#fff", GOLD, 12, True)
    for i, s in enumerate(["• computed when a visual asks, per cell", "• not stored — no memory at rest", "• answers change with every filter",
                           "• goes in Values, never on an axis"]):
        b += t(420, 248 + i * 15, s, 12, INK, anchor="start")
    return svg(W, H, b, "A calculated column stores one value per row at refresh; a measure is recalculated for each filter context")


# ── 7. CALCULATE ────────────────────────────────────────────────────────────────────────────────────────
def calculate_flow():
    W, H = 780, 330
    b = heading(W, "CALCULATE: take the cell's filters, change them, then evaluate",
                'Technology Sales = CALCULATE([Total Sales], Products[Category] = "Technology")')
    b += box(30, 88, 210, 170, NAVY_BG, NAVY, 10) + t(135, 112, "1. filters from the visual", 13.5, NAVY, 800)
    for i, (k, v) in enumerate([("Region", "South"), ("Year", "2025"), ("Category", "Furniture")]):
        b += pill(48, 128 + i * 38, 174, 28, f"{k} = {v}", "#fff", GOLD if k == "Category" else GRID, 12, True)
    b += line(242, 172, 282, 172)
    b += box(286, 88, 210, 170, GOLD_BG, GOLD, 10) + t(391, 112, "2. CALCULATE edits them", 13.5, NAVY, 800)
    for i, (k, v, c) in enumerate([("Region", "South", GRID), ("Year", "2025", GRID), ("Category", "Technology", GOLD)]):
        b += pill(304, 128 + i * 38, 174, 28, f"{k} = {v}", "#fff", c, 12, True)
    b += t(391, 248, "Category replaced, others kept", 11.5, MUTED, italic=True)
    b += line(498, 172, 538, 172)
    b += box(542, 88, 210, 170, TEAL_BG, TEAL, 10) + t(647, 112, "3. evaluate", 13.5, NAVY, 800)
    b += t(647, 160, "[Total Sales] over the", 12.5, INK) + t(647, 180, "South · 2025 · Technology", 12.5, INK, 700) + t(647, 200, "rows of Sales", 12.5, INK)
    b += t(W / 2, 290, "A filter on a column replaces that column's filter. KEEPFILTERS(…) intersects instead, ALL(…) / REMOVEFILTERS(…) removes.", 12, NAVY, 600)
    return svg(W, H, b, "CALCULATE starts from the visual's filters, replaces the Category filter with Technology and keeps Region and Year")


# ── 8. context transition ──────────────────────────────────────────────────────────────────────────────
def context_transition():
    W, H = 780, 330
    b = heading(W, "Context transition: CALCULATE turns the current row into a filter",
                "Customers[Customer Total] = CALCULATE(SUM(Sales[Amount]))")
    b += t(150, 92, "Customers (row context)", 13, NAVY, 700)
    rows = [["C1001", "Apex Traders", "?"], ["C1002", "Priya Sharma", "?"], ["C1003", "Orbit Systems", "?"]]
    b += mini_table(24, 102, ["CustomerID", "Name", "Total"], rows, [86, 110, 56], [[GOLD_BG] * 3 if i == 1 else ["#fff"] * 3 for i in range(3)])
    b += line(280, 146, 330, 146, GOLD, 2, gold=True)
    b += pill(334, 128, 160, 36, "CustomerID = C1002", GOLD_BG, GOLD, 12, True)
    b += t(414, 186, "the row becomes a filter", 11.5, MUTED, italic=True)
    b += line(496, 146, 540, 146, TEAL, 2)
    b += t(640, 92, "Sales (filtered)", 13, NAVY, 700)
    srows = [["SO-50012", "C1002", "4,200"], ["SO-50340", "C1002", "21,000"], ["SO-51877", "C1002", "1,450"]]
    b += mini_table(544, 102, ["OrderID", "CustomerID", "Amount"], srows, [80, 86, 64], [[TEAL_BG] * 3] * 3)
    b += t(640, 214, "SUM = 26,650 → goes in Priya's row", 12, NAVY, 700)
    b += box(24, 236, 732, 70, "#fff", GRID, 8)
    b += t(40, 260, "Without CALCULATE:  SUM(Sales[Amount])  → row context filters nothing → every customer gets the grand total.", 12, RED, 600, anchor="start")
    b += t(40, 284, "A measure reference ([Total Sales]) works like the CALCULATE version — every measure has a hidden CALCULATE.", 12, TEAL, 600, anchor="start")
    return svg(W, H, b, "In a calculated column on Customers, CALCULATE converts the current customer row into a filter on Sales")


# ── 9. time intelligence ───────────────────────────────────────────────────────────────────────────────
def time_intel():
    W, H = 800, 330
    b = heading(W, "Time intelligence: which months each measure adds up, for May 2025",
                "Every function returns a set of dates; CALCULATE evaluates [Total Sales] over them")
    months = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
    x0, cw = 214, 23.5
    b += t(x0 + 6 * cw, 86, "2024", 12.5, NAVY, 700) + t(x0 + 18 * cw + 10, 86, "2025", 12.5, NAVY, 700)
    for k in range(24):
        x = x0 + k * cw + (10 if k >= 12 else 0)
        b += t(x + cw / 2, 102, months[k % 12], 11, MUTED, mono=True)
    rows = [("[Total Sales] (May 2025)", {16}, GOLD), ("TOTALYTD / DATESYTD", set(range(12, 17)), TEAL),
            ("SAMEPERIODLASTYEAR", {4}, NAVY), ("DATEADD(…, -1, MONTH)", {15}, NAVY), ("DATESINPERIOD(…, -3, MONTH)", {14, 15, 16}, TEAL),
            ("PREVIOUSQUARTER", {12, 13, 14}, NAVY)]
    for r, (label, sel, c) in enumerate(rows):
        y = 112 + r * 32
        b += t(x0 - 10, y + 17, label, 11.5, NAVY, 700, anchor="end", mono=True)
        for k in range(24):
            x = x0 + k * cw + (10 if k >= 12 else 0)
            on = k in sel
            b += f'<rect x="{x + 1.5}" y="{y + 3}" width="{cw - 3}" height="20" rx="3" fill="{c if on else "#F1F3F5"}" opacity="{0.9 if on else 1}"/>'
    b += t(W / 2, 318, "All of them need a Date table with every day of every year, related to the fact table and marked as a date table.", 12, NAVY, 600)
    return svg(W, H, b, "For May 2025: year-to-date covers January to May 2025, same period last year is May 2024, previous month April 2025, three-month window March to May")


# ── 10. dynamic RLS ────────────────────────────────────────────────────────────────────────────────────
def rls():
    W, H = 780, 320
    b = heading(W, "Dynamic row-level security: one role, the viewer's email decides the rows",
                "A rule on Customers looks up USERPRINCIPALNAME() in a mapping table of emails and regions")
    b += pill(24, 104, 170, 56, "", NAVY_BG, NAVY) + t(109, 127, "Viewer signs in", 13.5, NAVY, 800) + t(109, 147, "north.manager@…", 11.5, INK, mono=True)
    b += line(196, 132, 226, 132)
    b += t(330, 94, "UserRegionMap", 12.5, NAVY, 700, mono=True)
    b += mini_table(230, 102, ["Email", "Region"], [["south.manager@…", "South"], ["north.manager@…", "North"], ["north.manager@…", "East"]],
                    [132, 62], [["#fff"] * 2, [GOLD_BG] * 2, [GOLD_BG] * 2])
    b += line(428, 146, 458, 146)
    b += pill(462, 118, 132, 56, "", GOLD_BG, GOLD) + t(528, 141, "Customers", 13.5, NAVY, 800) + t(528, 161, "North + East only", 11.5, INK)
    b += line(596, 146, 626, 146, TEAL, 2)
    b += pill(630, 118, 126, 56, "", TEAL_BG, TEAL) + t(693, 141, "Sales", 13.5, NAVY, 800) + t(693, 161, "their rows only", 11.5, INK)
    b += box(24, 214, 732, 76, "#fff", GRID, 8)
    b += t(40, 238, "• Add people (or a security group) to the role in the Service: semantic model → Security.", 12, INK, anchor="start")
    b += t(40, 258, "• Workspace Admins, Members and Contributors see everything — give readers the Viewer role or an App.", 12, INK, anchor="start")
    b += t(40, 278, "• Test in Desktop: Modeling → View as → Other user + the role.", 12, INK, anchor="start")
    return svg(W, H, b, "The viewer's sign-in email is looked up in a mapping table, which limits Customers to their regions and through them Sales")


# ── 11. refresh and gateway ────────────────────────────────────────────────────────────────────────────
def gateway():
    W, H = 780, 330
    b = heading(W, "Scheduled refresh: cloud sources connect directly, on-premises sources need a gateway")
    b += box(270, 72, 240, 70, GOLD_BG, GOLD, 12) + t(390, 100, "Power BI Service", 15, NAVY, 800) + t(390, 122, "semantic model · refresh schedule", 11.5, INK)
    clouds = [("OneDrive / SharePoint", 40), ("Azure SQL, Snowflake…", 600)]
    for name, x in clouds:
        b += pill(x, 88, 160, 40, name, TEAL_BG, TEAL, 12)
    b += line(202, 108, 266, 108, TEAL, 2) + line(598, 108, 514, 108, TEAL, 2)
    b += f'<rect x="150" y="190" width="480" height="116" rx="12" fill="#fff" stroke="{NAVY}" stroke-width="1.6" stroke-dasharray="7 5"/>'
    b += t(390, 210, "company network (behind the firewall)", 12, MUTED, italic=True)
    b += pill(190, 230, 180, 52, "", NAVY_BG, NAVY) + t(280, 252, "On-premises data gateway", 12.5, NAVY, 800) + t(280, 270, "always-on server", 11.5, INK)
    b += pill(420, 230, 180, 52, "", NAVY_BG, NAVY) + t(510, 252, "SQL Server, Oracle,", 12.5, NAVY, 700) + t(510, 270, "files on a shared drive", 11.5, INK)
    b += line(372, 256, 416, 256)
    b += path("M280 228 L280 170 L360 146", NAVY, 2)
    b += t(268, 176, "outbound connection — no inbound ports", 11, MUTED, anchor="end", italic=True)
    b += t(W / 2, 324, "Files on your own C: drive cannot refresh in the Service — move them to OneDrive/SharePoint or install a gateway.", 12, NAVY, 600)
    return svg(W, H, b, "Cloud sources refresh directly from the Power BI Service; on-premises sources refresh through a data gateway inside the network")


DIAGRAMS = {"workflow": workflow, "applied-steps": applied_steps, "merge-append": merge_append, "star-schema": star_schema,
            "filter-direction": filter_direction, "column-vs-measure": column_vs_measure, "calculate": calculate_flow,
            "context-transition": context_transition, "time-intelligence": time_intel, "rls": rls, "gateway": gateway}


# ── charts from the practice data ──────────────────────────────────────────────────────────────────────
def charts():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    from matplotlib.ticker import FuncFormatter, PercentFormatter
    x = ROOT / "assets/data/powerbi/dsa-retail-sales.xlsx"
    s, p, tg = pd.read_excel(x, "Sales"), pd.read_excel(x, "Products"), pd.read_excel(x, "Targets")
    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.edgecolor": "#C9CED4",
                         "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                         "axes.titlecolor": NAVY, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
    CHARTS.mkdir(parents=True, exist_ok=True)
    mfmt = FuncFormatter(lambda v, _: f"{v / 1e6:.0f}M" if v >= 1e6 or v == 0 else f"{v / 1e6:.1f}M")

    # Pareto (Week 4, Lesson 5)
    ps = s.merge(p, on="ProductID").groupby("ProductName").Amount.sum().sort_values(ascending=False)
    cum = ps.cumsum() / ps.sum()
    k80 = int((cum < 0.8).sum()) + 1
    fig, ax = plt.subplots(figsize=(10, 4.8), dpi=110)
    ax.bar(range(len(ps)), ps.values, color=[TEAL if i < k80 else "#B9CFCC" for i in range(len(ps))], width=0.75)
    ax.yaxis.set_major_formatter(mfmt)
    ax.set_xticks(range(len(ps)), ps.index, rotation=70, ha="right", fontsize=7.5)
    ax.set_ylabel("Total Sales (₹)")
    ax2 = ax.twinx()
    ax2.plot(range(len(ps)), cum.values, color=GOLD, lw=2.2, marker="o", ms=3.5)
    ax2.axhline(0.8, color=NAVY, lw=1, ls="--")
    ax2.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax2.set_ylim(0, 1.05)
    ax2.spines["right"].set_visible(True)
    ax2.annotate(f"80% reached at product {k80} of {len(ps)}", (k80 - 1, cum.iloc[k80 - 1]), (k80 + 3, 0.62), color=NAVY, fontsize=9.5,
                 fontweight="bold", arrowprops=dict(arrowstyle="->", color=NAVY))
    ax.set_title("Pareto: Total Sales by product with cumulative % (all years)", loc="left")
    fig.tight_layout()
    fig.savefig(CHARTS / "pareto.png")
    plt.close(fig)

    # Monthly sales vs target (Week 5, Lesson 2 — KPI and line chart)
    s["Month"] = s.OrderDate.dt.to_period("M").dt.to_timestamp()
    ms = s.groupby("Month").Amount.sum()
    mt = tg.groupby("MonthStart").Target.sum()
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=110)
    ax.plot(ms.index, ms.values, color=TEAL, lw=2.2, label="Total Sales")
    ax.plot(mt.index, mt.values, color=GOLD, lw=1.6, ls="--", label="Sales Target")
    ax.yaxis.set_major_formatter(mfmt)
    ax.set_ylim(0, None)
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("Monthly Total Sales vs Sales Target, 2023–2025 (all regions)", loc="left")
    ax.grid(axis="y", color="#E6E9EC")
    fig.tight_layout()
    fig.savefig(CHARTS / "monthly-sales-vs-target.png")
    plt.close(fig)
    import numpy as np
    from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
    c = pd.read_excel(x, "Customers")
    m = s.merge(p, on="ProductID").merge(c[["CustomerID", "State", "Region"]].rename(columns={"Region": "CRegion"}), on="CustomerID")
    m["Year"] = m.OrderDate.dt.year
    m["Profit"] = m.Amount - m.Cost
    CATC = {"Technology": NAVY, "Furniture": GOLD, "Office Supplies": TEAL}
    out = ["pareto.png", "monthly-sales-vs-target.png"]

    def save(fig, name):
        fig.tight_layout()
        fig.savefig(CHARTS / name)
        plt.close(fig)
        out.append(name)

    # Week 1, Lesson 5 — first report: sales by category (all years) with the card value
    cs = m.groupby("Category").Amount.sum().sort_values()
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=110)
    ax.barh(cs.index, cs.values, color=[CATC[k] for k in cs.index])
    for i, v in enumerate(cs.values):
        ax.text(v + 1e6, i, f"{v / 1e6:.2f}M", va="center", fontsize=10, color=INK)
    ax.xaxis.set_major_formatter(mfmt)
    ax.set_title(f"Sales by Category (all years) — the card shows {cs.sum() / 1e6:.2f}M; select 2025 in the slicer → 46.22M", loc="left")
    save(fig, "first-report.png")

    # Week 4, Lesson 2 — 2025 by month: Total Sales vs Sales LY, and Sales YTD
    mo = m.groupby(["Year", m.OrderDate.dt.month]).Amount.sum().unstack(0)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4), dpi=110)
    xs = np.arange(1, 13)
    a1.bar(xs - 0.2, mo[2025], 0.4, color=TEAL, label="Total Sales (2025)")
    a1.bar(xs + 0.2, mo[2024], 0.4, color="#B9CFCC", label="Sales LY (2024)")
    a1.set_xticks(xs, list("JFMAMJJASOND"))
    a1.yaxis.set_major_formatter(mfmt)
    a1.legend(frameon=False, fontsize=9)
    a1.set_title("Total Sales vs Sales LY, by month", loc="left", fontsize=11)
    a2.plot(xs, mo[2025].cumsum(), color=TEAL, lw=2.2, marker="o", ms=3, label="Sales YTD 2025")
    a2.plot(xs, mo[2024].cumsum(), color=GOLD, lw=1.6, ls="--", label="Sales YTD 2024")
    a2.set_xticks(xs, list("JFMAMJJASOND"))
    a2.yaxis.set_major_formatter(mfmt)
    a2.legend(frameon=False, fontsize=9)
    a2.set_title(f"Sales YTD — December = the year total (YoY {(mo[2025].sum() / mo[2024].sum() - 1):+.1%})", loc="left", fontsize=11)
    save(fig, "time-intelligence.png")

    # Week 4, Lesson 3 — product rank (top 12)
    pr = m.groupby("ProductName").Amount.sum().nlargest(12)[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=110)
    ax.barh(pr.index, pr.values, color=TEAL)
    for i, (n, v) in enumerate(pr.items()):
        ax.text(v + 2e5, i, f"#{12 - i}  {v / 1e6:.1f}M", va="center", fontsize=9, color=INK)
    ax.xaxis.set_major_formatter(mfmt)
    ax.set_xlim(0, pr.max() * 1.18)
    ax.set_title("Product Rank = RANKX(ALL(Products[ProductName]), [Total Sales]) — top 12, all years", loc="left")
    save(fig, "product-rank.png")

    # Week 5, Lesson 1 — scatter: average discount vs total profit by sub-category
    sc = m.groupby(["SubCategory", "Category"]).agg(Discount=("Discount", "mean"), Profit=("Profit", "sum"), Sales=("Amount", "sum")).reset_index()
    fig, ax = plt.subplots(figsize=(9, 5), dpi=110)
    for _, r in sc.iterrows():
        ax.scatter(r.Discount, r.Profit, s=r.Sales / 2.5e5, color=CATC[r.Category], alpha=0.75, edgecolor="white")
        ax.annotate(r.SubCategory, (r.Discount, r.Profit), fontsize=8, xytext=(6, 2), textcoords="offset points", color=INK)
    for k, v in CATC.items():
        ax.scatter([], [], color=v, label=k)
    ax.legend(frameon=False, loc="upper right", fontsize=9)
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=1))
    ax.yaxis.set_major_formatter(mfmt)
    ax.set_xlabel("Average of Discount")
    ax.set_ylabel("Total Profit")
    ax.set_title("Discount vs profit by sub-category (bubble size = Total Sales)", loc="left")
    save(fig, "scatter-discount-profit.png")

    # Week 5, Lesson 3 — matrix Region × Category: sales gradient + YoY % for 2025
    def piv(y):
        return m[m.Year == y].pivot_table("Amount", "CRegion", "Category", "sum")
    s25, s24 = piv(2025), piv(2024)
    yoy = s25 / s24 - 1
    fig, ax = plt.subplots(figsize=(9.5, 3.8), dpi=110)
    cm = LinearSegmentedColormap.from_list("w", ["#FFFFFF", TEAL])
    ax.imshow(s25.values, cmap=cm, aspect="auto")
    for (i, j), v in np.ndenumerate(s25.values):
        y = yoy.values[i, j]
        arrow, col = ("▲", "#2E7A72") if y >= 0.05 else (("▼", RED) if y < -0.05 else ("◆", GOLD))
        ax.text(j, i - 0.12, f"{v / 1e6:.2f}M", ha="center", va="center", fontsize=10.5, color="white" if v > s25.values.max() * 0.6 else INK, fontweight="bold")
        ax.text(j, i + 0.22, f"{arrow} {y:+.1%}", ha="center", va="center", fontsize=9.5, color=col if v <= s25.values.max() * 0.6 else "white")
    ax.set_xticks(range(3), s25.columns)
    ax.set_yticks(range(len(s25)), s25.index)
    ax.set_title("2025 matrix: Total Sales (gradient) and YoY % (icons: ▲ ≥ +5%, ◆ within ±5%, ▼ ≤ −5%)", loc="left")
    save(fig, "matrix-formatting.png")

    # Week 3, Lesson 5 — % of grand total by category, all regions vs South only
    tot = m.groupby("Category").Amount.sum()
    so = m[m.CRegion == "South"].groupby("Category").Amount.sum()
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=110)
    yy = np.arange(3)
    ax.barh(yy + 0.2, tot / tot.sum(), 0.4, color=TEAL, label="All regions: % of Grand Total (sums to 100%)")
    ax.barh(yy - 0.2, so / tot.sum(), 0.4, color=GOLD, label=f"South selected, ALL(Sales) denominator (sums to {so.sum() / tot.sum():.1%})")
    ax.set_yticks(yy, tot.index)
    ax.xaxis.set_major_formatter(PercentFormatter(1.0))
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    ax.set_title("% of Grand Total by category — what the Region slicer does to ALL(Sales)", loc="left")
    save(fig, "pct-of-total.png")
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)
    if "--no-charts" not in sys.argv:
        print("charts:", charts())
