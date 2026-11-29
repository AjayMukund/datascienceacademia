"""Teaching diagrams for the Feature Engineering & Model Selection portal course → assets/lessons/fe/diagrams/*.svg

    python tools/diagrams/fe_course.py

Same palette and helpers as tools/diagrams/python_course.py.
"""
from __future__ import annotations

import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, INK, IVORY, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "fe" / "diagrams"
RED_BG = "#F8E5E3"


def pill(x, y, w, h, label, fill=NAVY_BG, stroke=NAVY, size=14, mono=False, weight=600, color=NAVY):
    return box(x, y, w, h, fill, stroke, 8) + t(x + w / 2, y + h / 2 + size * 0.35, label, size, color, weight, mono=mono)


# ── 1. missing-data mechanisms ─────────────────────────────────────────────────
def missing_mechanisms():
    W, H = 760, 330
    b = heading(W, "Why is the value missing?", "What drives the gaps decides which fixes are safe")
    cols = [("MCAR", "Completely at random", "nothing", "A sensor drops a reading\nat random", TEAL, TEAL_BG, "simple imputation is fine"),
            ("MAR", "At random (given other columns)", "another column you HAVE", "Younger people skip the\nincome question", GOLD, GOLD_BG, "model-based imputation (KNN, MICE)"),
            ("MNAR", "Not at random", "the missing value ITSELF", "High earners refuse to\nreport their income", RED, RED_BG, "no imputation fully fixes it")]
    for i, (k, name, dep, eg, c, bg, fix) in enumerate(cols):
        x = 30 + i * 240
        b += box(x, 76, 220, 228, bg, c, 12)
        b += t(x + 110, 106, k, 22, c, 800) + t(x + 110, 128, name, 12.5, NAVY, 600)
        b += t(x + 110, 160, "missingness depends on", 11.5, MUTED) + t(x + 110, 180, dep, 13.5, NAVY, 700)
        for j, ln in enumerate(eg.split("\n")):
            b += t(x + 110, 214 + j * 18, ln, 13, INK, italic=True)
        b += line(x + 20, 252, x + 200, 252, MUTED, 1, arrow=False)
        b += t(x + 110, 276, fix, 12, c, 700)
    return svg(W, H, b, "Missing data mechanisms: MCAR, MAR and MNAR")


# ── 2. missing indicator ───────────────────────────────────────────────────────
def missing_indicator():
    W, H = 760, 300
    b = heading(W, "Impute the gap, but keep the fact that it was missing", "a 0/1 indicator column preserves the signal imputation would erase")
    raw = ["65", "NaN", "80", "NaN", "70"]
    imp = ["65", "69", "80", "69", "70"]
    ind = ["0", "1", "0", "1", "0"]
    def col(x, title, vals, hl, c, bg):
        out = t(x + 60, 92, title, 13, NAVY, 700, mono=True)
        for r, v in enumerate(vals):
            y = 102 + r * 34
            on = r in hl
            out += box(x, y, 120, 30, bg if on else "#fff", c if on else "#C9CED4", 4) + t(x + 60, y + 20, v, 14, NAVY, 600 if on else 400, mono=True)
        return out
    b += col(60, "LotFrontage", raw, (1, 3), RED, RED_BG)
    b += line(194, 185, 262, 185) + t(228, 176, "median", 11.5, MUTED)
    b += col(270, "LotFrontage", imp, (1, 3), TEAL, TEAL_BG)
    b += col(420, "LotFrontage_na", ind, (1, 3), GOLD, GOLD_BG)
    b += t(588, 150, "The model now sees", 13, NAVY, 600, anchor="start") + t(588, 170, "the value AND whether", 13, NAVY, 600, anchor="start")
    b += t(588, 190, "it was filled in.", 13, NAVY, 600, anchor="start")
    b += t(380, 288, "Most useful for linear models; trees can often spot an imputed constant on their own.", 12.5, MUTED, italic=True)
    return svg(W, H, b, "Missing indicator alongside an imputed column")


