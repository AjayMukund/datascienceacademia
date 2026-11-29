"""Teaching diagrams and charts for the Data Visualization portal course.

    python tools/diagrams/dataviz_course.py            SVG diagrams  → assets/lessons/dataviz/diagrams/
    python tools/diagrams/dataviz_course.py --charts   real charts   → assets/lessons/dataviz/charts/
(Screenshots of the running Dash apps are made separately, from the lesson code, with Playwright.)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, INK, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)
from powerbi_course import pill  # noqa: E402
from aws_course import card  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "dataviz" / "diagrams"
GRID = "#C9CED4"


# ── 1. question → chart ────────────────────────────────────────────────────────────────────────────────
def chart_chooser():
    W, H = 800, 420
    b = heading(W, "Start from the question, not the chart", "Six questions cover most charts you will ever draw")
    items = [("Compare amounts", "sorted bar", "bar"), ("Change over time", "line", "line"),
             ("Distribution", "histogram · box · violin", "hist"), ("Relationship", "scatter", "scatter"),
             ("Part of a whole", "stacked bar (pie ≤ 5 slices)", "stack"), ("Where?", "choropleth · bubble map", "map")]
    for i, (q, ans, kind) in enumerate(items):
        x, y = 24 + (i % 3) * 256, 78 + (i // 3) * 166
        b += box(x, y, 240, 150, "#fff", GRID, 10)
        b += t(x + 14, y + 26, q, 14, NAVY, 800, anchor="start")
        b += t(x + 14, y + 140, ans, 12, TEAL, 700, anchor="start")
        gx, gy = x + 40, y + 42          # glyph area 160 × 78
        if kind == "bar":
            for j, v in enumerate([70, 52, 38, 22]):
                b += f'<rect x="{gx}" y="{gy + j * 19}" width="{v * 2.2}" height="13" fill="{GOLD if j == 0 else TEAL}" rx="2"/>'
        elif kind == "line":
            pts = [(0, 60), (25, 48), (50, 52), (75, 34), (100, 38), (125, 18), (150, 10)]
            b += path("M" + " L".join(f"{gx + px},{gy + py}" for px, py in pts), TEAL, 3, arrow=False)
            b += line(gx, gy + 74, gx + 160, gy + 74, GRID, 1, arrow=False)
        elif kind == "hist":
            for j, v in enumerate([10, 24, 44, 62, 50, 30, 14, 6]):
                b += f'<rect x="{gx + j * 20}" y="{gy + 74 - v}" width="18" height="{v}" fill="{TEAL}"/>'
        elif kind == "scatter":
            import random
            r = random.Random(4)
            for _ in range(28):
                u = r.random()
                b += f'<circle cx="{gx + 6 + u * 148:.0f}" cy="{gy + 70 - u * 58 + r.gauss(0, 7):.0f}" r="4" fill="{TEAL}" opacity=".8"/>'
        elif kind == "stack":
            for j, parts in enumerate([(30, 20, 14), (24, 26, 10), (18, 22, 24)]):
                xx = gx
                for k, v in enumerate(parts):
                    b += f'<rect x="{xx}" y="{gy + 4 + j * 24}" width="{v * 2.4}" height="17" fill="{[NAVY, TEAL, GOLD][k]}"/>'
                    xx += v * 2.4
        else:
            shapes = [("M0,10 L50,0 L70,30 L40,50 L5,40Z", .9), ("M50,0 L110,8 L100,42 L70,30Z", .45),
                      ("M40,50 L70,30 L100,42 L120,70 L60,76Z", .7), ("M110,8 L160,20 L150,60 L120,70 L100,42Z", .25)]
            for d, op in shapes:
                b += f'<path transform="translate({gx},{gy})" d="{d}" fill="{TEAL}" fill-opacity="{op}" stroke="#fff" stroke-width="2"/>'
    return svg(W, H, b, "Six common questions and the chart that answers each: compare amounts with a sorted bar, change over time with a line, "
                        "distribution with a histogram, relationship with a scatter, part of a whole with a stacked bar, and where with a map")


# ── 2. axes-level vs figure-level seaborn ─────────────────────────────────────────────────────────────
def seaborn_levels():
    W, H = 800, 360
    b = heading(W, "Two kinds of seaborn function", "Axes-level functions draw into one ax; figure-level functions build a whole grid of them")
    b += box(24, 76, 360, 250, NAVY_BG, NAVY, 10) + t(204, 102, "Axes-level", 15, NAVY, 800)
    for i, (fn, kind) in enumerate([("scatterplot · lineplot", "relational"), ("histplot · kdeplot · ecdfplot", "distribution"),
                                    ("boxplot · violinplot · barplot", "categorical"), ("heatmap · regplot", "matrix / regression")]):
        b += t(44, 136 + i * 30, fn, 12.5, INK, anchor="start", mono=True) + t(364, 136 + i * 30, kind, 11, MUTED, anchor="end")
    b += box(44, 262, 320, 48, "#fff", GRID, 6) + t(204, 284, "sns.histplot(data=df, x='tip', ax=ax)", 12, NAVY, 600, mono=True)
    b += t(204, 302, "you make fig, ax — seaborn fills that one ax", 11, MUTED)
    b += box(416, 76, 360, 250, TEAL_BG, TEAL, 10) + t(596, 102, "Figure-level", 15, NAVY, 800)
    for i, (fn, kind) in enumerate([("relplot", "→ scatterplot / lineplot"), ("displot", "→ histplot / kdeplot / ecdfplot"),
                                    ("catplot", "→ boxplot / violinplot / …"), ("pairplot · jointplot", "→ PairGrid / JointGrid")]):
        b += t(436, 136 + i * 30, fn, 12.5, INK, anchor="start", mono=True) + t(756, 136 + i * 30, kind, 11, MUTED, anchor="end")
    b += box(436, 262, 320, 48, "#fff", GRID, 6) + t(596, 284, "g = sns.displot(df, x='tip', col='day')", 12, NAVY, 600, mono=True)
    b += t(596, 302, "returns a FacetGrid — one panel per day", 11, MUTED)
    b += t(W / 2, 348, "Figure-level functions ignore ax= — size them with height= and aspect=, not figsize.", 12.5, RED, 600)
    return svg(W, H, b, "Axes-level seaborn functions draw into one Matplotlib Axes; figure-level functions relplot, displot, catplot and pairplot build a FacetGrid of panels")


# ── 3. a Plotly figure is data + layout ────────────────────────────────────────────────────────────────
def plotly_figure():
    W, H = 800, 360
    b = heading(W, "Every Plotly chart is one go.Figure", "Plotly Express builds it for you; graph_objects lets you build or edit it piece by piece")
    b += box(24, 84, 230, 90, GOLD_BG, GOLD, 10) + t(139, 110, "px.scatter(df, x=…, y=…,", 12, NAVY, 600, mono=True)
    b += t(139, 130, "color='continent')", 12, NAVY, 600, mono=True) + t(139, 158, "one call, tidy DataFrame", 11.5, MUTED)
    b += box(24, 214, 230, 90, NAVY_BG, NAVY, 10) + t(139, 240, "go.Figure()", 12, NAVY, 600, mono=True)
    b += t(139, 260, ".add_trace(go.Bar(…))", 12, NAVY, 600, mono=True) + t(139, 288, "full control, trace by trace", 11.5, MUTED)
    b += line(256, 129, 318, 180) + line(256, 259, 318, 210)
    b += box(322, 70, 454, 260, "#fff", NAVY, 10) + t(549, 96, "fig  (go.Figure)", 14, NAVY, 800, mono=True)
    b += box(342, 110, 200, 200, TEAL_BG, TEAL, 8) + t(442, 132, "fig.data", 13, NAVY, 800, mono=True)
    for i, tr in enumerate(["Scatter  (Asia)", "Scatter  (Europe)", "Bar  (volume)", "…one trace per series"]):
        b += pill(354, 146 + i * 38, 176, 30, tr, "#fff", TEAL, 11.5, weight=500, color=INK)
    b += box(556, 110, 200, 200, NAVY_BG, NAVY, 8) + t(656, 132, "fig.layout", 13, NAVY, 800, mono=True)
    for i, tr in enumerate(["title · template", "xaxis · yaxis · yaxis2", "legend · hovermode", "annotations · shapes"]):
        b += pill(568, 146 + i * 38, 176, 30, tr, "#fff", NAVY, 11.5, weight=500, color=INK)
    b += t(W / 2, 352, "fig.update_traces(...) edits fig.data · fig.update_layout(...) edits fig.layout — on px and go figures alike", 12.5, NAVY, 600)
    return svg(W, H, b, "A Plotly figure holds data, a list of traces, and layout, the title, axes, legend and annotations; px and graph_objects both produce it")


# ── 4. how a Dash app works ────────────────────────────────────────────────────────────────────────────
def dash_architecture():
    W, H = 800, 380
    b = heading(W, "What happens inside a Dash app", "Python on the server, React in the browser — Dash writes the JavaScript for you")
    b += box(24, 76, 330, 270, NAVY_BG, NAVY, 12) + t(189, 102, "Your app.py  (Flask server)", 14, NAVY, 800)
    b += box(44, 120, 290, 92, "#fff", NAVY, 8) + t(189, 142, "app.layout", 13, NAVY, 800, mono=True)
    b += t(189, 164, "html.Div · html.H1  (page structure)", 11.5, INK) + t(189, 184, "dcc.Dropdown · dcc.Graph  (widgets)", 11.5, INK)
    b += t(189, 202, "→ what the page looks like", 11, MUTED, italic=True)
    b += box(44, 226, 290, 100, "#fff", GOLD, 8) + t(189, 248, "@callback functions", 13, NAVY, 800, mono=True)
    b += t(189, 270, "Input('year', 'value')", 11.5, INK, mono=True) + t(189, 290, "→ Output('chart', 'figure')", 11.5, INK, mono=True)
    b += t(189, 314, "→ how the page reacts", 11, MUTED, italic=True)
    b += box(446, 76, 330, 270, TEAL_BG, TEAL, 12) + t(611, 102, "Browser", 14, NAVY, 800)
    b += box(466, 120, 290, 120, "#fff", TEAL, 8)
    b += box(482, 134, 120, 24, "#fff", GRID, 4) + t(492, 151, "2007  ▾", 11.5, INK, anchor="start")
    for j, v in enumerate([60, 42, 72, 30, 52]):
        b += f'<rect x="{490 + j * 46}" y="{226 - v}" width="30" height="{v}" fill="{TEAL}" opacity=".8"/>'
    b += t(611, 266, "user picks 2007 in the dropdown", 11.5, INK) + t(611, 286, "→ the chart redraws, no page reload", 11.5, INK)
    b += line(356, 150, 444, 150, gold=True) + t(400, 140, "1 layout as JSON", 10.5, GOLD, 700)
    b += line(444, 236, 356, 270) + t(408, 238, "2 new value", 10.5, NAVY, 700)
    b += line(356, 300, 444, 300, gold=True) + t(400, 292, "3 new figure", 10.5, GOLD, 700)
    b += t(W / 2, 370, "Each interaction is one HTTP request to the server: Dash calls your function and sends back only what changed.", 12.5, NAVY, 600)
    return svg(W, H, b, "A Dash app: the Flask server sends the layout to the browser; when the user changes an input the browser sends the value, "
                        "the server runs the callback and returns the new figure")


# ── 5. callbacks: Input, State, Output ─────────────────────────────────────────────────────────────────
def callback_flow():
    W, H = 800, 340
    b = heading(W, "Input fires the callback, State only comes along", "@callback(Output(...), Input(...), State(...))")
    rows = [("Input('continent', 'value')", "fires on every change", TEAL_BG, TEAL, True),
            ("Input('submit', 'n_clicks')", "fires on every click", TEAL_BG, TEAL, True),
            ("State('search', 'value')", "read, never fires", GOLD_BG, GOLD, False)]
    for i, (lab, note, bg, c, fires) in enumerate(rows):
        y = 84 + i * 66
        b += box(24, y, 250, 46, bg, c, 8) + t(149, y + 22, lab, 12, NAVY, 700, mono=True) + t(149, y + 38, note, 10.5, MUTED)
        b += line(276, y + 23, 334, 150 + (i - 1) * 24, NAVY if fires else GOLD, 1.8, dash=not fires, gold=not fires)
    b += box(338, 104, 210, 130, "#fff", NAVY, 10) + t(443, 130, "def update(", 12.5, NAVY, 700, mono=True)
    b += t(443, 152, "continent, n_clicks,", 12, INK, mono=True) + t(443, 172, "search):", 12, INK, mono=True)
    b += t(443, 198, "…", 12, INK, mono=True) + t(443, 220, "return fig, text", 12, NAVY, 700, mono=True)
    b += line(550, 150, 600, 126) + line(550, 190, 600, 216)
    b += box(604, 100, 172, 46, TEAL_BG, TEAL, 8) + t(690, 128, "Output('chart', 'figure')", 10.5, NAVY, 700, mono=True)
    b += box(604, 190, 172, 46, TEAL_BG, TEAL, 8) + t(690, 218, "Output('stats', 'children')", 10.5, NAVY, 700, mono=True)
    b += t(W / 2, 290, "Arguments arrive in the same order as the Inputs and States are listed; return values in the order of the Outputs.", 12.5, NAVY, 600)
    b += t(W / 2, 314, "Typing in the search box does nothing until Submit is clicked — that is what State is for.", 12, MUTED)
    return svg(W, H, b, "A callback with two Inputs that trigger it and one State that is passed in without triggering, returning two Outputs")


# ── 6. multi-page apps ─────────────────────────────────────────────────────────────────────────────────
def multipage():
    W, H = 800, 340
    b = heading(W, "Multi-page Dash: one file per page", "Dash(__name__, use_pages=True) reads every file in pages/ and builds the routes")
    tree = [("my_dashboard/", 0, NAVY), ("app.py", 1, GOLD), ("pages/", 1, NAVY), ("overview.py", 2, TEAL), ("sales.py", 2, TEAL),
            ("analytics.py", 2, TEAL), ("assets/style.css", 1, MUTED)]
    b += box(24, 76, 250, 236, "#fff", GRID, 10)
    for i, (n, lvl, c) in enumerate(tree):
        b += t(44 + lvl * 26, 108 + i * 28, ("└ " if lvl else "") + n, 13, c, 700 if c != MUTED else 400, anchor="start", mono=True)
    routes = [("overview.py", "register_page(__name__, path='/')", "/"), ("sales.py", "register_page(__name__)", "/sales"),
              ("analytics.py", "register_page(__name__)", "/analytics")]
    for i, (f, call, url) in enumerate(routes):
        y = 84 + i * 58
        b += box(300, y, 300, 44, TEAL_BG, TEAL, 8) + t(450, y + 19, f, 12, NAVY, 800, mono=True) + t(450, y + 36, call, 10.5, INK, mono=True)
        b += line(602, y + 22, 650, y + 22) + pill(654, y + 8, 122, 28, url, "#fff", NAVY, 13, mono=True)
    b += box(300, 262, 476, 50, GOLD_BG, GOLD, 8)
    b += t(538, 283, "app.py: navbar from dash.page_registry + dash.page_container", 12, NAVY, 700, mono=True)
    b += t(538, 302, "page_container is where the current page's layout appears", 11, MUTED)
    return svg(W, H, b, "A multi-page Dash project: app.py plus a pages folder; each page file registers a URL path and app.py shows the current page in page_container")


# ── 7. deploying ───────────────────────────────────────────────────────────────────────────────────────
def deploy():
    W, H = 800, 360
    b = heading(W, "From your laptop to a public URL", "Same app.py, two free hosts")
    b += card(24, 120, 180, 110, "GitHub repo", "app.py · requirements.txt\nserver = app.server", "#fff", NAVY)
    b += line(206, 150, 262, 110) + line(206, 200, 262, 250)
    b += box(266, 72, 510, 118, NAVY_BG, NAVY, 10) + t(286, 98, "Render  (Web Service)", 14, NAVY, 800, anchor="start")
    for i, (k, v) in enumerate([("Build", "pip install -r requirements.txt"), ("Start", "gunicorn app:server"), ("Port", "Render sets $PORT — gunicorn binds to it")]):
        b += t(286, 124 + i * 22, k, 12, TEAL, 700, anchor="start") + t(340, 124 + i * 22, v, 12, INK, anchor="start", mono=True)
    b += t(760, 98, "free plan sleeps after 15 min idle", 11, RED, 600, anchor="end")
    b += box(266, 206, 510, 118, TEAL_BG, TEAL, 10) + t(286, 232, "Hugging Face Space  (Docker SDK)", 14, NAVY, 800, anchor="start")
    for i, (k, v) in enumerate([("README", "sdk: docker  (YAML front matter)"), ("Docker", "FROM python:3.11-slim … pip install"), ("Start", "gunicorn app:server -b 0.0.0.0:7860")]):
        b += t(286, 258 + i * 22, k, 12, TEAL, 700, anchor="start") + t(352, 258 + i * 22, v, 12, INK, anchor="start", mono=True)
    b += t(W / 2, 350, "gunicorn needs the Flask object: add server = app.server below app = Dash(__name__).", 12.5, NAVY, 600)
    return svg(W, H, b, "Deploying a Dash app from a GitHub repository to Render with gunicorn, or to a Hugging Face Space with the Docker SDK on port 7860")


# ── 8. wireframes ──────────────────────────────────────────────────────────────────────────────────────
def wireframes():
    W, H = 800, 380
    b = heading(W, "Two layouts that work for most dashboards", "Sketch one on paper before writing any Dash code")

    def frame(x, title, cells):
        o = t(x + 180, 92, title, 14, NAVY, 800) + box(x, 104, 360, 240, "#fff", NAVY, 8)
        for cx, cy, cw, ch, lab, kind in cells:
            fill, stroke = {"kpi": (GOLD_BG, GOLD), "filter": (NAVY_BG, NAVY), "chart": (TEAL_BG, TEAL)}[kind]
            o += box(x + cx, 104 + cy, cw, ch, fill, stroke, 6) + t(x + cx + cw / 2, 104 + cy + ch / 2 + 5, lab, 12, NAVY, 700)
        return o
    b += frame(24, "A — KPIs, then detail", [(12, 12, 104, 50, "KPI 1", "kpi"), (128, 12, 104, 50, "KPI 2", "kpi"), (244, 12, 104, 50, "KPI 3", "kpi"),
                                             (12, 74, 336, 82, "Primary wide chart", "chart"), (12, 168, 162, 60, "Chart B", "chart"),
                                             (186, 168, 162, 60, "Chart C", "chart")])
    b += frame(416, "B — compare side by side", [(12, 12, 162, 40, "Filter", "filter"), (186, 12, 162, 40, "Filter", "filter"),
                                                (12, 64, 162, 76, "Chart A", "chart"), (186, 64, 162, 76, "Chart B", "chart"),
                                                (12, 152, 162, 76, "Chart C", "chart"), (186, 152, 162, 76, "Chart D", "chart")])
    b += t(W / 2, 368, "Most important number top-left · filters in one place · detail at the bottom", 12.5, NAVY, 600)
    return svg(W, H, b, "Two dashboard wireframes: three KPI cards above a wide chart and two smaller charts; and two filters above a two-by-two grid of charts")


# ── 9. stakeholder walkthrough ─────────────────────────────────────────────────────────────────────────
def story_arc():
    W, H = 800, 300
    b = heading(W, "A five-minute stakeholder walkthrough", "Context → finding → evidence → so what → now what")
    steps = [("Context", "30 s", "what data, which period", NAVY_BG, NAVY), ("Finding", "1 min", "the one headline", GOLD_BG, GOLD),
             ("Evidence", "3 min", "2–3 charts that prove it", TEAL_BG, TEAL), ("So what", "30 s", "what it costs or earns", NAVY_BG, NAVY),
             ("Now what", "30 s", "the decision you ask for", GOLD_BG, GOLD)]
    for i, (n, tm, d, bg, c) in enumerate(steps):
        x = 20 + i * 156
        b += box(x, 90, 140, 110, bg, c, 10) + t(x + 70, 120, n, 15, NAVY, 800) + t(x + 70, 144, tm, 13, c if c != NAVY else TEAL, 700)
        b += t(x + 70, 176, d, 11, INK)
        if i < 4:
            b += line(x + 141, 145, x + 155, 145)
    b += box(20, 222, 760, 54, "#fff", GRID, 8)
    b += t(400, 244, "“Central brings in 22% of sales but only 14% of profit — Furniture there loses money.", 12.5, NAVY, 600)
    b += t(400, 264, "I recommend a discount review for Central Furniture next quarter.”", 12.5, NAVY, 600)
    return svg(W, H, b, "The five parts of a stakeholder walkthrough with their timings, and an example headline and request from the Superstore data")


DIAGRAMS = {"chart-chooser": chart_chooser, "seaborn-levels": seaborn_levels, "plotly-figure": plotly_figure,
            "dash-architecture": dash_architecture, "callback-flow": callback_flow, "multipage": multipage,
            "deploy": deploy, "wireframes": wireframes, "story-arc": story_arc}


# ── real charts ────────────────────────────────────────────────────────────────────────────────────────
def charts():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    import seaborn as sns
    out = OUT.parent / "charts"
    out.mkdir(parents=True, exist_ok=True)
    base = {"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
            "axes.edgecolor": "#C9CED4", "axes.titleweight": "bold", "axes.titlecolor": NAVY}

    def save(fig, name):
        fig.savefig(out / f"{name}.png", dpi=110, bbox_inches="tight", facecolor="white")
        from PIL import Image
        Image.open(out / f"{name}.png").save(out / f"{name}.webp", "WEBP", quality=86, method=6)
        (out / f"{name}.png").unlink()
        plt.close(fig)
        print("chart", name)

    # Anscombe's quartet — seaborn's copy of the published data; statistics computed here
    with plt.rc_context(base):
        df = sns.load_dataset("anscombe")
        fig, axes = plt.subplots(1, 4, figsize=(13, 3.6), sharex=True, sharey=True)
        for ax, (name, g) in zip(axes, df.groupby("dataset")):
            x, y = g.x.to_numpy(), g.y.to_numpy()
            k, c = np.polyfit(x, y, 1)
            r = np.corrcoef(x, y)[0, 1]
            ax.scatter(x, y, s=34, color=TEAL, zorder=3)
            xs = np.array([3, 20])
            ax.plot(xs, k * xs + c, color=GOLD, lw=2)
            ax.set_title(f"Dataset {name}")
            ax.text(20.5, 3.2, f"mean y {y.mean():.2f}  ·  var y {y.var(ddof=1):.2f}\nr = {r:.3f}  ·  y = {c:.2f} + {k:.3f}x",
                    fontsize=8.5, color=INK, va="bottom", ha="right")
            ax.grid(alpha=.25)
        fig.suptitle("Anscombe's quartet: the same statistics, four different stories", color=NAVY, fontweight="bold", y=1.03)
        save(fig, "anscombe")

    # Pre-attentive: colour pops out, shape takes a search
    with plt.rc_context(base):
        rng = np.random.default_rng(11)
        pts = rng.uniform(0, 10, size=(60, 2))
        fig, axes = plt.subplots(1, 2, figsize=(10, 4))
        for ax, mode in zip(axes, ["colour", "shape"]):
            if mode == "colour":
                ax.scatter(pts[1:, 0], pts[1:, 1], s=60, color=TEAL)
                ax.scatter(*pts[0], s=60, color=GOLD)
                ax.set_title("Find the odd one: colour (instant)")
            else:
                ax.scatter(pts[1:, 0], pts[1:, 1], s=60, color=TEAL, marker="o")
                ax.scatter(*pts[0], s=60, color=TEAL, marker="s")
                ax.set_title("Find the odd one: shape (you have to search)")
            ax.set_xticks([]); ax.set_yticks([])
            for s in ax.spines.values():
                s.set_visible(False)
        save(fig, "preattentive")

    # The same chart in four style sheets
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    a, b2 = [42, 47, 45, 53, 58, 61], [35, 38, 41, 40, 44, 49]
    fig = plt.figure(figsize=(13, 3.4))
    for i, style in enumerate(["default", "seaborn-v0_8-whitegrid", "ggplot", "fivethirtyeight"]):
        with plt.style.context(style):
            ax = fig.add_subplot(1, 4, i + 1)
            ax.plot(months, a, marker="o", label="2025")
            ax.plot(months, b2, marker="o", label="2024")
            ax.set_title(f"'{style}'", fontsize=11)
            ax.tick_params(labelsize=8)
            if i == 0:
                ax.legend(fontsize=8)
    fig.tight_layout()
    save(fig, "style-sheets")


if __name__ == "__main__":
    if "--charts" in sys.argv:
        charts()
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        for name, fn in DIAGRAMS.items():
            (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
            print("wrote", name)
