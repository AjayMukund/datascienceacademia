"""Expected-result charts for the Tableau course, drawn from Tableau's Sample - Superstore data.

    python tools/diagrams/tableau_charts.py "path/to/Sample - Superstore.xls"

Superstore ships with Tableau Desktop/Public (Documents/My Tableau Repository/Datasources). The charts show what the
student's own Tableau view should look like at the end of an exercise. Newer Tableau versions shift Superstore's
order dates to later years; values are otherwise identical, so the charts label years as Year 1–4.
Output: assets/lessons/tableau/charts/*.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter, PercentFormatter  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "lessons" / "tableau" / "charts"
NAVY, TEAL, GOLD, INK, ORANGE, BLUE = "#10263D", "#2E7A72", "#B08D4F", "#282D30", "#D9822B", "#3E6FA8"
CAT = {"Furniture": GOLD, "Office Supplies": TEAL, "Technology": NAVY}
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.edgecolor": "#C9CED4",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlecolor": NAVY, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
K = FuncFormatter(lambda v, _: f"${v / 1000:,.0f}K")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=110)
    plt.close(fig)
    print("wrote", name)


def main(path):
    o = pd.read_excel(path, sheet_name="Orders")
    o["Order Date"] = pd.to_datetime(o["Order Date"])
    y0 = o["Order Date"].dt.year.min()
    o["Year"] = o["Order Date"].dt.year - y0 + 1
    o["Month"] = o["Order Date"].dt.to_period("M").dt.to_timestamp()
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. Sub-category bars coloured by profit (Week 1, Lesson 3)
    s = o.groupby("Sub-Category")[["Sales", "Profit"]].sum().sort_values("Sales")
    lim = s.Profit.abs().max()
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("ob", [ORANGE, "#F2F2F2", BLUE])
    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.barh(s.index, s.Sales, color=cmap((s.Profit + lim) / (2 * lim)), edgecolor="#9AA4AE", linewidth=0.4)
    for i, (v, p) in enumerate(zip(s.Sales, s.Profit)):
        ax.text(v + 3000, i, f"${v / 1000:,.0f}K", va="center", fontsize=8.5, color=INK)
    ax.xaxis.set_major_formatter(K)
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(-lim, lim))
    cb = fig.colorbar(sm, ax=ax, fraction=0.03, pad=0.02, format=FuncFormatter(lambda v, _: f"${v / 1000:,.0f}K"))
    cb.set_label("SUM(Profit)")
    ax.set_title("Sales by sub-category, coloured by profit (orange = loss)", loc="left")
    save(fig, "subcategory-profit.png")

    # 2. Top 10 with and without context (Week 1, Lesson 4)
    top_all = o.groupby("Sub-Category").Sales.sum().nlargest(10).index
    so = o[o.Region == "South"]
    a = so[so["Sub-Category"].isin(top_all)].groupby("Sub-Category").Sales.sum().sort_values()
    b = so.groupby("Sub-Category").Sales.sum().nlargest(10).sort_values()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharex=True)
    for ax, data, title, other in ((axes[0], a, "Region = South (normal filter)\noverall top 10, South's sales", set(b.index)),
                                   (axes[1], b, "Region = South added to context\nSouth's own top 10", set(a.index))):
        ax.barh(data.index, data.values, color=[TEAL if k in other else GOLD for k in data.index])
        ax.set_title(title, loc="left", fontsize=11)
        ax.xaxis.set_major_formatter(K)
    fig.suptitle("Gold bars are the sub-categories that differ between the two lists", x=0.01, ha="left", color=NAVY, fontweight="bold")
    save(fig, "top10-context.png")

    # 3. Monthly trend with linear trend line (Week 2, Lesson 1)
    m = o.groupby("Month").Sales.sum()
    x = np.arange(len(m))
    k, c0 = np.polyfit(x, m.values, 1)
    r2 = 1 - ((m.values - (k * x + c0)) ** 2).sum() / ((m.values - m.values.mean()) ** 2).sum()
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.plot(m.index, m.values, color=TEAL, lw=2)
    ax.plot(m.index, k * x + c0, color=GOLD, lw=1.8, ls="--", label=f"linear trend (R² = {r2:.2f})")
    ax.yaxis.set_major_formatter(K)
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("Monthly sales with a linear trend line — note the low R²: strong seasonality, weak trend", loc="left")
    ax.grid(axis="y", color="#E6E9EC")
    save(fig, "monthly-trend.png")

    # 4. Discount vs profit, one mark per order (Week 2, Lesson 3)
    g = o.groupby(["Order ID", "Category"]).agg(Discount=("Discount", "mean"), Profit=("Profit", "sum")).reset_index()
    fig, ax = plt.subplots(figsize=(9, 5))
    for cat, d in g.groupby("Category"):
        ax.scatter(d.Discount, d.Profit, s=10, alpha=0.45, color=CAT[cat], label=cat)
    kk, cc = np.polyfit(g.Discount, g.Profit, 1)
    xs = np.linspace(0, g.Discount.max(), 10)
    ax.plot(xs, kk * xs + cc, color=ORANGE, lw=2, label="trend")
    ax.axhline(0, color="#9AA4AE", lw=0.8)
    ax.set_ylim(-3000, 3000)
    ax.xaxis.set_major_formatter(PercentFormatter(1.0))
    ax.set_xlabel("AVG(Discount)")
    ax.set_ylabel("SUM(Profit)")
    ax.legend(frameon=False, ncol=4, loc="upper right")
    ax.set_title("Discount vs profit per order: past ~20% discount, most orders lose money", loc="left")
    save(fig, "discount-profit.png")

    # 5. Dual axis: monthly sales bars + profit ratio line (Week 2, Lesson 4)
    mm = o.groupby("Month")[["Sales", "Profit"]].sum()
    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.bar(mm.index, mm.Sales, width=20, color=TEAL, alpha=0.85, label="SUM(Sales)")
    ax.yaxis.set_major_formatter(K)
    ax2 = ax.twinx()
    ax2.plot(mm.index, mm.Profit / mm.Sales, color=ORANGE, lw=2, marker="o", ms=3, label="Profit Ratio")
    ax2.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax2.spines["right"].set_visible(True)
    ax.set_ylabel("Sales", color=TEAL)
    ax2.set_ylabel("Profit Ratio (not synchronised)", color=ORANGE)
    ax.set_title("Dual axis: monthly sales (bars, left) and profit ratio (line, right)", loc="left")
    save(fig, "dual-axis.png")

    # 6. Distribution: histogram + box plot (Week 2, Lesson 5)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.3), gridspec_kw={"width_ratios": [1.4, 1]})
    axes[0].hist(o.Sales.clip(upper=2500), bins=np.arange(0, 2600, 100), color=TEAL, edgecolor="white")
    axes[0].set_xlabel("Sales per order line, bins of \$100 (last bin = \$2,500+)")
    axes[0].set_ylabel("COUNT")
    axes[0].set_title("Histogram: most lines are small, a long tail is large", loc="left", fontsize=11)
    data = [o[o.Category == c].Sales for c in CAT]
    bp = axes[1].boxplot(data, whis=1.5, patch_artist=True, flierprops=dict(marker="o", ms=2, alpha=0.3, markeredgecolor=INK))
    for p, c in zip(bp["boxes"], CAT.values()):
        p.set_facecolor(c)
        p.set_alpha(0.5)
    axes[1].set_xticks([1, 2, 3], list(CAT), fontsize=9)
    axes[1].set_yscale("log")
    axes[1].set_title("Box plot by category (log scale)", loc="left", fontsize=11)
    save(fig, "distribution.png")

    # 7. YTD running total per year (Week 3, Lesson 3)
    ym = o.groupby(["Year", o["Order Date"].dt.month]).Sales.sum().groupby(level=0).cumsum().unstack(0)
    fig, ax = plt.subplots(figsize=(9, 4.4))
    for j, col in enumerate(ym.columns):
        ax.plot(ym.index, ym[col], marker="o", ms=3, lw=2, color=[GOLD, "#8FB9B3", TEAL, NAVY][j], label=f"Year {col}")
    ax.set_xticks(range(1, 13), ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    ax.yaxis.set_major_formatter(K)
    ax.legend(frameon=False)
    ax.set_title("YTD Total of sales — the running total restarts every January", loc="left")
    ax.grid(axis="y", color="#E6E9EC")
    save(fig, "ytd-total.png")

    # 8. Cohort retention by first-order quarter (Week 3, Lesson 4)
    first = o.groupby("Customer ID")["Order Date"].transform("min")
    o["Cohort"] = first.dt.to_period("Q")
    o["QSince"] = (o["Order Date"].dt.to_period("Q") - o["Cohort"]).apply(lambda d: d.n)
    size = o.groupby("Cohort")["Customer ID"].nunique()
    ret = o.groupby(["Cohort", "QSince"])["Customer ID"].nunique().unstack().div(size, axis=0)
    ret = ret[size >= 20].iloc[:, :12]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    im = ax.imshow(ret.values, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("t", ["#F4F7F7", TEAL, NAVY]), vmin=0, vmax=0.6, aspect="auto")
    ax.set_yticks(range(len(ret)), [f"Y{p.year - y0 + 1} Q{p.quarter}  (n={size[p]})" for p in ret.index], fontsize=8.5)
    ax.set_xticks(range(ret.shape[1]), range(ret.shape[1]))
    ax.set_xlabel("Quarters since first order")
    for (i, j), v in np.ndenumerate(ret.values):
        if not np.isnan(v) and j > 0:
            ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=7.5, color="white" if v > 0.35 else INK)
    fig.colorbar(im, ax=ax, format=PercentFormatter(1.0), fraction=0.03)
    ax.set_title("Cohort retention (FIXED first-order date, by quarter): share of each cohort ordering again", loc="left")
    save(fig, "cohort-retention.png")


if __name__ == "__main__":
    main(sys.argv[1])