# ── 3. one column, four encodings ──────────────────────────────────────────────
def encodings():
    W, H = 760, 330
    b = heading(W, "One category column, four ways to turn it into numbers")
    rows = ["Chennai", "Delhi", "Chennai", "Mumbai"]
    x0 = 30
    b += t(x0 + 55, 82, "city", 13, NAVY, 700, mono=True)
    for r, v in enumerate(rows):
        b += pill(x0, 92 + r * 40, 110, 32, v, "#fff", "#C9CED4", 13.5, True, 500)
    blocks = [
        ("Ordinal", ["0", "1", "0", "2"], ["city"], "implies an order"),
        ("One-hot", [("1", "0", "0"), ("0", "1", "0"), ("1", "0", "0"), ("0", "0", "1")], ["Che", "Del", "Mum"], "1 column per category"),
        ("Target mean", ["74.5", "61.0", "74.5", "92.3"], ["price"], "uses y: fit on train"),
        ("Frequency", ["0.50", "0.25", "0.50", "0.25"], ["share"], "Delhi = Mumbai (tie)"),
    ]
    x = 170
    widths = [80, 150, 110, 110]
    for (name, vals, heads, note), w in zip(blocks, widths):
        b += t(x + w / 2, 70, name, 13.5, TEAL, 700)
        cw = w / len(heads)
        for j, h in enumerate(heads):
            b += t(x + cw * j + cw / 2, 86, h, 10.5, MUTED, mono=True)
        for r, v in enumerate(vals):
            vv = v if isinstance(v, tuple) else (v,)
            for j, cell in enumerate(vv):
                on = cell == "1" and isinstance(v, tuple)
                b += box(x + cw * j + 2, 94 + r * 40, cw - 4, 28, TEAL_BG if on else NAVY_BG, TEAL if on else NAVY, 4, 1)
                b += t(x + cw * j + cw / 2, 113 + r * 40, cell, 13, NAVY, 600, mono=True)
        b += t(x + w / 2, 268, note, 11.5, GOLD if "train" in note else MUTED, 700 if "train" in note else 400)
        x += w + 22
    b += t(W / 2, 306, "Pick by model type and cardinality — the encoding decides what relationships the model can see.", 12.5, MUTED, italic=True)
    return svg(W, H, b, "Ordinal, one-hot, target and frequency encoding of the same column")


# ── 4. scalers on a column with one outlier ────────────────────────────────────
def scalers():
    W, H = 760, 360
    raw = [20, 22, 25, 27, 30, 32, 35, 120]
    mu, sd = st.mean(raw), st.pstdev(raw)
    q1, med, q3 = 24.25, 28.5, 32.75   # numpy's linear quantiles for this list (what RobustScaler uses)
    rows = [("raw values", raw, (0, 130)),
            ("StandardScaler", [(v - mu) / sd for v in raw], (-1, 3)),   # 120 → 2.6
            ("MinMaxScaler", [(v - 20) / 100 for v in raw], (0, 1)),
            ("RobustScaler", [(v - med) / (q3 - q1) for v in raw], (-2, 12))]
    b = heading(W, "One outlier, three scalers", "seven typical values and one extreme value (120) — watch where the typical values end up")
    for i, (name, vals, (lo, hi)) in enumerate(rows):
        y = 104 + i * 64
        x1, x2 = 190, 720
        b += t(176, y + 5, name, 13.5, NAVY, 700, anchor="end", mono=i > 0)
        b += line(x1, y, x2, y, "#C9CED4", 1.4, arrow=False)
        for tick in (lo, hi):
            tx = x1 + (tick - lo) / (hi - lo) * (x2 - x1)
            b += t(tx, y + 22, f"{tick:g}", 10.5, MUTED, mono=True)
        for k, v in enumerate(vals):
            vx = x1 + (v - lo) / (hi - lo) * (x2 - x1)
            out = k == len(vals) - 1
            b += f'<circle cx="{vx:.1f}" cy="{y}" r="{6 if out else 5}" fill="{RED if out else TEAL}" fill-opacity="{1 if out else .75}"/>'
        typ = [v for v in vals[:-1]]
        b += t(x2, y - 12, f"typical values span {max(typ) - min(typ):.2f}" if i else "", 11, MUTED, anchor="end", italic=True)
    b += t(W / 2, 346, "MinMax squeezes the typical values into 0–0.15; RobustScaler (median & IQR) keeps them spread out.", 12.5, NAVY, 600)
    return svg(W, H, b, "How StandardScaler, MinMaxScaler and RobustScaler treat an outlier")


