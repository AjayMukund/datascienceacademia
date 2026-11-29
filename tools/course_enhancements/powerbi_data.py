"""Practice files for the Power BI portal course → assets/data/powerbi/

    python tools/course_enhancements/powerbi_data.py

Deterministic (fixed seed): re-running produces the same numbers, so the "check your numbers" values quoted in the
lessons stay true. Everything is fictional — a made-up Indian retailer selling technology, furniture and office
supplies from 2023 to 2025. Amounts are in rupees.

Writes
  dsa-retail-sales.xlsx      Excel tables Sales, Products, Customers, Regions, Targets (the course's main model)
  products.csv               product list (Week 1: Excel + CSV; Get data → Web)
  sales-raw.csv              a messy export to clean (Week 1, Lesson 4)
  employees.csv              full names + DD-MM-YYYY dates (Week 2, Lesson 2)
  transactions.csv           order status + duplicate rows (Week 2, Lesson 3)
  monthly-sales/*.csv        three monthly exports to append (Week 2, Lesson 4)
  flat-sales.csv             one wide table to split into a star schema (Week 3, Lesson 1)
  dsa-powerbi-practice.zip   all of the above + README.txt
"""
from __future__ import annotations

import csv
import io
import random
import zipfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "data" / "powerbi"
rng = random.Random(2037)

