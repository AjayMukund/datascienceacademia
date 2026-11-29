"""Practice files for the Excel portal course → assets/data/excel/

    python tools/course_enhancements/excel_data.py

dsa-excel-practice.xlsx — one sheet per exercise family (all fictional, amounts in rupees):
  SalesData   Excel table "SalesData": OrderID, Date, Region, Product, Category, Quantity, UnitPrice, Revenue, COGS (2025)
  Raw Data    the same orders as a messy export: stray spaces and mixed case in Region, numbers stored as text in Quantity
  Products    product code → name, category, unit price (for VLOOKUP / INDEX-MATCH / XLOOKUP)
  Orders      order lines with a product code only (prices to be looked up)
  Reps        sales reps with Target and Actual (IF / IFERROR)
  Names       messy full names to clean and split (TRIM / PROPER / LEFT / MID)
  Customers   customer list with duplicate IDs (COUNTIF / Remove Duplicates)
  Grid        region × month sales grid (two-way INDEX/MATCH)
  Staff       date of birth and start date (DATEDIF / NETWORKDAYS)
  Monthly     product × month revenue (sparklines, conditional formatting)
Also, for the Python lesson: sales_report.xlsx (sheet "Monthly Data"), quarterly.xlsx (Q1–Q4) and sales.csv.
Everything is bundled in dsa-excel-practice.zip. Deterministic (fixed seed).
"""
from __future__ import annotations

import csv
import io
import random
import zipfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "data" / "excel"
rng = random.Random(7)

PRODUCTS = [("P-101", "Laptop", "Technology", 58000, 0.82), ("P-102", "Smartphone", "Technology", 21000, 0.84),
            ("P-103", "Monitor", "Technology", 16500, 0.80), ("P-104", "Headset", "Technology", 9500, 0.70),
            ("P-105", "Keyboard", "Technology", 4200, 0.66), ("P-201", "Office Chair", "Furniture", 14500, 0.76),
            ("P-202", "Standing Desk", "Furniture", 31000, 0.80), ("P-203", "Bookshelf", "Furniture", 5600, 0.74),
            ("P-301", "Copier Paper", "Office Supplies", 1450, 0.70), ("P-302", "Notebooks", "Office Supplies", 520, 0.62),
            ("P-303", "Ball Pens", "Office Supplies", 450, 0.55), ("P-304", "Label Printer", "Office Supplies", 6400, 0.72)]
WEIGHTS = [6, 9, 5, 6, 8, 6, 2, 4, 12, 14, 15, 3]
REGIONS = ["North", "South", "East", "West"]
REG_W = [3, 4, 2, 3]
SEASON = [0.85, 0.85, 1.2, 0.9, 0.9, 0.95, 0.95, 1.0, 1.05, 1.25, 1.3, 1.1]


def build_sales():
    rows, oid = [], 10001
    for m in range(12):
        n = int(110 * SEASON[m])
        for _ in range(n):
            d = date(2025, m + 1, rng.randint(1, 28))
            code, name, cat, price, cogs = rng.choices(PRODUCTS, WEIGHTS)[0]
            qty = rng.choices([1, 2, 3, 4, 5, 10], [10, 6, 3, 2, 2, 1] if cat == "Office Supplies" else [12, 3, 1, 0.5, 0.3, 0])[0]
            rev = qty * price
            rows.append(dict(OrderID=f"ORD-{oid}", Date=d, Region=rng.choices(REGIONS, REG_W)[0], Product=name, Category=cat,
                             Quantity=qty, UnitPrice=price, Revenue=rev, COGS=round(rev * cogs)))
            oid += 1
    rows.sort(key=lambda r: (r["Date"], r["OrderID"]))
    return rows


FIRST = "aarav aditi akash ananya arjun bhavya deepa divya farhan gautam harini ishaan janani karthik kavya lakshmi meera nikhil".split()
LAST = "iyer sharma reddy nair patel singh gupta das menon rao khan joshi pillai shah bose kumar".split()


