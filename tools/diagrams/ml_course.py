"""Teaching diagrams for the Machine Learning portal course → assets/lessons/ml/diagrams/*.svg

    python tools/diagrams/ml_course.py

Same palette and helpers as tools/diagrams/python_course.py.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, INK, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "ml" / "diagrams"
RED_BG = "#F8E5E3"
GRID = "#C9CED4"


def pill(x, y, w, h, label, fill=NAVY_BG, stroke=NAVY, size=14, mono=False, weight=600, color=NAVY):
    return box(x, y, w, h, fill, stroke, 8) + t(x + w / 2, y + h / 2 + size * 0.35, label, size, color, weight, mono=mono)


def dot(x, y, r=5, fill=TEAL, op=0.85, stroke=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" fill-opacity="{op}"{s}/>'


def cross(x, y, s=5, color=GOLD):
    return (f'<path d="M{x - s} {y - s}L{x + s} {y + s}M{x - s} {y + s}L{x + s} {y - s}" stroke="{color}" stroke-width="2.4"/>')


# ── 1. three paradigms ─────────────────────────────────────────────────────────
def paradigms():
    W, H = 760, 320
    b = heading(W, "Three ways a machine can learn", "what you give the algorithm decides which kind of learning it is")
    cols = [("Supervised", "examples WITH answers", ["house features → price", "email text → spam / not spam"], "regression · classification", TEAL, TEAL_BG),
            ("Unsupervised", "examples WITHOUT answers", ["customers → segments", "1,000 columns → 2 for a plot"], "clustering · dimensionality reduction", GOLD, GOLD_BG),
            ("Reinforcement", "actions, then rewards", ["game moves → win / lose", "robot steps → reach goal"], "policies · not in this course", NAVY, NAVY_BG)]
    for i, (n, what, eg, tag, c, bg) in enumerate(cols):
        x = 30 + i * 240
        b += box(x, 76, 220, 214, bg, c, 12)
        b += t(x + 110, 108, n, 20, c, 800) + t(x + 110, 132, what, 12.5, NAVY, 700)
        b += t(x + 110, 172, eg[0], 13, INK) + t(x + 110, 194, eg[1], 13, INK)
        b += line(x + 20, 226, x + 200, 226, MUTED, 1, arrow=False)
        b += t(x + 110, 254, tag, 12, MUTED, 700)
    return svg(W, H, b, "Supervised, unsupervised and reinforcement learning")


# ── 2. train / validation / test + k-fold ──────────────────────────────────────
def data_splits():
    W, H = 760, 350
    b = heading(W, "Hold data back so the score means something", "the test set is opened once, at the very end")
    x0, w = 60, 640
    parts = [("train 70%", 0.7, TEAL_BG, TEAL), ("val 15%", 0.15, GOLD_BG, GOLD), ("test 15%", 0.15, RED_BG, RED)]
    x = x0
    for name, f, bg, c in parts:
        b += pill(x, 82, w * f - 4, 40, name, bg, c, 13)
        x += w * f
    b += t(x0, 146, "5-fold cross-validation — every row is used for validation exactly once:", 13, NAVY, 700, anchor="start")
    for r in range(5):
        y = 160 + r * 30
        b += t(x0 - 10, y + 18, f"fold {r + 1}", 11.5, MUTED, anchor="end")
        for c in range(5):
            val = c == r
            b += box(x0 + c * (w * 0.85 / 5), y, w * 0.85 / 5 - 4, 24, GOLD_BG if val else TEAL_BG, GOLD if val else TEAL, 4, 1)
        b += pill(x0 + w * 0.86, y, w * 0.14, 24, "score", NAVY_BG, NAVY, 11)
    b += t(x0 + w * 0.93, 336, "average = CV score", 12, NAVY, 700)
    return svg(W, H, b, "Train, validation and test split, and five-fold cross-validation")


# ── 3. confusion matrix ────────────────────────────────────────────────────────
def confusion():
    W, H = 760, 400
    b = heading(W, "The confusion matrix and the metrics built from it", "100 screened patients · 10 really have the disease")
    x0, y0, c = 170, 100, 120
    b += t(x0 + c, 86, "PREDICTED", 11.5, MUTED, 700) + t(x0 - 70, y0 + c, "ACTUAL", 11.5, MUTED, 700)
    b += t(x0 + c / 2, y0 - 2, "negative", 12, NAVY, 600) + t(x0 + 1.5 * c, y0 - 2, "positive", 12, NAVY, 600)
    b += t(x0 - 10, y0 + c / 2 + 4, "negative", 12, NAVY, 600, anchor="end") + t(x0 - 10, y0 + 1.5 * c + 4, "positive", 12, NAVY, 600, anchor="end")
    cells = [(0, 0, "TN", "85", TEAL_BG, TEAL), (1, 0, "FP", "5", RED_BG, RED), (0, 1, "FN", "2", RED_BG, RED), (1, 1, "TP", "8", TEAL_BG, TEAL)]
    for cx, cy, lab, n, bg, col in cells:
        b += box(x0 + cx * c, y0 + 8 + cy * c, c - 6, c - 6, bg, col, 8)
        b += t(x0 + cx * c + (c - 6) / 2, y0 + 8 + cy * c + 48, lab, 16, col, 800) + t(x0 + cx * c + (c - 6) / 2, y0 + 8 + cy * c + 78, n, 22, NAVY, 700, mono=True)
    lx = 450
    rows = [("Accuracy", "(TP + TN) / all", "93 / 100 = 0.93"), ("Precision", "TP / (TP + FP)", "8 / 13 = 0.62"),
            ("Recall", "TP / (TP + FN)", "8 / 10 = 0.80"), ("F1", "2PR / (P + R)", "= 0.70")]
    for i, (n, f, v) in enumerate(rows):
        y = 118 + i * 54
        b += t(lx, y, n, 14, NAVY, 700, anchor="start") + t(lx, y + 20, f, 12.5, MUTED, anchor="start", mono=True)
        b += t(720, y + 10, v, 13, TEAL, 700, anchor="end", mono=True)
    b += t(W / 2, 384, "High accuracy can hide missed cases — for screening, recall usually matters most.", 12.5, NAVY, 600)
    return svg(W, H, b, "Confusion matrix with accuracy, precision, recall and F1")


# ── 4. least squares ───────────────────────────────────────────────────────────
def ols():
    W, H = 760, 330
    b = heading(W, "Least squares: pick the line with the smallest squared misses", "each dashed segment is a residual  yᵢ − ŷᵢ ; OLS minimises the sum of their squares")
    rnd = random.Random(3)
    x0, y0, w, h = 110, 80, 540, 210
    b += line(x0, y0 + h, x0 + w + 10, y0 + h, NAVY, 1.4) + line(x0, y0 + h, x0, y0 - 6, NAVY, 1.4)
    b += t(x0 + w / 2, y0 + h + 28, "x (e.g. living area)", 12, MUTED) + t(x0 - 12, y0 + 4, "y", 12, MUTED, anchor="end")
    f = lambda xx: 0.2 + 0.6 * xx
    for i in range(12):
        xx = 0.05 + i * 0.083
        yy = f(xx) + rnd.uniform(-0.13, 0.13)
        px, py, ly = x0 + xx * w, y0 + h - yy * h, y0 + h - f(xx) * h
        b += f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{ly:.1f}" stroke="{RED}" stroke-width="1.4" stroke-dasharray="4 3"/>'
        b += dot(px, py, 5.5, NAVY)
    b += line(x0, y0 + h - f(0) * h, x0 + w, y0 + h - f(1) * h, TEAL, 2.6, arrow=False)
    b += t(x0 + 24, y0 + 12, "best-fit line:  ŷ = β₀ + β₁x", 13, TEAL, 700, anchor="start", mono=True)
    return svg(W, H, b, "Ordinary least squares line with residuals")


# ── 5. ridge vs lasso geometry ─────────────────────────────────────────────────
def regularisation():
    W, H = 760, 360
    b = heading(W, "Why Lasso sets coefficients to exactly zero", "loss contours grow from the OLS fit until they first touch the penalty region")
    for i, shape in enumerate(("circle", "diamond")):
        cx, cy, r = 200 + i * 360, 250, 55
        ox, oy = cx + 35, cy - 115                  # unpenalised (OLS) fit
        b += line(cx - 110, cy, cx + 130, cy, GRID, 1.2) + line(cx, cy + 80, cx, cy - 150, GRID, 1.2)
        b += t(cx + 136, cy + 4, "β₁", 12, MUTED, anchor="start") + t(cx + 6, cy - 150, "β₂", 12, MUTED, anchor="start")
        if shape == "circle":
            b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{TEAL_BG}" stroke="{TEAL}" stroke-width="2"/>'
            d = math.hypot(ox - cx, oy - cy)
            touch = (cx + (ox - cx) / d * r, cy + (oy - cy) / d * r)   # nearest point on the circle
        else:
            b += f'<polygon points="{cx},{cy - r} {cx + r},{cy} {cx},{cy + r} {cx - r},{cy}" fill="{GOLD_BG}" stroke="{GOLD}" stroke-width="2"/>'
            touch = (cx, cy - r)                                          # nearest point is the corner
        R = math.hypot(ox - touch[0], oy - touch[1])
        for k, f in enumerate((0.35, 0.68, 1.0)):
            b += f'<circle cx="{ox}" cy="{oy}" r="{R * f:.1f}" fill="none" stroke="{NAVY}" stroke-opacity="{0.45 + k * 0.2:.2f}" stroke-width="1.3"/>'
        b += dot(ox, oy, 4, NAVY) + t(ox + 8, oy - 6, "OLS fit", 11, NAVY, 600, anchor="start")
        b += dot(touch[0], touch[1], 7, RED, 1)
        b += t(cx, 346, "Ridge (L2): circle — both β shrink" if shape == "circle" else "Lasso (L1): diamond — β₁ becomes exactly 0", 13.5, TEAL if shape == "circle" else GOLD, 800)
    return svg(W, H, b, "Ridge circle and lasso diamond constraint regions with loss contours touching them")


# ── 6. sigmoid ─────────────────────────────────────────────────────────────────
def sigmoid():
    W, H = 760, 320
    b = heading(W, "Logistic regression squeezes a score into a probability", "σ(z) = 1 / (1 + e⁻ᶻ) — then a threshold turns the probability into a class")
    x0, y0, w, h = 100, 80, 560, 190
    b += line(x0, y0 + h, x0 + w + 10, y0 + h, NAVY, 1.4) + line(x0 + w / 2, y0 + h, x0 + w / 2, y0 - 8, GRID, 1.2, arrow=False)
    pts = " ".join(f"{x0 + i * w / 100:.1f},{y0 + h - h / (1 + math.exp(-((i - 50) / 8.5))):.1f}" for i in range(101))
    b += f'<polyline points="{pts}" fill="none" stroke="{TEAL}" stroke-width="2.8"/>'
    b += line(x0, y0 + h / 2, x0 + w, y0 + h / 2, GOLD, 1.4, arrow=False, dash=True)
    b += t(x0 + w + 4, y0 + h / 2 + 4, "0.5", 12, GOLD, 700, anchor="start") + t(x0 - 8, y0 + 4, "1", 12, MUTED, anchor="end") + t(x0 - 8, y0 + h + 4, "0", 12, MUTED, anchor="end")
    b += t(x0 + w / 2, y0 + h + 26, "z = β₀ + β₁x₁ + …   (0 here)", 12, MUTED, mono=True)
    b += t(x0 + 110, y0 + h - 40, "p < 0.5 → class 0", 13, NAVY, 700) + t(x0 + w - 110, y0 + 34, "p ≥ 0.5 → class 1", 13, NAVY, 700)
    b += t(x0 + w - 110, y0 + 52, "(0.5 is only the default threshold)", 11.5, MUTED)
    return svg(W, H, b, "Sigmoid curve mapping a linear score to a probability with a 0.5 threshold")


# ── 7. a small decision tree ───────────────────────────────────────────────────
def decision_tree():
    W, H = 760, 340
    b = heading(W, "A decision tree is a stack of yes/no questions", "each split is chosen to make the groups below it as pure as possible (lowest Gini)")
    b += pill(290, 78, 180, 44, "income > ₹50,000?", GOLD_BG, GOLD, 13.5)
    b += line(330, 122, 190, 168) + line(430, 122, 570, 168)
    b += t(240, 146, "no", 12, MUTED, 700) + t(520, 146, "yes", 12, MUTED, 700)
    b += pill(100, 170, 180, 44, "age < 35?", GOLD_BG, GOLD, 13.5)
    b += pill(480, 170, 180, 44, "existing loan?", GOLD_BG, GOLD, 13.5)
    for x, lab, n, ok in [(40, "reject", "Gini 0.12", False), (210, "review", "Gini 0.38", None), (420, "approve", "Gini 0.05", True), (590, "review", "Gini 0.41", None)]:
        bg, c = (TEAL_BG, TEAL) if ok else ((RED_BG, RED) if ok is False else (NAVY_BG, NAVY))
        b += pill(x, 262, 130, 40, lab, bg, c, 13.5) + t(x + 65, 320, n, 11, MUTED, mono=True)
    b += line(150, 214, 105, 260) + line(230, 214, 275, 260) + line(530, 214, 485, 260) + line(610, 214, 655, 260)
    return svg(W, H, b, "A small decision tree with questions at nodes and decisions at leaves")


# ── 8. bagging vs boosting ─────────────────────────────────────────────────────
def bagging_boosting():
    W, H = 760, 340
    b = heading(W, "Bagging trains trees side by side; boosting trains them in a line")
    b += t(190, 84, "Bagging (Random Forest)", 15, TEAL, 800)
    for i in range(4):
        y = 100 + i * 44
        b += pill(40, y, 130, 32, f"bootstrap {i + 1}", "#fff", GRID, 12, weight=500)
        b += line(172, y + 16, 206, y + 16) + pill(210, y, 110, 32, f"tree {i + 1}", TEAL_BG, TEAL, 12.5)
        b += line(322, y + 16, 350, 168, TEAL, 1.2)
    b += pill(312, 284, 120, 34, "average / vote", NAVY_BG, NAVY, 12.5)
    b += path("M352 172 L370 280", TEAL, 1.2)
    b += t(190, 336, "independent trees → lower variance", 12, MUTED, italic=True)
    b += t(590, 84, "Boosting (GBM, XGBoost)", 15, GOLD, 800)
    for i in range(4):
        y = 100 + i * 50
        b += pill(520, y, 140, 34, f"tree {i + 1}", GOLD_BG, GOLD, 12.5)
        if i < 3:
            b += line(590, y + 34, 590, y + 48, GOLD, 1.6)
            b += t(600, y + 46, "fits the errors left so far", 10.5, MUTED, anchor="start")
    b += t(590, 336, "each tree corrects the last → lower bias", 12, MUTED, italic=True)
    return svg(W, H, b, "Bagging trains trees in parallel on bootstrap samples; boosting trains them sequentially on remaining errors")


# ── 9. SVM margin ──────────────────────────────────────────────────────────────
def svm_margin():
    W, H = 760, 340
    b = heading(W, "A support vector machine finds the widest street between the classes", "only the circled points (support vectors) decide where the street goes")
    cx, cy = 380, 205
    ang = math.radians(-35)
    ux, uy = math.cos(ang), math.sin(ang)        # along the boundary
    nx, ny = -uy, ux                              # normal
    L, m = 175, 48
    for off, col, d in ((0, NAVY, False), (m, GRID, True), (-m, GRID, True)):
        x1, y1 = cx - ux * L + nx * off, cy - uy * L + ny * off
        x2, y2 = cx + ux * L + nx * off, cy + uy * L + ny * off
        b += line(x1, y1, x2, y2, col, 2.4 if off == 0 else 1.6, arrow=False, dash=d)
    rnd = random.Random(7)
    for side, col in ((1, TEAL), (-1, GOLD)):
        for _ in range(16):
            a, d = rnd.uniform(-160, 160), rnd.uniform(m + 18, m + 95)
            x, y = cx + ux * a + nx * d * side, cy + uy * a + ny * d * side
            if not (40 < x < W - 40 and 84 < y < H - 16):
                continue
            b += dot(x, y, 6, col) if side == 1 else cross(x, y, 6, col)
        for a in (-60, 70):
            x, y = cx + ux * a + nx * m * side, cy + uy * a + ny * m * side
            b += (dot(x, y, 6, col) if side == 1 else cross(x, y, 6, col)) + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="none" stroke="{NAVY}" stroke-width="1.6"/>'
    mx, my = cx + ux * 150, cy + uy * 150
    b += line(mx, my, mx + nx * m, my + ny * m, RED, 1.6) + line(mx + nx * m, my + ny * m, mx, my, RED, 1.6)
    b += t(mx + nx * m / 2 + 12, my + ny * m / 2 + 4, "margin", 12, RED, 700, anchor="start")
    return svg(W, H, b, "Maximum-margin hyperplane with support vectors on the margin lines")


# ── 10. KNN ────────────────────────────────────────────────────────────────────
def knn():
    W, H = 760, 330
    b = heading(W, "K-nearest neighbours: the answer depends on K", "the new point ★ takes the majority class of its K closest training points")
    qx, qy = 380, 200
    pts = [(-30, -20, "T"), (25, 30, "G"), (40, -25, "G"), (-55, 40, "T"), (70, 10, "T"), (-80, -50, "T"), (100, -70, "T"), (-20, 90, "T"), (110, 70, "T"), (-120, 15, "G"), (130, -10, "T"), (-100, -95, "G")]
    for r, lab, col in ((49, "K = 3 → gold wins (2 of 3)", GOLD), (104, "K = 7 → teal wins (5 of 7)", TEAL)):
        b += f'<circle cx="{qx}" cy="{qy}" r="{r}" fill="none" stroke="{col}" stroke-width="1.6" stroke-dasharray="6 5"/>'
    for dx, dy, c in pts:
        b += dot(qx + dx, qy + dy, 6.5, TEAL) if c == "T" else cross(qx + dx, qy + dy, 6.5, GOLD)
    b += t(qx, qy + 7, "★", 22, NAVY, 800)
    b += t(80, 110, "K = 3 → 2 gold, 1 teal", 13, GOLD, 700, anchor="start") + t(80, 132, "→ predict gold", 13, GOLD, 700, anchor="start")
    b += t(560, 110, "K = 7 → 5 teal, 2 gold", 13, TEAL, 700, anchor="start") + t(560, 132, "→ predict teal", 13, TEAL, 700, anchor="start")
    b += t(W / 2, 318, "Small K follows noise; large K smooths it out. Scale features first — distance decides everything.", 12.5, MUTED, italic=True)
    return svg(W, H, b, "K nearest neighbours with K equal to 3 and 7 giving different predictions")


# ── 11. k-means ────────────────────────────────────────────────────────────────
def kmeans():
    W, H = 760, 320
    b = heading(W, "K-means repeats two steps until nothing moves", "assign each point to its nearest centre, then move each centre to the mean of its points")
    rnd = random.Random(5)
    blobs = [((0.28, 0.35), TEAL), ((0.72, 0.32), GOLD), ((0.5, 0.75), NAVY)]
    pts = [(cx + rnd.gauss(0, 0.07), cy + rnd.gauss(0, 0.07), c) for (cx, cy), c in blobs for _ in range(14)]
    starts = [(0.4, 0.5), (0.55, 0.45), (0.45, 0.6)]
    for p, (title, centres, coloured) in enumerate([("1  random start", starts, False), ("2  assign", starts, True), ("3  update → repeat", [b_[0] for b_ in blobs], True)]):
        x0, y0, s = 30 + p * 245, 78, 210
        b += box(x0, y0, s, s, "#fff", GRID, 6, 1.2) + t(x0 + s / 2, y0 + s + 22, title, 13.5, NAVY, 700)
        for x, y, c in pts:
            if coloured and p == 1:
                d = [math.dist((x, y), cc) for cc in centres]
                c = [TEAL, GOLD, NAVY][d.index(min(d))]
            b += dot(x0 + x * s, y0 + y * s, 4, c if coloured else MUTED, 0.75)
        for (cx, cy), col in zip(centres, [TEAL, GOLD, NAVY]):
            b += cross(x0 + cx * s, y0 + cy * s, 8, RED) + f'<circle cx="{x0 + cx * s:.1f}" cy="{y0 + cy * s:.1f}" r="11" fill="none" stroke="{col}" stroke-width="2"/>'
    return svg(W, H, b, "K-means: random centres, assignment step and update step")


# ── 12. DBSCAN point types ─────────────────────────────────────────────────────
def dbscan():
    W, H = 760, 320
    b = heading(W, "DBSCAN labels every point core, border or noise", "eps = the circle radius · min_samples = 4 (a point counts itself)")
    core = [(300, 180), (330, 160), (345, 195), (320, 200), (365, 170)]
    border = (412, 150)
    noise = (560, 230)
    for x, y in core + [border]:
        pass
    b += f'<circle cx="300" cy="180" r="52" fill="{TEAL_BG}" fill-opacity=".55" stroke="{TEAL}" stroke-dasharray="5 4"/>'
    b += f'<circle cx="{border[0]}" cy="{border[1]}" r="52" fill="none" stroke="{GOLD}" stroke-dasharray="5 4"/>'
    b += f'<circle cx="{noise[0]}" cy="{noise[1]}" r="52" fill="none" stroke="{RED}" stroke-dasharray="5 4"/>'
    for x, y in core:
        b += dot(x, y, 7, TEAL, 1)
    b += dot(*border, 7, GOLD, 1) + dot(*noise, 7, RED, 1)
    b += t(170, 120, "core point", 13.5, TEAL, 800) + t(170, 140, "≥ 4 points within eps", 12, MUTED)
    b += t(470, 100, "border point", 13.5, GOLD, 800, anchor="start") + t(470, 120, "near a core point, too few of its own", 12, MUTED, anchor="start")
    b += t(620, 230, "noise (−1)", 13.5, RED, 800, anchor="start") + t(620, 250, "near nothing", 12, MUTED, anchor="start")
    b += t(W / 2, 306, "Clusters grow outward from core points; noise is never forced into a cluster.", 12.5, MUTED, italic=True)
    return svg(W, H, b, "DBSCAN core, border and noise points with their eps neighbourhoods")


# ── 13. CV schemes ─────────────────────────────────────────────────────────────
def cv_schemes():
    W, H = 760, 360
    b = heading(W, "Pick the cross-validation that matches how your data was made")
    rows = [("KFold", "rows are independent", None), ("StratifiedKFold", "classification: same class mix in every fold", "strat"),
            ("TimeSeriesSplit", "time order: always train on the past", "time"), ("GroupKFold", "one customer's rows stay in one fold", "group")]
    x0, w = 210, 500
    for r, (name, why, kind) in enumerate(rows):
        y = 74 + r * 70
        b += t(x0 - 14, y + 18, name, 13.5, NAVY, 700, anchor="end", mono=True) + t(x0 - 14, y + 36, why, 10.5, MUTED, anchor="end")
        if kind == "time":
            for k in range(4):
                tr = (k + 1) * w / 5
                b += box(x0, y + k * 12, tr - 2, 9, TEAL_BG, TEAL, 2, 1) + box(x0 + tr, y + k * 12, w / 5 - 2, 9, GOLD_BG, GOLD, 2, 1)
            continue
        for k in range(3):
            for c in range(5):
                val = c == k
                fill, stroke = (GOLD_BG, GOLD) if val else (TEAL_BG, TEAL)
                b += box(x0 + c * w / 5, y + k * 15, w / 5 - 3, 11, fill, stroke, 2, 1)
                if kind == "strat":
                    b += f'<rect x="{x0 + c * w / 5 + w / 5 - 18}" y="{y + k * 15 + 2}" width="12" height="7" fill="{RED}" fill-opacity=".55"/>'
                if kind == "group":
                    b += t(x0 + c * w / 5 + (w / 5 - 3) / 2, y + k * 15 + 9.5, f"cust {'ABCDE'[c]}", 8.5, NAVY, 600, mono=True)
    b += t(x0 + w / 2, 352, "teal = train · gold = validation · red sliver = rare class kept in every fold", 11.5, MUTED, italic=True)
    return svg(W, H, b, "KFold, StratifiedKFold, TimeSeriesSplit and GroupKFold compared")


# ── 14. ML lifecycle ───────────────────────────────────────────────────────────
def lifecycle():
    W, H = 760, 290
    b = heading(W, "A model's life does not end at deployment", "monitoring closes the loop — when performance drifts, go back to the data")
    steps = ["Frame the\nproblem", "Collect &\nsplit data", "Pipeline &\ntrain", "Evaluate vs\nbaseline", "Serve\n(API / batch)", "Monitor\ndrift"]
    w, gap, y = 104, 20, 110
    x0 = (W - (6 * w + 5 * gap)) / 2
    for i, st in enumerate(steps):
        x = x0 + i * (w + gap)
        b += box(x, y, w, 58, TEAL_BG if i < 4 else GOLD_BG, TEAL if i < 4 else GOLD, 10)
        for j, ln in enumerate(st.split("\n")):
            b += t(x + w / 2, y + 25 + j * 17, ln, 12.5, NAVY, 700)
        if i < 5:
            b += line(x + w + 2, y + 29, x + w + gap - 2, y + 29)
    xa, xb = x0 + 5 * (w + gap) + w / 2, x0 + 1 * (w + gap) + w / 2
    b += path(f"M{xa} {y + 60} C {xa} {y + 130}, {xb} {y + 130}, {xb} {y + 62}", GOLD, 1.8, gold=True)
    b += t((xa + xb) / 2, y + 128, "drift detected → retrain on fresh data", 12.5, GOLD, 700)
    return svg(W, H, b, "Machine learning project lifecycle from framing to monitoring, with a retraining loop")


DIAGRAMS = {"paradigms": paradigms, "data-splits": data_splits, "confusion-matrix": confusion, "ols": ols,
            "regularisation": regularisation, "sigmoid": sigmoid, "decision-tree": decision_tree,
            "bagging-boosting": bagging_boosting, "svm-margin": svm_margin, "knn": knn, "kmeans": kmeans,
            "dbscan": dbscan, "cv-schemes": cv_schemes, "lifecycle": lifecycle}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)
