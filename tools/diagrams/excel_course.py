"""Teaching diagrams for the Excel portal course → assets/lessons/excel/diagrams/*.svg

    python tools/diagrams/excel_course.py
(Pictures of real Excel output are made separately by tools/diagrams/excel_renders.py.)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, INK, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)
from powerbi_course import mini_table, pill  # noqa: E402
from aws_course import card  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "excel" / "diagrams"
GRID = "#C9CED4"


def cellgrid(x, y, rows, cols, cw=58, rh=26, fills=None, texts=None, head=True):
    o = ""
    for r in range(rows):
        for c in range(cols):
            f = (fills or {}).get((r, c), NAVY_BG if head and (r == 0 or c == 0) else "#fff")
            o += box(x + c * cw, y + r * rh, cw, rh, f, GRID, 0, 1)
            txt = (texts or {}).get((r, c))
            if txt:
                o += t(x + c * cw + cw / 2, y + r * rh + 17, txt, 11, INK, 600 if (r == 0 or c == 0) and head else 400, mono=True)
    return o


# ── 1. relative / absolute / mixed ─────────────────────────────────────────────────────────────────────
def references():
    W, H = 780, 330
    b = heading(W, "Copying a formula: $ decides what stays put", "The same formula copied one row down and one column right")
    rows = [("=A1", "=A2", "=B1", "relative — both move", "#fff", GRID),
            ("=$A$1", "=$A$1", "=$A$1", "absolute — nothing moves", GOLD_BG, GOLD),
            ("=$A1", "=$A2", "=$A1", "column locked, row moves", TEAL_BG, TEAL),
            ("=A$1", "=A$1", "=B$1", "row locked, column moves", TEAL_BG, TEAL)]
    b += t(150, 92, "typed in C3", 12, NAVY, 700) + t(320, 92, "copied down → C4", 12, NAVY, 700) + t(490, 92, "copied right → D3", 12, NAVY, 700)
    for i, (a, d, r, note, bg, c) in enumerate(rows):
        y = 104 + i * 46
        for x, txt in ((90, a), (260, d), (430, r)):
            b += box(x, y, 120, 34, bg, c, 6) + t(x + 60, y + 22, txt, 14, NAVY, 700, mono=True)
        b += t(570, y + 22, note, 12, INK, anchor="start")
    b += t(W / 2, 310, "Press F4 on a reference to cycle: A1 → $A$1 → A$1 → $A1. Multiplication table: =B$1*$A2 copied everywhere.", 12, NAVY, 600)
    return svg(W, H, b, "Relative, absolute and mixed references and how each changes when a formula is copied down and across")


# ── 2. three lookups ───────────────────────────────────────────────────────────────────────────────────
def lookups():
    W, H = 780, 360
    b = heading(W, "Three ways to look up a price", "Find code P-103 in the Products sheet and return its Unit Price (₹16,500)")
    b += mini_table(20, 80, ["Code", "Product Name", "Category", "Unit Price"],
                    [["P-101", "Laptop", "Technology", "58,000"], ["P-102", "Smartphone", "Technology", "21,000"],
                     ["P-103", "Monitor", "Technology", "16,500"], ["P-104", "Headset", "Technology", "9,500"]],
                    [70, 100, 96, 84], [["#fff"] * 4, ["#fff"] * 4, [GOLD_BG, "#fff", "#fff", TEAL_BG], ["#fff"] * 4])
    b += t(20, 214, "A", 11, MUTED) + t(90, 214, "B", 11, MUTED) + t(190, 214, "C", 11, MUTED) + t(286, 214, "D (col 4)", 11, MUTED, anchor="start")
    rows = [("VLOOKUP", '=VLOOKUP("P-103", A2:D13, 4, FALSE)', "key in 1st column · counts columns", NAVY_BG, NAVY),
            ("INDEX / MATCH", '=INDEX(D2:D13, MATCH("P-103", A2:A13, 0))', "any direction · insert-safe", TEAL_BG, TEAL),
            ("XLOOKUP (365/2021)", '=XLOOKUP("P-103", A2:A13, D2:D13, "Not found")', "exact match by default", GOLD_BG, GOLD)]
    for i, (n, f, note, bg, c) in enumerate(rows):
        y = 232 + i * 40
        b += box(20, y, 150, 32, bg, c, 6) + t(95, y + 21, n, 12, NAVY, 800)
        b += t(184, y + 21, f, 12, INK, anchor="start", mono=True)
        b += t(600, y + 21, note, 11, MUTED, anchor="start")
    b += box(440, 86, 320, 120, "#fff", GRID, 8)
    b += t(456, 110, "VLOOKUP(…, TRUE) or no 4th argument", 12, RED, 700, anchor="start")
    b += t(456, 130, "= approximate match: on an unsorted list", 11.5, INK, anchor="start")
    b += t(456, 148, "it returns a wrong row without any error.", 11.5, INK, anchor="start")
    b += t(456, 176, "IFERROR(…, 0) or XLOOKUP's 4th argument", 12, TEAL, 700, anchor="start")
    b += t(456, 194, "handle codes that are missing (P-999).", 11.5, INK, anchor="start")
    return svg(W, H, b, "A product table with the same lookup written as VLOOKUP, INDEX MATCH and XLOOKUP")


# ── 3. SUMIFS ──────────────────────────────────────────────────────────────────────────────────────────
def sumifs():
    W, H = 780, 320
    b = heading(W, "SUMIFS: add up only the rows that pass every condition",
                '=SUMIFS(Revenue, Region, "North", Category, "Technology")   — sum_range comes first')
    data = [["North", "Technology", "58,000"], ["South", "Technology", "21,000"], ["North", "Office Supplies", "1,450"],
            ["North", "Technology", "16,500"], ["East", "Furniture", "14,500"], ["North", "Technology", "9,500"]]
    ok = [0, 3, 5]
    fills = [[TEAL_BG] * 3 if i in ok else ["#fff"] * 3 for i in range(len(data))]
    b += mini_table(40, 84, ["Region", "Category", "Revenue"], data, [90, 130, 90], fills)
    for i in range(len(data)):
        y = 84 + 22 * (i + 1) + 15
        mark, col = ("✓ ✓", TEAL) if i in ok else (("✓ ✗", RED) if data[i][0] == "North" else ("✗", RED))
        b += t(372, y, mark, 12, col, 700)
    b += line(400, 160, 470, 160)
    b += card(474, 120, 260, 80, "84,000", "58,000 + 16,500 + 9,500\nonly rows meeting both conditions", GOLD_BG, GOLD, 16)
    b += t(W / 2, 270, "Conditions are AND-ed. Criteria can compare: \">50000\", \"<>East\", \">=\"&E1 (join an operator to a cell with &).", 12, NAVY, 600)
    b += t(W / 2, 292, "On the practice workbook: =SUMIFS(SalesData[Revenue], SalesData[Region], \"North\", SalesData[Category], \"Technology\") = 37,48,900", 11.5, MUTED)
    return svg(W, H, b, "Six rows checked against two conditions; the three rows meeting both are summed to 84,000")


# ── 4. dynamic array spill ─────────────────────────────────────────────────────────────────────────────
def spill():
    W, H = 780, 300
    b = heading(W, "Dynamic arrays (Excel 365 / 2021): one formula, many cells", "=SORT(UNIQUE(SalesData[Region]))  typed once in F2 — the results spill down")
    b += cellgrid(60, 90, 6, 3, 90, 28, fills={(1, 1): GOLD_BG, (2, 1): TEAL_BG, (3, 1): TEAL_BG, (4, 1): TEAL_BG},
                  texts={(0, 0): "", (0, 1): "F", (0, 2): "G", (1, 0): "2", (2, 0): "3", (3, 0): "4", (4, 0): "5", (5, 0): "6",
                         (1, 1): "East", (2, 1): "North", (3, 1): "South", (4, 1): "West"})
    b += f'<rect x="150" y="118" width="90" height="112" fill="none" stroke="{TEAL}" stroke-width="2.2" stroke-dasharray="6 4"/>'
    b += t(196, 254, "spill range F2#", 12, TEAL, 700)
    b += line(244, 132, 300, 132, GOLD, 1.6, gold=True) + t(306, 136, "the formula lives only in F2", 12, GOLD, 700, anchor="start")
    b += box(470, 100, 280, 120, "#fff", RED, 8)
    b += t(486, 124, "#SPILL!", 14, RED, 800, anchor="start")
    b += t(486, 148, "a value already sits in the cells the result", 11.5, INK, anchor="start")
    b += t(486, 166, "needs — clear them and the error goes.", 11.5, INK, anchor="start")
    b += t(486, 196, "Refer to the whole result with F2#,", 11.5, INK, anchor="start") + t(486, 212, "e.g. =COUNTA(F2#) → 4", 11.5, INK, anchor="start", mono=True)
    return svg(W, H, b, "A SORT UNIQUE formula in F2 spilling four region names down to F5, with an explanation of the SPILL error")


# ── 5. PivotTable areas ────────────────────────────────────────────────────────────────────────────────
def pivot_areas():
    W, H = 780, 330
    b = heading(W, "A PivotTable is four boxes in the field list", "Drag fields into them — Excel builds the summary table, no formulas needed")
    areas = [("Filters", "Product", 40, 84, NAVY_BG, NAVY), ("Columns", "Date (Months)", 210, 84, NAVY_BG, NAVY),
             ("Rows", "Region", 40, 170, TEAL_BG, TEAL), ("Values", "Sum of Revenue", 210, 170, GOLD_BG, GOLD)]
    for n, f, x, y, bg, c in areas:
        b += box(x, y, 150, 70, bg, c, 8) + t(x + 10, y + 20, n, 12, NAVY, 800, anchor="start")
        b += box(x + 10, y + 32, 130, 26, "#fff", c, 13) + t(x + 75, y + 50, f, 11.5, INK, 600)
    b += line(372, 170, 418, 170)
    b += mini_table(424, 96, ["", "Jan", "Feb", "…", "Total"],
                    [["East", "92,690", "62,670", "…", "29,59,400"], ["North", "5,27,580", "3,88,600", "…", "52,94,070"],
                     ["South", "5,67,910", "4,82,070", "…", "68,78,500"], ["West", "2,14,740", "2,41,990", "…", "43,95,600"],
                     ["Total", "14,02,920", "11,75,330", "…", "1,95,27,570"]],
                    [56, 66, 66, 26, 84], [["#fff"] * 5] * 4 + [[NAVY_BG] * 5])
    b += t(W / 2, 296, "Base it on an Excel table, then Refresh (Alt+F5) after the data changes — PivotTables do not update by themselves.", 12, NAVY, 600)
    return svg(W, H, b, "The four PivotTable areas Filters, Columns, Rows and Values, and the region by month table they produce")


# ── 6. dates are numbers ───────────────────────────────────────────────────────────────────────────────
def date_serial():
    W, H = 780, 280
    b = heading(W, "A date is a number with a date format", "Excel counts days from 1 January 1900 = 1; the time of day is the decimal part")
    items = [("1", "01-Jan-1900"), ("45,658", "01-Jan-2025"), ("46,355", "29-Nov-2026"), ("46,355.5", "29-Nov-2026 12:00")]
    for i, (n, d) in enumerate(items):
        x = 40 + i * 182
        b += box(x, 90, 160, 44, NAVY_BG, NAVY, 8) + t(x + 80, 118, n, 15, NAVY, 800, mono=True)
        b += line(x + 80, 136, x + 80, 156)
        b += box(x, 160, 160, 44, TEAL_BG, TEAL, 8) + t(x + 80, 188, d, 13, NAVY, 700)
    b += t(30, 116, "value", 11, MUTED, anchor="end") if False else ""
    b += t(W / 2, 236, "So =B2-A2 gives days between dates, =A2+30 adds 30 days, and EDATE / EOMONTH handle months.", 12, NAVY, 600)
    b += t(W / 2, 258, "Dates typed as text (left-aligned) cannot do any of this — convert them first.", 12, RED, 600)
    return svg(W, H, b, "Serial numbers 1, 45658, 46355 and 46355.5 shown above the dates and time they represent")


# ── 7. table structured references ─────────────────────────────────────────────────────────────────────
def table_refs():
    W, H = 780, 300
    b = heading(W, "An Excel table gives every column a name", "Table SalesData — formulas read like sentences and grow with the data")
    b += mini_table(40, 86, ["OrderID", "Region", "Revenue", "COGS", "Margin"],
                    [["ORD-10039", "South", "21,000", "17,640", "3,360"], ["ORD-10052", "North", "1,040", "645", "395"],
                     ["ORD-10067", "North", "9,500", "6,650", "2,850"], ["… 1,350 rows", "", "", "", ""]],
                    [96, 70, 76, 70, 70], [["#fff", "#fff", TEAL_BG, "#fff", GOLD_BG]] * 3 + [["#fff"] * 5])
    notes = [("SalesData[Revenue]", "the whole Revenue column (data rows)", TEAL),
             ("[@Revenue]-[@COGS]", "this row's values — typed once, fills every row", GOLD),
             ("SalesData[#Headers]", "the header row", NAVY),
             ("=SUM(SalesData[Revenue])", "always includes rows added later", NAVY)]
    for i, (code, note, c) in enumerate(notes):
        y = 104 + i * 40
        b += t(470, y, code, 12.5, c, 700, anchor="start", mono=True) + t(470, y + 17, note, 11.5, INK, anchor="start")
    b += t(W / 2, 282, "Ctrl+T turns a range into a table; name it on the Table Design tab.", 12, NAVY, 600)
    return svg(W, H, b, "A SalesData table with a calculated Margin column and examples of structured references")


# ── 8. VBA object model ────────────────────────────────────────────────────────────────────────────────
def vba_model():
    W, H = 780, 300
    b = heading(W, "VBA talks to Excel through nested objects", "Application → Workbook → Worksheet → Range — each has properties (.Value) and methods (.Copy)")
    objs = [("Application", "Excel itself", NAVY_BG, NAVY), ("Workbook", "ThisWorkbook", NAVY_BG, NAVY),
            ("Worksheet", 'Sheets("Raw Data")', TEAL_BG, TEAL), ("Range", 'Range("A1") · Cells(i, 1)', GOLD_BG, GOLD)]
    for i, (n, ex, bg, c) in enumerate(objs):
        x, y = 30 + i * 30, 80 + i * 46
        b += box(x, y, 760 - 2 * x - 260, 38, bg, c, 8) + t(x + 14, y + 24, n, 13, NAVY, 800, anchor="start") + t(x + 120, y + 24, ex, 11.5, INK, anchor="start", mono=True)
    b += box(520, 84, 240, 170, "#fff", GRID, 8)
    lines = ['Sheets("Raw Data") _', '  .Range("A2").Value _', '  = Trim(...)', "", "With Range(\"A1:E1\")", "  .Font.Bold = True", "End With"]
    for i, ln in enumerate(lines):
        b += t(534, 108 + i * 20, ln, 11.5, INK, anchor="start", mono=True)
    b += t(W / 2, 284, "The macro recorder writes this code for you — read it to learn the object names, then edit it.", 12, NAVY, 600)
    return svg(W, H, b, "The VBA object hierarchy from Application to Workbook, Worksheet and Range, with a code example")


DIAGRAMS = {"references": references, "lookups": lookups, "sumifs": sumifs, "spill": spill, "pivot-areas": pivot_areas,
            "date-serial": date_serial, "table-refs": table_refs, "vba-model": vba_model}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)