# ── dimensions ───────────────────────────────────────────────────────────────────────────────────────────────
PRODUCTS = [  # name, subcategory, category, list price, unit cost
    ("Laptop 14\" Core i5", "Laptops", "Technology", 58000, 47500), ("Laptop 15\" Ryzen 7", "Laptops", "Technology", 72000, 60000),
    ("Ultrabook 13\"", "Laptops", "Technology", 94000, 76000), ("Smartphone 5G 128GB", "Phones", "Technology", 21000, 17200),
    ("Smartphone Pro 256GB", "Phones", "Technology", 64000, 52500), ("Feature Phone", "Phones", "Technology", 1800, 1250),
    ("Wireless Mouse", "Accessories", "Technology", 900, 520), ("Mechanical Keyboard", "Accessories", "Technology", 4200, 2900),
    ("27\" Monitor", "Accessories", "Technology", 16500, 13100), ("USB-C Dock", "Accessories", "Technology", 7800, 5600),
    ("Noise-Cancelling Headset", "Accessories", "Technology", 9500, 6900), ("Webcam 1080p", "Accessories", "Technology", 3200, 2100),
    ("Ergonomic Office Chair", "Chairs", "Furniture", 14500, 10800), ("Mesh Task Chair", "Chairs", "Furniture", 6800, 5200),
    ("Executive Leather Chair", "Chairs", "Furniture", 26000, 20500), ("Conference Table 8-seat", "Tables", "Furniture", 48000, 41000),
    ("Standing Desk", "Tables", "Furniture", 31000, 25500), ("Study Table", "Tables", "Furniture", 7400, 6100),
    ("Steel Filing Cabinet", "Storage", "Furniture", 11200, 8700), ("Bookshelf 5-tier", "Storage", "Furniture", 5600, 4300),
    ("Mobile Pedestal", "Storage", "Furniture", 8900, 6800), ("Copier Paper A4 (5 reams)", "Paper", "Office Supplies", 1450, 1050),
    ("Ruled Notebooks (pack of 10)", "Paper", "Office Supplies", 520, 330), ("Sticky Notes Mega Pack", "Paper", "Office Supplies", 380, 210),
    ("Lever Arch Files (pack of 10)", "Binders", "Office Supplies", 1350, 900), ("Ring Binders (pack of 6)", "Binders", "Office Supplies", 780, 480),
    ("Ball Pens (box of 50)", "Art & Writing", "Office Supplies", 450, 260), ("Highlighters (pack of 12)", "Art & Writing", "Office Supplies", 360, 200),
    ("Whiteboard 4x3 ft", "Art & Writing", "Office Supplies", 3600, 2500), ("Desk Organiser", "Storage Supplies", "Office Supplies", 1100, 720),
    ("Archive Boxes (pack of 10)", "Storage Supplies", "Office Supplies", 1250, 820), ("Label Printer", "Machines", "Office Supplies", 6400, 4800),
    ("Paper Shredder", "Machines", "Office Supplies", 9800, 7600), ("Laminator A3", "Machines", "Office Supplies", 4700, 3500),
]
POPULARITY = [5, 3, 1.4, 7, 2.2, 3, 12, 5, 4, 3, 3.5, 4.5, 4, 6, 1.5, 0.9, 1.8, 3, 2, 3.5, 2.2, 14, 13, 11, 8, 8, 12, 10, 3, 6, 5, 1.6, 1.3, 1.5]
CITIES = [  # city, state, region
    ("Chennai", "Tamil Nadu", "South"), ("Coimbatore", "Tamil Nadu", "South"), ("Madurai", "Tamil Nadu", "South"),
    ("Bengaluru", "Karnataka", "South"), ("Mysuru", "Karnataka", "South"), ("Hyderabad", "Telangana", "South"),
    ("Kochi", "Kerala", "South"), ("Thiruvananthapuram", "Kerala", "South"),
    ("Mumbai", "Maharashtra", "West"), ("Pune", "Maharashtra", "West"), ("Nagpur", "Maharashtra", "West"),
    ("Ahmedabad", "Gujarat", "West"), ("Surat", "Gujarat", "West"), ("Panaji", "Goa", "West"),
    ("New Delhi", "Delhi", "North"), ("Jaipur", "Rajasthan", "North"), ("Lucknow", "Uttar Pradesh", "North"),
    ("Noida", "Uttar Pradesh", "North"), ("Chandigarh", "Chandigarh", "North"), ("Ludhiana", "Punjab", "North"),
    ("Kolkata", "West Bengal", "East"), ("Bhubaneswar", "Odisha", "East"), ("Patna", "Bihar", "East"), ("Guwahati", "Assam", "East"),
]
CITY_W = [9, 4, 2, 9, 2, 7, 3, 2, 10, 5, 2, 5, 3, 1, 9, 3, 3, 3, 2, 2, 6, 2, 2, 2]
FIRST = ("Aarav Aditi Akash Ananya Arjun Bhavya Deepa Dev Divya Farhan Gautam Harini Ishaan Janani Karthik Kavya Lakshmi "
         "Manoj Meera Nikhil Nisha Pooja Pranav Priya Rahul Ramya Rohan Saanvi Sameer Sanjana Shreya Siddharth Sneha Suresh "
         "Tanvi Uday Varun Vidya Yash Zoya").split()
LAST = ("Agarwal Banerjee Bhat Chatterjee Das Desai Fernandes Ghosh Gupta Iyer Jain Joshi Kapoor Khan Kulkarni Kumar Mehta "
        "Menon Mishra Nair Pandey Patel Pillai Rao Reddy Saxena Shah Sharma Singh Srinivasan Thomas Varma").split()
COMPANY = ("Apex Arcadia Bluewave Brightpath Cedar Coastal Crescent Evergreen Greenfield Horizon Indigo Lotus Meridian Northstar "
           "Orbit Pinnacle Quantum Riverside Sapphire Summit Trident Vertex Zenith").split()
SUFFIX = ["Technologies", "Traders", "Solutions", "Enterprises", "Logistics", "Consulting", "Industries", "Systems"]
REGIONS = [("North", "Rohan Saxena", "north.manager@example.com"), ("South", "Lakshmi Iyer", "south.manager@example.com"),
           ("East", "Arjun Ghosh", "east.manager@example.com"), ("West", "Meera Desai", "west.manager@example.com")]
SEASON = {1: 0.85, 2: 0.85, 3: 1.18, 4: 0.9, 5: 0.88, 6: 0.92, 7: 0.95, 8: 1.0, 9: 1.04, 10: 1.25, 11: 1.3, 12: 1.08}
GROWTH = {2023: 1.0, 2024: 1.13, 2025: 1.24}