# ── 5. equal-width vs equal-frequency bins ─────────────────────────────────────
def binning():
    W, H = 760, 300
    vals = [3, 4, 4, 5, 5, 6, 7, 7, 8, 9, 10, 11, 12, 15, 19, 26, 40, 58]
    b = heading(W, "Equal-width vs equal-frequency bins on skewed data", "18 house prices (lakh ₹) — most are small, a few are very large")
    x1, x2 = 60, 720
    sx = lambda v: x1 + v / 60 * (x2 - x1)
    for r, (name, edges, note) in enumerate([
            ("Equal width  (strategy='uniform')", [0, 20, 40, 60], "the bins hold 15, 1 and 2 houses"),
            ("Equal frequency  (strategy='quantile')", [0, 6.5, 11.5, 60], "every bin holds 6 houses")]):
        y = 120 + r * 100
        b += t(x1, y - 34, name, 13.5, NAVY, 700, anchor="start", mono=True)
        for k, (a, c) in enumerate(zip(edges, edges[1:])):
            b += box(sx(a), y - 18, sx(c) - sx(a), 36, [TEAL_BG, GOLD_BG, NAVY_BG][k], [TEAL, GOLD, NAVY][k], 4, 1.2)
        for v in vals:
            b += f'<circle cx="{sx(v):.1f}" cy="{y}" r="4.5" fill="{NAVY}" fill-opacity=".8"/>'
        b += t(x2, y + 36, note, 12, MUTED, anchor="end", italic=True)
    return svg(W, H, b, "Equal-width and equal-frequency binning compared")


# ── 6. leakage: fit on everything vs fit inside the fold ───────────────────────
def leakage_cv():
    W, H = 760, 360
    b = heading(W, "Where you call fit() decides whether your score is honest")
    # wrong lane
    b += t(40, 86, "✗  Leaky", 15, RED, 800, anchor="start")
    b += pill(40, 98, 170, 40, "all rows", RED_BG, RED)
    b += line(212, 118, 250, 118) + pill(254, 98, 200, 40, "scaler.fit(all rows)", RED_BG, RED, 13, True)
    b += line(456, 118, 494, 118) + pill(498, 98, 100, 40, "split", NAVY_BG, NAVY)
    b += line(600, 118, 630, 118) + pill(634, 98, 96, 40, "score", NAVY_BG, NAVY)
    b += t(385, 160, "test rows already shaped the mean/std the model learned from → score too optimistic", 12, RED, 600)
    # right lane
    b += t(40, 196, "✓  Leakage-free (Pipeline inside cross-validation)", 15, TEAL, 800, anchor="start")
    b += pill(40, 232, 120, 40, "split", NAVY_BG, NAVY)
    b += line(162, 252, 198, 232) + line(162, 252, 198, 296)
    b += pill(202, 214, 150, 36, "train fold", TEAL_BG, TEAL, 13.5)
    b += pill(202, 284, 150, 36, "test fold", GOLD_BG, GOLD, 13.5)
    b += line(354, 232, 392, 232) + pill(396, 214, 210, 36, "pipe.fit(train fold)", TEAL_BG, TEAL, 13, True)
    b += line(354, 302, 392, 302) + pill(396, 284, 210, 36, "pipe.predict(test fold)", GOLD_BG, GOLD, 13, True)
    b += path("M501 252 L501 280", gold=True)
    b += t(512, 270, "learned stats", 10.5, GOLD, 700, anchor="start")
    b += line(608, 302, 634, 302) + pill(638, 284, 92, 36, "score", NAVY_BG, NAVY)
    b += t(W / 2, 348, "Repeat for every fold — cross_val_score(pipe, X, y) does this for you.", 12.5, MUTED, italic=True)
    return svg(W, H, b, "Leaky preprocessing versus a pipeline fitted inside each cross-validation fold")


# ── 7. three families of feature selection ─────────────────────────────────────
def selection_methods():
    W, H = 760, 320
    b = heading(W, "Three families of feature selection", "from fastest and model-blind to slowest and model-aware")
    fams = [("Filter", "score each feature alone", ["variance, correlation,", "mutual information"], "fast · ignores the model", TEAL, TEAL_BG),
            ("Embedded", "selection happens while training", ["Lasso zeroes weights,", "tree importances"], "one fit · model-specific", GOLD, GOLD_BG),
            ("Wrapper", "train, compare subsets, repeat", ["RFE, RFECV,", "sequential selection"], "slow · best for small sets", NAVY, NAVY_BG)]
    for i, (n, how, eg, tag, c, bg) in enumerate(fams):
        x = 30 + i * 240
        b += box(x, 78, 220, 200, bg, c, 12)
        b += t(x + 110, 110, n, 20, c, 800) + t(x + 110, 136, how, 12.5, NAVY, 600)
        b += t(x + 110, 176, eg[0], 13, INK) + t(x + 110, 194, eg[1], 13, INK)
        b += t(x + 110, 250, tag, 12, MUTED, 700)
    b += line(60, 300, 700, 300, MUTED, 1.4) + t(380, 316, "more compute, more model-specific", 11, MUTED)
    return svg(W, H, b, "Filter, embedded and wrapper feature selection methods")


