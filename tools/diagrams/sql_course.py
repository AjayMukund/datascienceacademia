"""Teaching diagrams for the SQL portal course → assets/lessons/sql/diagrams/*.svg

    python tools/diagrams/sql_course.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, INK, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "sql" / "diagrams"
RED_BG, GRID = "#F8E5E3", "#C9CED4"


def pill(x, y, w, h, label, fill=NAVY_BG, stroke=NAVY, size=14, mono=False, weight=600, color=NAVY):
    return box(x, y, w, h, fill, stroke, 8) + t(x + w / 2, y + h / 2 + size * 0.35, label, size, color, weight, mono=mono)


def table(x, y, title, cols, rows, widths, hl_rows=(), hl_fill=TEAL_BG, hl_stroke=TEAL, rh=24, title_col=NAVY):
    """A small grid table with a title bar."""
    W = sum(widths)
    o = t(x + W / 2, y - 8, title, 12.5, title_col, 700, mono=True)
    o += box(x, y, W, rh, NAVY_BG, NAVY, 3, 1.2)
    cx = x
    for c, w in zip(cols, widths):
        o += t(cx + 8, y + rh * 0.68, c, 11.5, NAVY, 700, anchor="start", mono=True)
        cx += w
    for r, row in enumerate(rows):
        yy = y + rh * (r + 1)
        hl = r in hl_rows
        o += box(x, yy, W, rh, hl_fill if hl else "#fff", hl_stroke if hl else GRID, 0, 1)
        cx = x
        for v, w in zip(row, widths):
            o += t(cx + 8, yy + rh * 0.68, v, 11.5, RED if v == "NULL" else INK, 600 if v == "NULL" else 400, anchor="start", mono=True)
            cx += w
    return o


# ── 1. the course database ───────────────────────────────────────────────────
def er_diagram():
    W, H = 760, 420
    b = heading(W, "The course database: six tables, linked by keys", "PK = primary key (unique id) · FK = foreign key (points to another table's id)")
    ents = {
        "customers": (40, 90, ["id  PK", "name", "email", "city", "join_date"]),
        "orders": (300, 90, ["id  PK", "customer_id  FK", "order_date", "status", "total"]),
        "order_items": (300, 262, ["id  PK", "order_id  FK", "product_id  FK", "quantity", "unit_price"]),
        "products": (560, 262, ["id  PK", "name", "category", "price", "stock"]),
        "departments": (560, 64, ["id  PK", "name", "budget"]),
        "employees": (560, 160, ["…  department_id FK", "manager_id FK → employees"]),
    }
    for name, (x, y, fields) in ents.items():
        w = 180 if name != "employees" else 190
        h = 30 + 17 * len(fields)
        b += box(x, y, w, h, "#fff", NAVY, 8) + f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="8" fill="{NAVY}"/>'
        b += t(x + w / 2, y + 15.5, name, 12.5, "#fff", 700, mono=True)
        for i, f in enumerate(fields):
            col = GOLD if "PK" in f else (TEAL if "FK" in f else INK)
            b += t(x + 10, y + 37 + i * 17, f, 11.5, col, 700 if ("PK" in f or "FK" in f) else 400, anchor="start", mono=True)
    b += line(222, 130, 298, 130, TEAL, 1.6) + t(260, 122, "1 → many", 10.5, MUTED)
    b += line(390, 207, 390, 260, TEAL, 1.6) + t(398, 238, "1 → many", 10.5, MUTED, anchor="start")
    b += line(558, 312, 482, 312, TEAL, 1.6) + t(520, 304, "1 → many", 10.5, MUTED)
    b += line(650, 146, 650, 158, TEAL, 1.6)
    b += t(W / 2, 408, "Follow the FK arrows to JOIN tables: customers → orders → order_items → products.", 12.5, NAVY, 600)
    return svg(W, H, b, "Entity relationship diagram of the six course tables")


# ── 2. logical order of execution ────────────────────────────────────────────
def execution_order():
    W, H = 760, 330
    b = heading(W, "You write SELECT first — the database runs it almost last", "the logical order of a query explains most 'column does not exist' errors")
    steps = [("FROM / JOIN", "pick the tables"), ("WHERE", "filter rows"), ("GROUP BY", "make groups"), ("HAVING", "filter groups"),
             ("SELECT", "compute columns + aliases"), ("ORDER BY", "sort (aliases OK)"), ("LIMIT", "keep the first n")]
    w, gap = 96, 6
    x0 = (W - (7 * w + 6 * gap)) / 2
    for i, (k, d) in enumerate(steps):
        x = x0 + i * (w + gap)
        hl = k == "SELECT"
        b += box(x, 96, w, 70, GOLD_BG if hl else TEAL_BG, GOLD if hl else TEAL, 10)
        b += f'<circle cx="{x + 14}" cy="96" r="11" fill="{NAVY}"/>' + t(x + 14, 100, i + 1, 11, "#fff", 800)
        b += t(x + w / 2, 128, k, 12.5, NAVY, 800, mono=True)
        for j, part in enumerate(d.split(" + ")):
            b += t(x + w / 2, 148 + j * 14, part, 10.5, MUTED)
    b += t(W / 2, 214, "So a column alias made in SELECT (step 5) …", 13, NAVY, 700)
    b += pill(150, 228, 210, 34, "can't be used in WHERE (2)", RED_BG, RED, 12.5)
    b += pill(400, 228, 210, 34, "can be used in ORDER BY (6)", TEAL_BG, TEAL, 12.5)
    b += t(W / 2, 296, "…and aggregates like SUM() can't appear in WHERE — filter them with HAVING.", 13, NAVY, 700)
    return svg(W, H, b, "Logical order of SQL clauses: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT")


# ── 3. GROUP BY ─────────────────────────────────────────────────────────────
def group_by():
    W, H = 760, 330
    b = heading(W, "GROUP BY: split the rows, aggregate each group, one row out per group")
    rows = [("Mumbai", "75000"), ("Delhi", "1299"), ("Mumbai", "18500"), ("Pune", "599"), ("Delhi", "8999"), ("Mumbai", "2499")]
    b += table(40, 82, "orders (+ city)", ["city", "total"], rows, [90, 80])
    groups = {"Delhi": ["1299", "8999"], "Mumbai": ["75000", "18500", "2499"], "Pune": ["599"]}
    cols = {"Delhi": TEAL, "Mumbai": GOLD, "Pune": NAVY}
    y = 70
    for g, vals in groups.items():
        b += box(300, y, 150, 24 + 20 * len(vals), "#fff", cols[g], 8, 1.6)
        b += t(375, y + 17, g, 12.5, cols[g], 800, mono=True)
        for i, v in enumerate(vals):
            b += t(375, y + 37 + i * 20, v, 12, INK, mono=True)
        y += 34 + 20 * len(vals)
    b += line(214, 160, 292, 160) + t(253, 150, "split", 11.5, MUTED)
    b += line(458, 160, 520, 160) + t(489, 150, "SUM", 11.5, MUTED, mono=True)
    b += table(530, 104, "result", ["city", "SUM(total)"], [("Delhi", "10298"), ("Mumbai", "95999"), ("Pune", "599")], [90, 110])
    b += t(W / 2, 318, "SELECT city, SUM(total) FROM … GROUP BY city — every non-aggregated column must be in GROUP BY.", 12, NAVY, 600, mono=True)
    return svg(W, H, b, "GROUP BY splits rows into groups by city and sums each group")


# ── 4. joins ────────────────────────────────────────────────────────────────
def joins():
    W, H = 760, 420
    b = heading(W, "Four joins on the same two tables", "customers (id 1–3) · orders (customer_id 1, 1, 2, 9)")
    cust = [("1", "Arun"), ("2", "Bina"), ("3", "Chetan")]
    orders = [("101", "1"), ("102", "1"), ("103", "2"), ("104", "9")]
    b += table(80, 90, "customers", ["id", "name"], cust, [40, 80], rh=22)
    b += table(300, 90, "orders", ["id", "customer_id"], orders, [50, 100], rh=22)
    b += t(560, 112, "Chetan (3) has no orders.", 12, MUTED, anchor="start")
    b += t(560, 132, "Order 104 points to customer 9,", 12, MUTED, anchor="start") + t(560, 150, "who doesn't exist.", 12, MUTED, anchor="start")
    panels = [("INNER JOIN", [("Arun", "101"), ("Arun", "102"), ("Bina", "103")], "only matches"),
              ("LEFT JOIN", [("Arun", "101"), ("Arun", "102"), ("Bina", "103"), ("Chetan", "NULL")], "all customers"),
              ("RIGHT JOIN", [("Arun", "101"), ("Arun", "102"), ("Bina", "103"), ("NULL", "104")], "all orders"),
              ("FULL JOIN", [("Arun", "101"), ("Arun", "102"), ("Bina", "103"), ("Chetan", "NULL"), ("NULL", "104")], "everything")]
    for i, (name, rows, note) in enumerate(panels):
        x = 26 + i * 184
        b += t(x + 80, 236, name, 13, TEAL, 800, mono=True)
        b += table(x, 250, "", ["name", "order"], rows, [90, 70], rh=22)
        b += t(x + 80, 250 + 22 * (len(rows) + 1) + 18, note, 11.5, MUTED, italic=True)
    return svg(W, H, b, "Inner, left, right and full outer joins of customers and orders, with NULLs where there is no match")


# ── 5. NULL logic ───────────────────────────────────────────────────────────
def null_logic():
    W, H = 760, 300
    b = heading(W, "NULL means 'unknown' — so comparisons with it are unknown too", "WHERE keeps only rows where the condition is TRUE")
    rows = [("email = NULL", "UNKNOWN", RED), ("email <> 'a@b.com'  (email is NULL)", "UNKNOWN", RED), ("NULL + 100", "NULL", RED),
            ("email IS NULL", "TRUE", TEAL), ("COALESCE(email, 'none')", "'none'", TEAL), ("COUNT(email)", "skips NULLs", GOLD)]
    for i, (expr, res, col) in enumerate(rows):
        y = 84 + i * 34
        b += box(80, y, 380, 26, "#fff", GRID, 5, 1) + t(92, y + 18, expr, 12.5, NAVY, 600, anchor="start", mono=True)
        b += line(466, y + 13, 500, y + 13, MUTED, 1.4)
        b += pill(506, y, 170, 26, res, TEAL_BG if col == TEAL else (GOLD_BG if col == GOLD else RED_BG), col, 12, True)
    b += t(W / 2, 294, "Rule of thumb: test with IS NULL / IS NOT NULL, replace with COALESCE.", 12.5, NAVY, 700)
    return svg(W, H, b, "Three-valued logic with NULL: comparisons give unknown, use IS NULL and COALESCE")


# ── 6. window function partitions ───────────────────────────────────────────
def window_partition():
    W, H = 760, 340
    b = heading(W, "Window functions keep every row — and add a value computed over its window",
                "RANK() OVER (PARTITION BY dept ORDER BY salary DESC)")
    rows = [("Arjun Sharma", "Engineering", "95000", "1"), ("Dev Mehta", "Engineering", "92000", "2"), ("Rajan Kumar", "Engineering", "88000", "3"),
            ("Priya Reddy", "Sales", "72000", "1"), ("Bala Subramanian", "Sales", "70000", "2"), ("Esha Patel", "Marketing", "68000", "1")]
    b += table(110, 92, "employees + rank (first six rows)", ["name", "dept", "salary", "rank"], rows, [150, 120, 90, 60], hl_rows=(0, 1, 2), rh=28)
    b += box(110, 120, 420, 84, "none", TEAL, 4, 2.4) + box(110, 204, 420, 56, "none", GOLD, 4, 2.4) + box(110, 260, 420, 28, "none", NAVY, 4, 2.4)
    for y, lab, c in ((162, "partition: Engineering", TEAL), (232, "partition: Sales", GOLD), (274, "partition: Marketing", NAVY)):
        b += t(542, y, lab, 12.5, c, 700, anchor="start")
    b += t(W / 2, 320, "GROUP BY would collapse each department to one row; OVER (PARTITION BY …) keeps every row.", 12.5, NAVY, 600)
    return svg(W, H, b, "Window function ranking salaries within each department partition")


# ── 7. LAG and running totals ───────────────────────────────────────────────
def lag_running():
    W, H = 760, 320
    b = heading(W, "LAG looks back a row; SUM() OVER (ORDER BY …) keeps a running total")
    rows = [("Jan", "162196", "NULL", "162196"), ("Feb", "12097", "162196", "174293"), ("Mar", "35597", "12097", "209890"), ("Apr", "23097", "35597", "232987")]
    b += table(150, 82, "monthly revenue", ["month", "revenue", "LAG(revenue)", "running_total"], rows, [80, 110, 140, 140], rh=30)
    b += t(W / 2, 262, "LAG(revenue) OVER (ORDER BY month) → previous month's value (NULL for the first row)", 12, GOLD, 700, mono=True)
    b += t(W / 2, 286, "SUM(revenue) OVER (ORDER BY month) → everything up to and including this row", 12, TEAL, 700, mono=True)
    return svg(W, H, b, "LAG returns the previous row's revenue and a windowed SUM gives a running total")


# ── 8. CTE pipeline ─────────────────────────────────────────────────────────
def cte_pipeline():
    W, H = 760, 300
    b = heading(W, "A CTE turns one big query into named, readable steps", "WITH step_1 AS (…), step_2 AS (… FROM step_1 …) SELECT … FROM step_2")
    steps = [("orders", "the raw table", NAVY_BG, NAVY), ("monthly", "WITH monthly AS (\n  GROUP BY month)", TEAL_BG, TEAL),
             ("with_growth", "with_growth AS (\n  LAG(…) OVER …)", TEAL_BG, TEAL), ("final SELECT", "SELECT * FROM\n  with_growth", GOLD_BG, GOLD)]
    for i, (name, code, bg, c) in enumerate(steps):
        x = 30 + i * 182
        b += box(x, 96, 160, 110, bg, c, 10) + t(x + 80, 124, name, 14, NAVY, 800, mono=True)
        for j, ln in enumerate(code.split("\n")):
            b += t(x + 14, 154 + j * 18, ln, 11.5, INK, anchor="start", mono=True)
        if i < 3:
            b += line(x + 162, 151, x + 180, 151)
    b += t(W / 2, 250, "Each step reads like a sentence and can be checked on its own (SELECT * FROM monthly).", 12.5, NAVY, 600)
    return svg(W, H, b, "Common table expressions chaining named steps from raw orders to a final result")


# ── 9. B-tree index ─────────────────────────────────────────────────────────
def btree():
    W, H = 760, 330
    b = heading(W, "An index is a sorted tree: a few hops instead of reading every row",
                "WHERE customer_id = 7 → 3 page reads with an index, every page without one")
    b += pill(320, 78, 120, 34, "1 – 10", GOLD_BG, GOLD, 13, True)
    kids = [("1 – 3", 120), ("4 – 7", 320), ("8 – 10", 520)]
    for lab, x in kids:
        hl = lab == "4 – 7"
        b += pill(x, 150, 120, 34, lab, TEAL_BG if hl else NAVY_BG, TEAL if hl else NAVY, 13, True)
        b += line(380, 112, x + 60, 148, TEAL if hl else GRID, 2 if hl else 1.2)
    for k, x in enumerate((260, 330, 400, 470)):
        v = 4 + k
        hl = v == 7
        b += pill(x - 30, 222, 60, 30, str(v), GOLD_BG if hl else "#fff", GOLD if hl else GRID, 12.5, True)
        b += line(380, 184, x, 220, GOLD if hl else GRID, 2 if hl else 1)
    b += t(380, 280, "leaf entries point to the rows on disk", 12, MUTED, italic=True)
    b += t(W / 2, 312, "Trade-off: every INSERT and UPDATE must also update the index — index the columns you filter and join on.", 12, NAVY, 600)
    return svg(W, H, b, "B-tree index lookup from root to leaf for customer_id 7")


DIAGRAMS = {"er-diagram": er_diagram, "execution-order": execution_order, "group-by": group_by, "joins": joins,
            "null-logic": null_logic, "window-partition": window_partition, "lag-running": lag_running,
            "cte-pipeline": cte_pipeline, "btree": btree}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)