def build():
    products = [dict(ProductID=f"P{i + 101}", ProductName=n, SubCategory=s, Category=c, ListPrice=p, UnitCost=u)
                for i, (n, s, c, p, u) in enumerate(PRODUCTS)]
    customers, used = [], set()
    for i in range(260):
        seg = rng.choices(["Consumer", "Corporate", "Small Business"], [5, 3, 2])[0]
        while True:
            name = (f"{rng.choice(FIRST)} {rng.choice(LAST)}" if seg == "Consumer" else
                    f"{rng.choice(COMPANY)} {rng.choice(SUFFIX)}" + (" Pvt Ltd" if seg == "Corporate" else ""))
            if name not in used:
                used.add(name)
                break
        city, state, region = rng.choices(CITIES, CITY_W)[0]
        customers.append(dict(CustomerID=f"C{i + 1001}", CustomerName=name, Segment=seg, City=city, State=state, Region=region))
    cust_w = [rng.paretovariate(1.6) for _ in customers]

    sales, order_no = [], 50001
    d = date(2023, 1, 1)
    while d <= date(2025, 12, 31):
        lam = 4.6 * SEASON[d.month] * GROWTH[d.year] * (0.75 if d.weekday() == 6 else 1.0)
        n_orders = max(0, round(rng.gauss(lam, lam ** 0.5)))
        for _ in range(n_orders):
            c = rng.choices(customers, cust_w)[0]
            ship = d + timedelta(days=rng.choices([1, 2, 3, 4, 5, 6], [2, 4, 4, 3, 2, 1])[0])
            for _line in range(rng.choices([1, 2, 3], [6, 3, 1])[0]):
                p = rng.choices(products, POPULARITY)[0]
                bulk = p["Category"] == "Office Supplies" or c["Segment"] != "Consumer"
                qty = rng.choices([1, 2, 3, 4, 5, 8, 10], [10, 5, 3, 2, 2, 1, 1] if bulk else [30, 5, 2, 1, 0.5, 0, 0])[0]
                disc = rng.choices([0, 0.05, 0.1, 0.15, 0.2, 0.3], [45, 18, 16, 9, 8, 4 if p["Category"] == "Furniture" else 1])[0]
                price = p["ListPrice"]
                amount = round(qty * price * (1 - disc), 2)
                cost = qty * p["UnitCost"]
                sales.append(dict(OrderID=f"SO-{order_no}", OrderDate=d, ShipDate=ship, CustomerID=c["CustomerID"],
                                  ProductID=p["ProductID"], Region=c["Region"], Quantity=qty, UnitPrice=price, Discount=disc,
                                  Amount=amount, Cost=cost))
            order_no += 1
        d += timedelta(days=1)

    # monthly targets: last year's sales for the region + 10 %, spread over the months with the usual seasonal pattern
    # (2023, the first year, uses its own sales scaled back by the planned growth), rounded to ₹10,000
    annual = {}
    for s in sales:
        k = (s["OrderDate"].year, s["Region"])
        annual[k] = annual.get(k, 0) + s["Amount"]
    wsum = sum(SEASON.values())
    targets = []
    for y in (2023, 2024, 2025):
        for m in range(1, 13):
            for r, *_ in REGIONS:
                base = annual.get((y - 1, r)) or annual.get((y, r), 0) / 1.12
                targets.append(dict(MonthStart=date(y, m, 1), Region=r, Target=round(base * 1.10 * SEASON[m] / wsum, -4)))
    regions = [dict(Region=r, RegionalManager=n, ManagerEmail=e) for r, n, e in REGIONS]
    return products, customers, sales, targets, regions