# ── 8. RFE loop ────────────────────────────────────────────────────────────────
def rfe_loop():
    W, H = 760, 320
    b = heading(W, "Recursive Feature Elimination works backwards", "start with every feature, drop the weakest, refit — until the target count is reached")
    steps = [(140, 110, "1  fit the model", "on current features"), (470, 110, "2  rank features", "by coef_ or importances"),
             (470, 220, "3  drop the weakest", "step=1 (or a fraction)"), (140, 220, "4  enough left?", "no → go back to 1")]
    for x, y, a, c in steps:
        b += box(x, y, 200, 62, TEAL_BG if a[0] != "4" else GOLD_BG, TEAL if a[0] != "4" else GOLD, 10)
        b += t(x + 100, y + 27, a, 14.5, NAVY, 700) + t(x + 100, y + 47, c, 12, MUTED)
    b += line(342, 141, 466, 141) + line(570, 174, 570, 216) + line(468, 251, 344, 251) + line(240, 218, 240, 176)
    b += t(240, 306, "yes → keep these features", 13, GOLD, 700)
    b += path("M240 284 L240 290", gold=True, arrow=False)
    b += t(620, 300, "RFECV picks the count for you with cross-validation", 12, MUTED, italic=True)
    return svg(W, H, b, "Recursive feature elimination loop")


# ── 9. grid vs random vs Bayesian search ───────────────────────────────────────
def search_strategies():
    W, H = 760, 330
    b = heading(W, "Three ways to search for hyperparameters", "9 trials each on the same 2-parameter space — the gold ring marks the best region")
    import random
    rnd = random.Random(4)
    panels = [("Grid", [(x, y) for x in (0.2, 0.5, 0.8) for y in (0.2, 0.5, 0.8)]),
              ("Random", [(rnd.uniform(.08, .92), rnd.uniform(.08, .92)) for _ in range(9)]),
              ("Bayesian (Optuna)", [(.3, .7), (.75, .25), (.5, .5), (.62, .4), (.68, .33), (.66, .27), (.71, .3), (.64, .31), (.69, .28)])]
    best = (.67, .3)
    for i, (name, pts) in enumerate(panels):
        x0, y0, s = 40 + i * 240, 84, 200
        b += box(x0, y0, s, s, "#fff", "#C9CED4", 6, 1.2)
        b += f'<circle cx="{x0 + best[0] * s}" cy="{y0 + best[1] * s}" r="34" fill="{GOLD_BG}" stroke="{GOLD}" stroke-width="1.6"/>'
        for k, (px, py) in enumerate(pts):
            col = TEAL if i < 2 or k < 3 else NAVY
            b += f'<circle cx="{x0 + px * s:.1f}" cy="{y0 + py * s:.1f}" r="6" fill="{col}" fill-opacity=".85"/>'
            if i == 2 and k < 3:
                b += t(x0 + px * s + 9, y0 + py * s - 6, k + 1, 9.5, MUTED, anchor="start")
        b += t(x0 + s / 2, y0 + s + 22, name, 14.5, NAVY, 700)
        b += t(x0 - 8, y0 + s / 2, "max_depth", 10, MUTED, anchor="middle").replace("<text", f'<text transform="rotate(-90 {x0 - 8} {y0 + s / 2})"', 1)
        b += t(x0 + s / 2, y0 + s + 38, ["fixed lattice — misses the gaps", "covers more distinct values", "later trials cluster near the best"][i], 11.5, MUTED)
    return svg(W, H, b, "Grid search, random search and Bayesian optimisation compared")


