"""Real-data charts for the Azure portal course → assets/lessons/azure/charts/*.webp

    python tools/diagrams/azure_charts.py [prices.json]

Prices: Azure Retail Prices API (https://prices.azure.com/api/retail/prices, public, USD list prices, Linux,
pay-as-you-go unless stated). A trimmed snapshot taken on 2026-11-30 is kept next to this script
(azure_prices_2026-11.json) so the charts can be rebuilt; pass a fresh full dump to refresh it.
Fairness and anomaly charts run the lesson code itself (fairlearn, scikit-learn, pandas).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import GOLD, INK, MUTED, NAVY, TEAL  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/lessons/azure/charts"
SNAP = Path(__file__).with_name("azure_prices_2026-11.json")
REG = "centralindia"
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#C9CED4", "axes.titleweight": "bold", "axes.titlecolor": NAVY, "axes.titlesize": 12})


def save(fig, name):
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=110, bbox_inches="tight", facecolor="white")
    Image.open(p).save(OUT / f"{name}.webp", "WEBP", quality=86, method=6)
    p.unlink()
    plt.close(fig)
    print("chart", name)


def snapshot(full: Path | None) -> dict:
    if full is None:
        return json.loads(SNAP.read_text(encoding="utf-8"))
    d = json.loads(full.read_text(encoding="utf-8"))
    s = {"vm": {}, "blob": {}, "dbu_jobs_premium": None, "synapse_tb": None}
    for k, rows in d.items():
        kind, reg, *rest = k.split("|")
        if kind == "vm" and reg == REG:
            v = {}
            for r in rows:
                if r["type"] == "Reservation":
                    v["ri" + r["reservationTerm"][0]] = r["retailPrice"]
                elif "Spot" in r["skuName"]:
                    v["spot"] = r["retailPrice"]
                else:
                    v["payg"] = r["retailPrice"]
            s["vm"][rest[0]] = v
        if kind == "blob" and reg == REG:
            for r in rows:
                if r["skuName"].endswith(" LRS") and r["tierMinimumUnits"] == 0:
                    tier = r["skuName"].split()[0]
                    if r["meterName"].endswith("Data Stored"):
                        s["blob"].setdefault(tier, {})["gb_month"] = r["retailPrice"]
                    elif r["meterName"].endswith("Read Operations") and "Priority" not in r["meterName"]:
                        s["blob"].setdefault(tier, {})["read_10k"] = r["retailPrice"]
                    elif r["meterName"].endswith("Data Retrieval") and "Priority" not in r["meterName"]:
                        s["blob"].setdefault(tier, {})["retrieval_gb"] = r["retailPrice"]
        if kind == "dbx" and reg == REG:
            for r in rows:
                if r["skuName"] == "Premium Jobs Compute":
                    s["dbu_jobs_premium"] = r["retailPrice"]
        if kind == "synapse" and reg == REG:
            for r in rows:
                if r["productName"].endswith("Serverless SQL Pool"):
                    s["synapse_tb"] = r["retailPrice"]
    SNAP.write_text(json.dumps(s, indent=1), encoding="utf-8")
    return s


def vm_pricing(s):
    rows = [("Standard_D4s_v5", "D4s v5 (4 vCPU)"), ("Standard_NC24ads_A100_v4", "NC24ads A100 v4 (1× A100)")]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 3.8))
    for ax, (sku, label) in zip(axes, rows):
        v = s["vm"][sku]
        opts = [("Pay-as-you-go", v["payg"]), ("1-year reservation", v["ri1"] / 8760), ("3-year reservation", v["ri3"] / 26280), ("Spot", v["spot"])]
        names, vals = zip(*opts)
        bars = ax.barh(names[::-1], vals[::-1], color=[TEAL, NAVY, NAVY, GOLD][::-1])
        for b, val in zip(bars, vals[::-1]):
            off = 1 - val / v["payg"]
            ax.text(b.get_width(), b.get_y() + b.get_height() / 2, f"  ${val:.3f}/h" + (f"  (−{off:.0%})" if off > 0.001 else ""), va="center", fontsize=9.5, color=INK)
        ax.set_xlim(0, v["payg"] * 1.55)
        ax.set_title(label)
        ax.set_xlabel("effective $ per hour")
    fig.suptitle("Same VM, four prices — Central India list prices, Linux (Azure Retail Prices API, Nov 2026)", color=NAVY, fontweight="bold", y=1.02)
    fig.tight_layout()
    save(fig, "vm-pricing")


def vm_monthly(s):
    skus = [("Standard_D2s_v5", "D2s v5 · 2 vCPU"), ("Standard_D4s_v5", "D4s v5 · 4 vCPU"), ("Standard_E4s_v5", "E4s v5 · 4 vCPU, 32 GB"),
            ("Standard_NC4as_T4_v3", "NC4as T4 v3 · 1× T4"), ("Standard_NC24ads_A100_v4", "NC24ads A100 v4 · 1× A100")]
    fig, ax = plt.subplots(figsize=(10, 3.6))
    vals = [s["vm"][k]["payg"] * 730 for k, _ in skus]
    bars = ax.barh([l for _, l in skus][::-1], vals[::-1], color=[TEAL, TEAL, TEAL, GOLD, GOLD][::-1])
    for b, (k, _) in zip(bars, skus[::-1]):
        ax.text(b.get_width(), b.get_y() + b.get_height() / 2, f"  \\${b.get_width():,.0f}/month  (\\${s['vm'][k]['payg']:.3f}/h)", va="center", fontsize=9.5)
    ax.set_xscale("log")
    ax.set_xlim(40, 30000)
    ax.set_xlabel("cost if left running all month (730 h), log scale — Central India, pay-as-you-go, Nov 2026")
    ax.set_title("What a forgotten VM costs")
    save(fig, "vm-monthly")


def blob_tiers(s):
    tiers = ["Hot", "Cool", "Cold", "Archive"]
    b = s["blob"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    store = [b[t]["gb_month"] * 1024 for t in tiers]
    axes[0].bar(tiers, store, color=[GOLD, TEAL, TEAL, NAVY])
    for i, v in enumerate(store):
        axes[0].text(i, v, f"${v:,.2f}", ha="center", va="bottom", fontsize=9.5)
    axes[0].set_title("Store 1 TB for a month")
    axes[0].set_ylabel("$ per month")
    read = [b[t].get("retrieval_gb", 0) * 1024 + b[t]["read_10k"] * 100 for t in tiers]   # 1 TB in 1M reads of 1 MB
    axes[1].bar(tiers, read, color=[GOLD, TEAL, TEAL, NAVY])
    for i, v in enumerate(read):
        axes[1].text(i, v, f"${v:,.2f}", ha="center", va="bottom", fontsize=9.5)
    axes[1].set_title("Read it all once — 1 million 1 MB files (an image dataset)\nArchive must also be rehydrated first", fontsize=11)
    axes[1].set_ylabel("$ per full read")
    fig.suptitle("Cheaper to keep, dearer to read — Blob Storage LRS, Central India list prices, Nov 2026", color=NAVY, fontweight="bold", y=1.03)
    fig.tight_layout()
    save(fig, "blob-tiers")
    return dict(zip(tiers, zip(store, read)))


def capstone_cost(s):
    vm = s["vm"]
    dbu = s["dbu_jobs_premium"]
    items = [("Managed endpoint\n2 × DS2 v2, 24/7", 2 * vm["Standard_DS2_v2"]["payg"] * 730),
             ("Databricks job\n2 × D4s v3, 30 min/day", 2 * vm["Standard_D4s_v3"]["payg"] * 0.5 * 30 + 2 * 0.75 * 0.5 * 30 * dbu),
             ("Training cluster\nD4s v3, 30 min/day", vm["Standard_D4s_v3"]["payg"] * 0.5 * 30),
             ("ADLS Gen2\n100 GB Hot", 100 * s["blob"]["Hot"]["gb_month"])]
    total = sum(v for _, v in items)
    fig, ax = plt.subplots(figsize=(10, 3.4))
    names, vals = zip(*items)
    bars = ax.barh(names[::-1], vals[::-1], color=[TEAL, TEAL, TEAL, GOLD][::-1])
    for b in bars:
        ax.text(b.get_width(), b.get_y() + b.get_height() / 2, f"  ${b.get_width():,.0f}  ({b.get_width() / total:.0%})", va="center", fontsize=9.5)
    ax.set_xlim(0, max(vals) * 1.3)
    ax.set_xlabel("$ per month")
    ax.set_title(f"Capstone running cost ≈ ${total:,.0f}/month — the always-on endpoint dominates")
    ax.text(1, -0.32, "Central India list prices (Azure Retail Prices API, Nov 2026); Databricks at 0.75 DBU per D4s v3 node-hour, Premium Jobs Compute",
            transform=ax.transAxes, ha="right", fontsize=8, color=MUTED)
    save(fig, "capstone-cost")
    return items, total


def fairness():
    from fairlearn.metrics import MetricFrame, false_positive_rate, selection_rate
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.metrics import accuracy_score
    from sklearn.model_selection import train_test_split
    np.random.seed(42)
    n = 1000
    df = pd.DataFrame({"age": np.random.randint(18, 70, n), "spend": np.random.exponential(300, n),
                       "visits": np.random.poisson(5, n), "tenure": np.random.randint(1, 120, n)})
    df["age_group"] = pd.cut(df["age"], bins=[17, 30, 50, 70], labels=["18-30", "31-50", "50+"])
    churn_prob = 0.1 + 0.3 * (df["age_group"] == "50+") + 0.15 * (df["spend"] < 100)
    df["churned"] = (np.random.random(n) < churn_prob).astype(int)
    X, y, g = df[["age", "spend", "visits", "tenure"]], df["churned"], df["age_group"]
    X_tr, X_te, y_tr, y_te, g_tr, g_te = train_test_split(X, y, g, test_size=0.3, random_state=42)
    model = GradientBoostingClassifier(n_estimators=100, random_state=42).fit(X_tr, y_tr)
    mf = MetricFrame(metrics={"accuracy": accuracy_score, "FPR": false_positive_rate, "selection_rate": selection_rate},
                     y_true=y_te, y_pred=model.predict(X_te), sensitive_features=g_te)
    bg = mf.by_group
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.4))
    for ax, col, title in zip(axes, ["accuracy", "FPR", "selection_rate"], ["Accuracy", "False positive rate", "Selection rate (predicted churn)"]):
        ax.bar(bg.index.astype(str), bg[col], color=[TEAL, TEAL, GOLD])
        ax.axhline(mf.overall[col], color=MUTED, ls="--", lw=1)
        for i, v in enumerate(bg[col]):
            ax.text(i, v, f"{v:.2f}", ha="center", va="bottom", fontsize=9.5)
        ax.set_title(title)
        ax.set_ylim(0, max(1.0, bg[col].max() * 1.2) if col == "accuracy" else bg[col].max() * 1.35)
    fig.suptitle("Fairlearn MetricFrame by age group — the exercise's model (dashed line = overall)", color=NAVY, fontweight="bold", y=1.03)
    fig.tight_layout()
    save(fig, "fairness-by-group")
    from sklearn.inspection import permutation_importance
    r = permutation_importance(model, X_te, y_te, scoring="roc_auc", n_repeats=10, random_state=42)
    return mf, dict(zip(X_te.columns, r.importances_mean))


def anomaly():
    s = pd.Series([10, 11, 10, 12, 11, 10, 9, 11, 50, 10, 11], index=pd.date_range("2026-01-01", periods=11, freq="D"))
    roll = s.rolling(window=5, min_periods=3)
    mean, std = roll.mean().shift(1), roll.std().shift(1)
    z = (s - mean) / std
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.plot(s.index, s.values, marker="o", color=TEAL, label="value")
    ax.fill_between(s.index, mean - 3 * std, mean + 3 * std, color=NAVY, alpha=0.12, label="previous 5 days: mean ± 3 std")
    flag = s[z.abs() > 3]
    ax.scatter(flag.index, flag.values, s=140, facecolor="none", edgecolor=GOLD, lw=2.5, zorder=3, label=f"|z| > 3 (z = {z[flag.index[0]]:.0f})")
    ax.set_title("Rolling z-score flags 2026-01-09")
    ax.legend(frameon=False, loc="upper left")
    save(fig, "anomaly-zscore")


if __name__ == "__main__":
    snap = snapshot(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    vm_pricing(snap)
    vm_monthly(snap)
    print("blob:", blob_tiers(snap))
    print("capstone:", capstone_cost(snap))
    mf, imp = fairness()
    print(mf.by_group.round(3))
    print("permutation importance:", {k: round(v, 3) for k, v in imp.items()})
    anomaly()