def write_xlsx(path, tables):
    from openpyxl import Workbook
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.table import Table, TableStyleInfo
    wb = Workbook()
    wb.remove(wb.active)
    fmt = {"OrderDate": "dd-mmm-yyyy", "ShipDate": "dd-mmm-yyyy", "MonthStart": "mmm-yyyy", "Discount": "0%",
           "Amount": "#,##0.00", "Cost": "#,##0.00", "UnitPrice": "#,##0", "ListPrice": "#,##0",
           "UnitCost": "#,##0", "Target": "#,##0"}
    for name, rows in tables.items():
        ws = wb.create_sheet(name)
        cols = list(rows[0])
        ws.append(cols)
        for r in rows:
            ws.append([r[c] for c in cols])
        for j, c in enumerate(cols, 1):
            L = get_column_letter(j)
            ws.column_dimensions[L].width = max(11, min(34, max(len(str(r[c])) for r in rows[:200]) + 3, ) if c not in fmt else 14)
            if c in fmt:
                for cell in ws[L][1:]:
                    cell.number_format = fmt[c]
        ref = f"A1:{get_column_letter(len(cols))}{len(rows) + 1}"
        tab = Table(displayName=name, ref=ref)
        tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
        ws.add_table(tab)
        ws.freeze_panes = "A2"
    wb.properties.creator = "Data Science Academia"
    wb.properties.title = "DSA Retail Sales — Power BI practice data"
    from datetime import datetime
    wb.properties.created = wb.properties.modified = datetime(2026, 11, 29)
    wb.save(path)