# ── 10. bias–variance ──────────────────────────────────────────────────────────
def bias_variance():
    W, H = 760, 340
    b = heading(W, "Underfitting vs overfitting", "train error keeps falling as the model gets more complex; validation error turns back up")
    x0, y0, w, h = 90, 74, 600, 210
    b += line(x0, y0 + h, x0 + w + 10, y0 + h, NAVY, 1.4) + line(x0, y0 + h, x0, y0 - 6, NAVY, 1.4)
    b += t(x0 + w / 2, y0 + h + 30, "model complexity  →", 12.5, MUTED) + t(x0 - 14, y0 + 10, "error", 12.5, MUTED, anchor="end")
    e_tr = [0.12 + 0.78 * 0.83 ** i for i in range(21)]
    e_cv = [tr + 0.06 + 0.0016 * i ** 2 for i, tr in zip(range(21), e_tr)]
    best = min(range(21), key=lambda i: e_cv[i])
    Y = lambda e: y0 + h - e * (h - 10)
    pts = lambda es: " ".join(f"{x0 + i * w / 20:.0f},{Y(v):.0f}" for i, v in enumerate(es))
    b += f'<polyline points="{pts(e_tr)}" fill="none" stroke="{TEAL}" stroke-width="2.6"/>'
    b += f'<polyline points="{pts(e_cv)}" fill="none" stroke="{GOLD}" stroke-width="2.6"/>'
    b += t(x0 + w - 4, y0 + h - 12, "train error", 12.5, TEAL, 700, anchor="end")
    b += t(x0 + w - 4, Y(e_cv[20]) - 10, "validation (CV) error", 12.5, GOLD, 700, anchor="end")
    bx = x0 + best * w / 20
    b += line(bx, y0, bx, y0 + h, MUTED, 1, arrow=False, dash=True)
    b += t(x0 + 3.5 * w / 20, y0 + 24, "UNDERFIT", 12, RED, 800) + t(x0 + 3.5 * w / 20, y0 + 40, "both errors high", 11.5, MUTED)
    b += t(bx, y0 - 2, "sweet spot", 12, NAVY, 800)
    b += t(x0 + 15 * w / 20, y0 + 128, "OVERFIT", 12, RED, 800) + t(x0 + 15 * w / 20, y0 + 144, "big gap between the curves", 11.5, MUTED)
    return svg(W, H, b, "Bias variance trade-off: train and validation error against model complexity")


# ── 11. capstone pipeline map ──────────────────────────────────────────────────
def capstone_pipeline():
    W, H = 760, 330
    b = heading(W, "The capstone pipeline, end to end", "everything inside the dashed box is fitted on the training rows only")
    steps = [("1", "Audit", "drop >80% missing,\nduplicates"), ("2", "Domain\nfeatures", "total_sf, house_age,\nqual × area"),
             ("3", "Preprocess", "impute · cap ·\nrare labels · OHE"), ("4", "SHAP\nselect", "keep features the\nmodel really uses"),
             ("5", "Optuna\ntune", "30 trials of\nLightGBM"), ("6", "Evaluate", "test RMSE, residuals,\nSHAP beeswarm")]
    b += box(256, 76, 488, 196, "none", TEAL, 12, 1.6, dash=True)
    b += t(505, 96, "fit on train only", 12, TEAL, 700)
    for i, (n, name, note) in enumerate(steps):
        x = 22 + i * 124
        hl = 2 <= i <= 4
        b += box(x, 108, 104, 72, TEAL_BG if hl else NAVY_BG, TEAL if hl else NAVY, 10)
        lines_ = name.split("\n")
        for j, ln in enumerate(lines_):
            b += t(x + 52, 140 + j * 18 - (len(lines_) - 1) * 9, ln, 14, NAVY, 700)
        b += f'<circle cx="{x + 12}" cy="{108}" r="11" fill="{GOLD}"/>' + t(x + 12, 112, n, 11.5, "#fff", 800)
        for j, ln in enumerate(note.split("\n")):
            b += t(x + 52, 204 + j * 16, ln, 11, MUTED)
        if i < 5:
            b += line(x + 106, 144, x + 122, 144)
    b += t(W / 2, 300, "Steps 3–5 learn statistics, categories, features and parameters — so the test set must never reach them.", 12.5, NAVY, 600)
    return svg(W, H, b, "Capstone pipeline: audit, domain features, preprocess, SHAP selection, Optuna tuning, evaluation")


DIAGRAMS = {
    "missing-mechanisms": missing_mechanisms, "missing-indicator": missing_indicator, "encodings": encodings,
    "scalers": scalers, "binning": binning, "leakage-cv": leakage_cv, "selection-methods": selection_methods,
    "rfe-loop": rfe_loop, "search-strategies": search_strategies, "bias-variance": bias_variance,
    "capstone-pipeline": capstone_pipeline,
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)