def main():
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.table import Table, TableStyleInfo

    OUT.mkdir(parents=True, exist_ok=True)
    sales = build_sales()
    wb = Workbook()
    wb.remove(wb.active)
    head = Font(bold=True)

    def sheet(name, cols, rows, widths=None, table=None, fmts=None):
        ws = wb.create_sheet(name)
        ws.append(cols)
        for c in ws[1]:
            c.font = head
        for r in rows:
            ws.append(list(r))
        for j, c in enumerate(cols, 1):
            ws.column_dimensions[get_column_letter(j)].width = (widths or {}).get(c, max(11, len(str(c)) + 3))
            if fmts and c in fmts:
                for cell in ws[get_column_letter(j)][1:]:
                    cell.number_format = fmts[c]
        if table:
            t = Table(displayName=table, ref=f"A1:{get_column_letter(len(cols))}{len(rows) + 1}")
            t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
            ws.add_table(t)
        ws.freeze_panes = "A2"
        return ws

    cols = ["OrderID", "Date", "Region", "Product", "Category", "Quantity", "UnitPrice", "Revenue", "COGS"]
    money = "#,##0"
    sheet("SalesData", cols, [[s[c] for c in cols] for s in sales], {"Product": 15, "Category": 16},
          table="SalesData", fmts={"Date": "dd-mmm-yyyy", "UnitPrice": money, "Revenue": money, "COGS": money})

    raw = []
    for s in sales:
        r = [s[c] for c in cols]
        if rng.random() < 0.08:
            r[2] = rng.choice([f" {s['Region']}", s["Region"].upper(), s["Region"].lower(), f"{s['Region']}  "])
        if rng.random() < 0.05:
            r[5] = str(s["Quantity"])          # number stored as text
        raw.append(r)
    sheet("Raw Data", cols, raw, {"Product": 15, "Category": 16}, fmts={"Date": "dd-mmm-yyyy"})

    sheet("Products", ["Code", "Product Name", "Category", "Unit Price"], [(c, n, cat, p) for c, n, cat, p, _ in PRODUCTS],
          {"Product Name": 16, "Category": 16}, fmts={"Unit Price": money})
    codes = [p[0] for p in PRODUCTS] + ["P-999"]           # one code missing from Products → lookup error to handle
    sheet("Orders", ["Order ID", "Product Code", "Quantity", "Unit Price", "Total"],
          [(f"ORD-{20001 + i}", rng.choice(codes) if i != 7 else "P-999", rng.randint(1, 6), None, None) for i in range(20)],
          {"Product Code": 14})

    reps = []
    for i in range(10):
        tgt = rng.choice([800000, 1000000, 1200000, 1500000])
        if i == 6:
            tgt = 0                                         # a new rep with no target yet → #DIV/0! without IFERROR
        reps.append((f"{FIRST[i].title()} {LAST[i].title()}", tgt, round(rng.uniform(0.6, 1.4) * (tgt or 900000), -3)))
    sheet("Reps", ["Rep Name", "Target", "Actual Sales"], reps, {"Rep Name": 18}, fmts={"Target": money, "Actual Sales": money})

    names = []
    for i in range(15):
        f, l = rng.choice(FIRST), rng.choice(LAST)
        style = i % 4
        names.append([("  " + f + " " + l + "  ", f.upper() + "  " + l.upper(), f.title() + " " + l, " " + f + "   " + l)[style]])
    sheet("Names", ["Full Name (raw)"], names, {"Full Name (raw)": 26})

    cust = []
    for i in range(40):
        cid = f"C-{1001 + i}"
        cust.append((cid, f"{rng.choice(FIRST).title()} {rng.choice(LAST).title()}", rng.choice(["Chennai", "Mumbai", "Delhi", "Bengaluru", "Kolkata"])))
    for k in (3, 3, 11, 25, 30):
        cust.append(cust[k])                                # duplicates
    rng.shuffle(cust)
    sheet("Customers", ["Customer ID", "Name", "City"], cust, {"Name": 18})

    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    grid = {(s["Region"], s["Date"].month): 0 for s in sales}
    for s in sales:
        grid[(s["Region"], s["Date"].month)] += s["Revenue"]
    ws = sheet("Grid", ["Region"] + month_names, [[r] + [grid.get((r, m), 0) for m in range(1, 13)] for r in REGIONS])
    for row in ws.iter_rows(min_row=2, min_col=2):
        for c in row:
            c.number_format = money

    staff = []
    for i in range(12):
        dob = date(1975, 1, 1) + timedelta(days=rng.randrange(0, 9000))
        start = date(2012, 1, 1) + timedelta(days=rng.randrange(0, 4500))
        staff.append((f"{FIRST[i + 3].title()} {LAST[i % len(LAST)].title()}", dob, start))
    sheet("Staff", ["Name", "Date of Birth", "Start Date"], staff, {"Name": 18}, fmts={"Date of Birth": "dd-mmm-yyyy", "Start Date": "dd-mmm-yyyy"})

    pm = {(s["Product"], s["Date"].month): 0 for s in sales}
    for s in sales:
        pm[(s["Product"], s["Date"].month)] += s["Revenue"]
    ws = sheet("Monthly", ["Product"] + month_names, [[p[1]] + [pm.get((p[1], m), 0) for m in range(1, 13)] for p in PRODUCTS], {"Product": 16})
    for row in ws.iter_rows(min_row=2, min_col=2):
        for c in row:
            c.number_format = money

    wb.properties.creator = "Data Science Academia"
    from datetime import datetime
    wb.properties.created = wb.properties.modified = datetime(2026, 11, 29)
    wb.save(OUT / "dsa-excel-practice.xlsx")

    # Python-lesson files
    wb2 = Workbook()
    ws = wb2.active
    ws.title = "Monthly Data"
    ws.append(["Date", "Region", "Product", "Quantity", "Revenue"])
    for s in sales[:300]:
        ws.append([s["Date"], s["Region"], s["Product"], s["Quantity"], s["Revenue"]])
    wb2.save(OUT / "sales_report.xlsx")
    wb3 = Workbook()
    wb3.remove(wb3.active)
    for q in range(4):
        ws = wb3.create_sheet(f"Q{q + 1}")
        ws.append(["Date", "OrderID", "Region", "Product", "Revenue"])
        for s in sales:
            if (s["Date"].month - 1) // 3 == q:
                ws.append([s["Date"], s["OrderID"], s["Region"], s["Product"], s["Revenue"]])
    wb3.save(OUT / "quarterly.xlsx")
    with open(OUT / "sales.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["OrderID", "Date", "Region", "Product", "Revenue"])
        for s in sales:
            w.writerow([s["OrderID"], s["Date"].isoformat(), s["Region"], s["Product"], s["Revenue"]])

    readme = ("DSA Excel practice files — Data Science Academia\n"
              "All data is fictional; amounts are in rupees.\n\n"
              "dsa-excel-practice.xlsx  one sheet per exercise (SalesData table, Raw Data, Products, Orders, Reps, Names,\n"
              "                         Customers, Grid, Staff, Monthly) — each lesson says which sheet to use.\n"
              "sales_report.xlsx, quarterly.xlsx, sales.csv  inputs for the Python lesson (Week 6, Lesson 4).\n")
    with zipfile.ZipFile(OUT / "dsa-excel-practice.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for name in ("README.txt", "dsa-excel-practice.xlsx", "sales_report.xlsx", "quarterly.xlsx", "sales.csv"):
            data = readme.encode() if name == "README.txt" else (OUT / name).read_bytes()
            zi = zipfile.ZipInfo("DSA Excel/" + name, date_time=(2026, 11, 29, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)
    print(len(sales), "orders, revenue", sum(s["Revenue"] for s in sales))


if __name__ == "__main__":
    main()