def csv_text(cols, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(cols)
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


README = """DSA Power BI practice files  ·  Data Science Academia
===========================================================
All data is fictional: a made-up Indian retailer selling technology, furniture and office
supplies, January 2023 to December 2025. Amounts are in rupees (₹).

dsa-retail-sales.xlsx   The main model used from Week 1 to the capstone. Five Excel tables:
                          Sales      one row per order line (OrderID repeats when an order has several lines)
                          Products   ProductID, ProductName, SubCategory, Category, ListPrice, UnitCost
                          Customers  CustomerID, CustomerName, Segment, City, State, Region
                          Regions    Region, RegionalManager, ManagerEmail   (used for row-level security)
                          Targets    MonthStart, Region, Target              (monthly sales targets)
products.csv            The product list as a CSV (Week 1 — connect to Excel and CSV together).
sales-raw.csv           A messy export to clean in Power Query (Week 1, Lesson 4).
employees.csv           Full names and DD-MM-YYYY dates (Week 2, Lesson 2).
transactions.csv        Orders with a Status column and duplicate rows (Week 2, Lesson 3).
monthly-sales/          Three monthly CSV exports to append (Week 2, Lesson 4).
flat-sales.csv          One wide table to split into a star schema (Week 3, Lesson 1).

Tip: unzip everything into one folder (for example Documents\\DSA Power BI) before you start,
and keep it there — Power BI remembers the file paths.
"""


def main():
    products, customers, sales, targets, regions = build()
    OUT.mkdir(parents=True, exist_ok=True)
    files: dict[str, bytes] = {}

    write_xlsx(OUT / "dsa-retail-sales.xlsx", {"Sales": sales, "Products": products, "Customers": customers,
                                               "Regions": regions, "Targets": targets})
    files["dsa-retail-sales.xlsx"] = (OUT / "dsa-retail-sales.xlsx").read_bytes()

    files["products.csv"] = csv_text(["ProductID", "ProductName", "SubCategory", "Category", "ListPrice", "UnitCost"],
                                     [[p[c] for c in ("ProductID", "ProductName", "SubCategory", "Category", "ListPrice", "UnitCost")] for p in products]).encode()

    # messy export: a title line, an index column, DD-MM-YYYY text dates, ₹ prices with commas, blank lines, a total row
    pmap = {p["ProductID"]: p for p in products}
    sample = [s for s in sales if s["OrderDate"].year == 2025 and s["OrderDate"].month == 6][::9][:48]
    lines = ["Row,Date,Product,Qty,Price"]
    for i, s in enumerate(sample, 1):
        lines.append(f'{i},{s["OrderDate"]:%d-%m-%Y},{pmap[s["ProductID"]]["ProductName"].replace(",", "")},{s["Quantity"]},"₹{s["UnitPrice"]:,}"')
        if i in (9, 20):
            lines.append(",,,,")
    lines.append(f',,TOTAL,{sum(s["Quantity"] for s in sample)},')
    files["sales-raw.csv"] = ("\n".join(lines) + "\n").encode("utf-8-sig")

    emp_rows, used = [], set()
    depts = ["Sales", "Finance", "Operations", "HR", "Marketing", "IT"]
    while len(emp_rows) < 40:
        f, l = rng.choice(FIRST), rng.choice(LAST)
        if (f, l) in used:
            continue
        used.add((f, l))
        jd = date(2018, 1, 1) + timedelta(days=rng.randrange(0, 2800))
        emp_rows.append([f"{f} {l}", f"{jd:%d-%m-%Y}", rng.choice(depts), f"{f.lower()}.{l.lower()}@example.com"])
    files["employees.csv"] = csv_text(["Full Name", "Join Date", "Department", "Email"], emp_rows).encode()

    orders = {}
    for s in sales:
        if s["OrderDate"].year == 2025 and s["OrderDate"].month <= 2:
            orders[s["OrderID"]] = orders.get(s["OrderID"], [s["Region"], 0])
            orders[s["OrderID"]][1] += s["Amount"]
    tx = []
    for oid, (reg, amt) in orders.items():
        tx.append([oid, reg, rng.choices(["Completed", "Cancelled", "Pending"], [85, 9, 6])[0], round(amt, 2)])
    for row in rng.sample(tx, 14):          # duplicated rows, as exported twice
        tx.append(list(row))
    rng.shuffle(tx)
    files["transactions.csv"] = csv_text(["OrderID", "Region", "Status", "Sales"], tx).encode()

    for m, mon in ((1, "jan"), (2, "feb"), (3, "mar")):
        rows = [[f'{s["OrderDate"]:%Y-%m-%d}', s["OrderID"], s["ProductID"], s["Quantity"], s["Amount"]]
                for s in sales if s["OrderDate"].year == 2025 and s["OrderDate"].month == m]
        files[f"monthly-sales/sales-2025-{m:02d}-{mon}.csv"] = csv_text(["Date", "OrderID", "ProductID", "Qty", "Amount"], rows).encode()

    cmap = {c["CustomerID"]: c for c in customers}
    flat = [[s["OrderID"], f'{s["OrderDate"]:%Y-%m-%d}', s["CustomerID"], cmap[s["CustomerID"]]["CustomerName"], cmap[s["CustomerID"]]["City"],
             s["ProductID"], pmap[s["ProductID"]]["ProductName"], pmap[s["ProductID"]]["Category"], s["Quantity"], s["UnitPrice"], s["Amount"]]
            for s in sales if s["OrderDate"].year == 2025 and s["OrderDate"].month >= 10]
    files["flat-sales.csv"] = csv_text(["OrderID", "Date", "CustomerID", "CustomerName", "CustomerCity", "ProductID", "ProductName",
                                        "Category", "Quantity", "UnitPrice", "TotalSales"], flat).encode()

    for name, data in files.items():
        if name.endswith(".xlsx"):
            continue
        p = OUT / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    zpath = OUT / "dsa-powerbi-practice.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in [("README.txt", README.encode("utf-8"))] + sorted(files.items()):
            zi = zipfile.ZipInfo("DSA Power BI/" + name, date_time=(2026, 11, 29, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)
    print(f"{len(sales)} sales lines, {len({s['OrderID'] for s in sales})} orders, {len(customers)} customers, "
          f"{len(products)} products, {len(targets)} targets → {zpath.relative_to(ROOT)} ({zpath.stat().st_size // 1024} KB)")
    return products, customers, sales, targets


if __name__ == "__main__":
    main()
