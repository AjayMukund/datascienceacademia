"""Practice files for the AWS portal course → assets/data/aws/

    python tools/course_enhancements/aws_data.py

sales.csv  2,000 fictional order lines (2023–2024) used across the S3, RDS, Redshift, Glue, Athena, Lambda and
           DataBrew lessons. Columns: order_id, order_date, region, product, category, status, sales, profit.
           Deliberately a little messy so the cleaning steps have something to do: ~25 exact duplicate rows,
           ~2% missing profit, a few region values with stray spaces or capitals, and cancelled/returned orders.
words.txt  a short text file for the EMR Serverless word-count exercise.
Deterministic (fixed seed).
"""
from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets" / "data" / "aws"
rng = random.Random(11)
PRODUCTS = [("Laptop", "Technology", 58000, 0.14), ("Smartphone", "Technology", 21000, 0.12), ("Monitor", "Technology", 16500, 0.18),
            ("Headset", "Technology", 9500, 0.25), ("Office Chair", "Furniture", 14500, 0.2), ("Standing Desk", "Furniture", 31000, 0.15),
            ("Bookshelf", "Furniture", 5600, 0.22), ("Copier Paper", "Office Supplies", 1450, 0.28), ("Notebooks", "Office Supplies", 520, 0.35),
            ("Ball Pens", "Office Supplies", 450, 0.4), ("Label Printer", "Office Supplies", 6400, 0.24)]
REGIONS = ["North", "South", "East", "West"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for i in range(1975):
        d = date(2023, 1, 1) + timedelta(days=rng.randrange(731))
        name, cat, price, margin = rng.choice(PRODUCTS)
        qty = rng.choices([1, 2, 3, 5], [10, 4, 2, 1])[0]
        disc = rng.choice([0, 0, 0.05, 0.1, 0.2])
        sales = round(qty * price * (1 - disc), 2)
        profit = round(sales * margin - qty * price * disc * 0.8, 2)
        region = rng.choice(REGIONS)
        if rng.random() < 0.02:
            region = rng.choice([f" {region.lower()}", region.upper(), f"{region} "])
        rows.append([f"ORD-{100001 + i}", d.isoformat(), region, name, cat,
                     rng.choices(["completed", "cancelled", "returned"], [90, 6, 4])[0], f"{sales:.2f}",
                     "" if rng.random() < 0.02 else f"{profit:.2f}"])
    rows += [list(r) for r in rng.sample(rows, 25)]          # duplicates, as if a file was loaded twice
    rows.sort(key=lambda r: (r[1], r[0]))
    with open(OUT / "sales.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["order_id", "order_date", "region", "product", "category", "status", "sales", "profit"])
        w.writerows(rows)
    text = ("the cloud is just someone else's computer but the data you put there is still yours "
            "store raw data once process it many times and keep every version of the model you trained "
            "spark reads the data in parallel and writes the results back to the data lake in parquet\n") * 20
    (OUT / "words.txt").write_text(text, encoding="utf-8")
    print(len(rows), "rows →", OUT / "sales.csv")


if __name__ == "__main__":
    main()
