"""Data Visualization — portal course enhancement (Nov 2026 review).

    python tools/course_enhancements/dataviz_course.py

Idempotent. Writes:
  content/lessons/dataviz-content.js     diagrams, charts, app screenshots, common-mistake boxes, "Go deeper" links, Colab links
  assets/notebooks/dataviz/week-N.ipynb  one practice notebook per week (opens in Google Colab from GitHub)
  docs/private/sql/dataviz-course.sql    60 new quiz questions with explanations, for the owner to paste into Supabase
Order: tools/course_enhancements/pre_to_code.py dataviz-content.js (once) → tools/diagrams/dataviz_course.py (+ --charts)
       → this script → tools/lesson_runner.py dataviz-content.js --fix --add-out --charts-dir assets/lessons/dataviz/charts
       --prelude <prelude that renders Plotly figures with Kaleido and checks Dash apps with Flask's test client>.
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, notebook, shuffled_quiz, sql_text  # noqa: E402

FILE = "dataviz-content.js"
COURSE = "Data Visualization"
PREFIX = "dataviz"
D = "assets/lessons/dataviz/diagrams/"
C = "assets/lessons/dataviz/charts/"
S = "assets/lessons/dataviz/screens/"

# (lesson, src, alt, caption, position: section index to insert after, or "ex" = just before the exercise)
# Within a lesson, list later positions first — each insert shifts the sections after it.
FIGURES = [
    ("dataviz-w1-l1", C + "preattentive.webp", "Two scatter plots of 60 dots: in one the odd dot is a different colour, in the other a different shape",
     "Colour is processed pre-attentively — the gold dot jumps out. The square among circles takes a search.", 1),
    ("dataviz-w1-l1", C + "anscombe.webp", "Anscombe's four datasets plotted side by side, each with the same fitted line y = 3.00 + 0.500x and correlation 0.816",
     "Drawn from the published data (seaborn's anscombe dataset); the statistics on each panel are computed from it.", 0),
    ("dataviz-w1-l2", D + "chart-chooser.svg", "Six questions and their charts: compare amounts — sorted bar; change over time — line; distribution — histogram; "
     "relationship — scatter; part of a whole — stacked bar; where — map", "Name the question first; the chart follows.", 0),
    ("dataviz-w2-l1", "assets/lessons/python/diagrams/matplotlib-anatomy.svg", "A Figure containing one Axes with title, axis labels, ticks, bars and a legend, each labelled with the ax method that sets it",
     "The Figure is the page; the Axes is one chart on it. Everything in the chart is set through ax.", 0),
    ("dataviz-w2-l5", C + "style-sheets.webp", "The same two-line chart drawn with the default, seaborn-v0_8-whitegrid, ggplot and fivethirtyeight style sheets",
     "One chart, four style sheets — only plt.style.context() changed.", 1),
    ("dataviz-w3-l1", D + "seaborn-levels.svg", "Axes-level seaborn functions such as histplot draw into one ax; figure-level functions such as displot build a FacetGrid",
     "Know which kind you are calling: figure-level functions ignore ax= and are sized with height and aspect.", 0),
    ("dataviz-w4-l2", D + "plotly-figure.svg", "A go.Figure holding fig.data, the list of traces, and fig.layout, the title, axes, legend and annotations",
     "px and go produce the same object, so update_traces and update_layout work on both.", 0),
    ("dataviz-w5-l1", D + "dash-architecture.svg", "The Flask server sends the layout to the browser; a changed input goes back to a callback, which returns a new figure",
     "Layout = what the page looks like. Callbacks = how it reacts.", 0),
    ("dataviz-w5-l2", S + "gapminder-callbacks.webp", "The Gapminder Dash app in a browser: Asia selected, year 2007, log x-axis ticked, a stats line reading 33 countries, "
     "median GDP $4,471, median life expectancy 72.4 years, and a bubble chart", "The app above, running in Chrome (Dash 4.5, Plotly 7.2). The stats line and the chart are the callback's two Outputs.", 3),
    ("dataviz-w5-l2", D + "callback-flow.svg", "A callback with two Inputs that trigger it, one State that is passed in without triggering, and two Outputs",
     "Inputs fire the callback; State values come along for the ride.", 2),
    ("dataviz-w5-l3", S + "tips-components.webp", "A Dash page with a multi-select day dropdown set to Sat and Sun, a bill range slider from 0 to 60, and a paged, "
     "sortable data table of tips", "The components above, running in Chrome: Sat and Sun selected, all bills — 163 rows over 17 pages.", 3),
    ("dataviz-w5-l4", D + "multipage.svg", "A project with app.py and a pages folder; each page file registers a URL path, and app.py shows the current page in page_container",
     "One file per page in pages/; Dash builds the routes and the registry for your navbar.", 0),
    ("dataviz-w5-l5", D + "deploy.svg", "A GitHub repo deployed to Render with gunicorn app:server, or to a Hugging Face Space with the Docker SDK on port 7860",
     "Both hosts run the same app.py — gunicorn serves app.server.", 0),
    ("dataviz-w6-l2", D + "wireframes.svg", "Two dashboard wireframes: three KPI cards above a wide chart and two smaller charts; two filters above a two-by-two grid",
     "Template A for monitoring, template B for comparing.", 0),
    ("dataviz-w6-l3", S + "capstone-dashboard.webp", "The capstone dashboard on the Superstore data in the DARKLY theme: region and category filters, a year range slider, "
     "monthly revenue and profit lines, a category donut and sub-category bars", "The dashboard above, running on the real Superstore data (9,994 orders, 2014–2017).", "ex"),
    ("dataviz-w6-l5", D + "story-arc.svg", "Five steps of a stakeholder walkthrough — context, finding, evidence, so what, now what — with timings and a Superstore example",
     "Five minutes, one finding, one decision.", 0),
]

# ── Common mistakes ─────────────────────────────────────────────────────────────────────────────────────────
M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "dataviz-w1-l3": [M("A rainbow colormap for an ordered quantity",
                        "ax.imshow(temperature, cmap='jet')",
                        "ax.imshow(temperature, cmap='viridis')      # or 'cividis' for colour-blind readers",
                        "jet's brightness goes up and down, so it draws bands that are not in the data. viridis gets steadily lighter.")],
    "dataviz-w1-l4": [M("Cutting the y-axis of a bar chart",
                        "ax.bar(regions, sales)\nax.set_ylim(48, 51)",
                        "ax.bar(regions, sales)\nax.set_ylim(0, None)      # bars start at zero",
                        "A bar's length is the value. Start the axis at 47 and a 4% difference looks like 3×.")],
    "dataviz-w2-l1": [M("Using plt.title with several Axes",
                        "fig, (ax1, ax2) = plt.subplots(1, 2)\nax1.plot(x, y1)\nax2.plot(x, y2)\nplt.title('Revenue')      # lands on ax2",
                        "ax1.set_title('Revenue')\nax2.set_title('Profit')",
                        "pyplot functions act on the current Axes — the last one created or used. Name the Axes you mean.")],
    "dataviz-w2-l3": [M("Calling legend() on lines without labels",
                        "ax.plot(x, y1)\nax.plot(x, y2)\nax.legend()      # empty, with a warning",
                        "ax.plot(x, y1, label='2025')\nax.plot(x, y2, label='2024')\nax.legend()",
                        "The legend lists artists that have a label=. Without labels Matplotlib warns 'No artists with labels found'.")],
    "dataviz-w2-l4": [M("Indexing a 2-D grid of Axes with one number",
                        "fig, axes = plt.subplots(2, 2)\naxes[0].plot(x, y)   # AttributeError: 'numpy.ndarray' object has no attribute 'plot'",
                        "axes[0, 0].plot(x, y)\n# or loop over every panel:\nfor ax in axes.flat:\n    ax.plot(x, y)",
                        "With 2 rows and 2 columns, axes is a 2×2 array: axes[0] is a whole row.")],
    "dataviz-w2-l5": [M("Saving after showing",
                        "plt.plot(x, y)\nplt.show()\nplt.savefig('chart.png')   # blank image in Jupyter / Colab",
                        "fig, ax = plt.subplots()\nax.plot(x, y)\nfig.savefig('chart.png', dpi=150, bbox_inches='tight')\nplt.show()",
                        "In notebooks plt.show() hands the figure over and closes it; savefig then saves a new, empty figure. Save first.")],
    "dataviz-w3-l1": [M("palette= without hue=",
                        "sns.barplot(data=df, x='region', y='sales', palette='Set2')   # FutureWarning",
                        "sns.barplot(data=df, x='region', y='sales', hue='region', palette='Set2', legend=False)",
                        "Since seaborn 0.13 the palette colours the hue variable. Passing palette alone is deprecated and will stop working in 0.14.")],
    "dataviz-w3-l2": [M("A KDE that spills below zero",
                        "sns.kdeplot(data=orders, x='delivery_days')   # curve continues below 0 days",
                        "sns.kdeplot(data=orders, x='delivery_days', cut=0)   # or clip=(0, None)",
                        "The smooth curve extends 3 bandwidths past the data by default (cut=3), into values that cannot exist.")],
    "dataviz-w3-l3": [M("Reading barplot's error bar as the spread",
                        "sns.barplot(data=tips, x='day', y='total_bill')   # 'most bills fall within the bar'",
                        "sns.barplot(data=tips, x='day', y='total_bill', errorbar='sd')   # spread of the bills\n# or show the data itself: sns.boxplot / sns.violinplot",
                        "The default error bar is a 95% confidence interval for the mean (errorbar=('ci', 95)) — it says how sure we are of the mean, not how spread out the values are.")],
    "dataviz-w3-l4": [M("A correlation heatmap without a fixed scale",
                        "sns.heatmap(df.corr(numeric_only=True), cmap='coolwarm')",
                        "sns.heatmap(df.corr(numeric_only=True), cmap='coolwarm', vmin=-1, vmax=1, center=0, annot=True, fmt='.2f')",
                        "Without vmin, vmax and center the colours stretch to the data, so a weak 0.2 can look as red as a strong 0.9.")],
    "dataviz-w3-l5": [M("Giving a figure-level function an ax or figsize",
                        "fig, ax = plt.subplots(figsize=(12, 4))\nsns.displot(tips, x='tip', col='day', ax=ax)   # ax ignored, with a warning",
                        "sns.displot(tips, x='tip', col='day', height=3, aspect=1)   # size per panel",
                        "displot, relplot, catplot and pairplot make their own figure (a FacetGrid). For one panel inside your own ax use histplot, scatterplot or boxplot.")],
    "dataviz-w4-l1": [M("Colouring by a number when you mean categories",
                        "px.line(df, x='month', y='sales', color='year')   # one continuous colour bar",
                        "px.line(df, x='month', y='sales', color=df['year'].astype(str))   # one line and legend entry per year",
                        "Plotly Express treats numeric columns as continuous. Turn the year into text to get discrete colours.")],
    "dataviz-w4-l2": [M("secondary_y on a plain go.Figure",
                        "fig = go.Figure()\nfig.add_trace(go.Scatter(x=m, y=growth), secondary_y=True)   # Exception",
                        "from plotly.subplots import make_subplots\nfig = make_subplots(specs=[[{'secondary_y': True}]])\nfig.add_trace(go.Bar(x=m, y=revenue), secondary_y=False)\nfig.add_trace(go.Scatter(x=m, y=growth), secondary_y=True)",
                        "A second y-axis is a subplot feature; the figure must be created with make_subplots.")],
    "dataviz-w4-l3": [M("customdata in the template but not in the figure",
                        "fig = px.scatter(df, x='gdp', y='life')\nfig.update_traces(hovertemplate='%{customdata[0]}')   # shows the literal text",
                        "fig = px.scatter(df, x='gdp', y='life', custom_data=['country', 'pop'])\nfig.update_traces(hovertemplate='<b>%{customdata[0]}</b><br>Pop: %{customdata[1]:,}<extra></extra>')",
                        "%{customdata[i]} reads the columns you passed in custom_data=, in that order.")],
    "dataviz-w4-l4": [M("Country names where Plotly expects ISO codes",
                        "px.choropleth(df, locations='country', color='lifeExp')   # empty map",
                        "px.choropleth(df, locations='iso_alpha', color='lifeExp')   # 'IND', 'USA', 'BRA', …",
                        "The default locationmode is ISO-3, three-letter country codes. Names match nothing, so nothing is coloured — and there is no error.")],
    "dataviz-w4-l5": [M("write_image without Kaleido and Chrome",
                        "fig.write_image('chart.png')   # error: Kaleido / Chrome not found",
                        "# once per machine or Colab session:\n#   pip install -U kaleido\n#   plotly_get_chrome -y\nfig.write_image('chart.png', width=1000, height=500, scale=2)",
                        "Static export uses Kaleido, and Kaleido 1.x drives a Chrome browser. plotly_get_chrome downloads one if the machine has none.")],
    "dataviz-w5-l1": [M("app.run_server in current Dash",
                        "app.run_server(debug=True)   # AttributeError in Dash 3 and later",
                        "app.run(debug=True)",
                        "run_server was deprecated in Dash 2 and removed in Dash 3. Old tutorials still use it.")],
    "dataviz-w5-l2": [M("Two Outputs, one return value",
                        "@callback(Output('chart', 'figure'), Output('stats', 'children'), Input('dd', 'value'))\ndef update(v):\n    return fig",
                        "def update(v):\n    ...\n    return fig, f'{len(dff)} countries'   # one value per Output, same order",
                        "With several Outputs Dash expects a tuple or list of the same length and order.")],
    "dataviz-w5-l3": [M("Filtering with == on a multi-select dropdown",
                        "dff = tips[tips['day'] == days]   # days is a list: ['Sat', 'Sun']",
                        "dff = tips[tips['day'].isin(days)]",
                        "With multi=True the dropdown's value is a list. == compares element by element and fails or matches nothing.")],
    "dataviz-w5-l5": [M("Deploying without server = app.server",
                        "app = Dash(__name__)\n# Start command: gunicorn app:server   → Failed to find attribute 'server'",
                        "app = Dash(__name__)\nserver = app.server        # the Flask app gunicorn serves",
                        "gunicorn imports app.py and looks for a variable called server. Also turn debug off in production.")],
    "dataviz-w6-l3": [M("Assuming a filter always has a value",
                        "dff = df[df['Region'].isin(regions)]   # regions is None when the dropdown is cleared",
                        "dff = df[df['Region'].isin(regions)] if regions else df   # nothing chosen = all regions",
                        "A cleared multi-select dropdown sends None (or []). Treat it as 'no filter', not as an error.")],
}

# ── Go deeper ───────────────────────────────────────────────────────────────────────────────────────────────
R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
MPL, SNS, PLY, DASH, WIL = ("https://matplotlib.org/stable/", "https://seaborn.pydata.org/", "https://plotly.com/python/",
                            "https://dash.plotly.com/", "https://clauswilke.com/dataviz/")
RESOURCES = {
    "dataviz-w1-l1": [R("Same Stats, Different Graphs (the Datasaurus Dozen)", "https://www.research.autodesk.com/publications/same-stats-different-graphs/", "Article", "Anscombe's idea, taken further"),
                      R("Fundamentals of Data Visualization — Claus O. Wilke", WIL, "Book", "free online")],
    "dataviz-w1-l2": [R("Directory of visualizations (Wilke)", WIL + "directory-of-visualizations.html", "Book chapter", "every chart type, grouped by purpose"),
                      R("From Data to Viz", "https://www.data-to-viz.com/", "Guide", "decision tree from data type to chart")],
    "dataviz-w1-l3": [R("Choosing colormaps in Matplotlib", MPL + "users/explain/colors/colormaps.html", "Docs", "why viridis, with lightness plots"),
                      R("ColorBrewer 2.0", "https://colorbrewer2.org/", "Tool", "colour-blind-safe palettes"),
                      R("Choosing color palettes (seaborn)", SNS + "tutorial/color_palettes.html", "Docs")],
    "dataviz-w1-l4": [R("The principle of proportional ink (Wilke)", WIL + "proportional-ink.html", "Book chapter", "why bars start at zero"),
                      R("Common pitfalls of color use (Wilke)", WIL + "color-pitfalls.html", "Book chapter")],
    "dataviz-w1-l5": [R("Quick start guide — Matplotlib", MPL + "users/explain/quick_start.html", "Docs"),
                      R("Getting started with plotly", PLY + "getting-started/", "Docs")],
    "dataviz-w2-l1": [R("Matplotlib application interfaces (APIs)", MPL + "users/explain/figure/api_interfaces.html", "Docs", "pyplot vs the object-oriented API"),
                      R("Quick start: parts of a Figure", MPL + "users/explain/quick_start.html#parts-of-a-figure", "Docs")],
    "dataviz-w2-l2": [R("Plot types — Matplotlib", MPL + "plot_types/index.html", "Docs", "a gallery of every basic chart with code")],
    "dataviz-w2-l3": [R("Annotations — Matplotlib", MPL + "users/explain/text/annotations.html", "Docs"),
                      R("Legend guide — Matplotlib", MPL + "users/explain/axes/legend_guide.html", "Docs")],
    "dataviz-w2-l4": [R("Arranging multiple Axes in a Figure", MPL + "users/explain/axes/arranging_axes.html", "Docs"),
                      R("Complex and semantic figure composition (subplot_mosaic)", MPL + "users/explain/axes/mosaic.html", "Docs")],
    "dataviz-w2-l5": [R("Customizing Matplotlib with style sheets and rcParams", MPL + "users/explain/customizing.html", "Docs"),
                      R("Style sheets reference", MPL + "gallery/style_sheets/style_sheets_reference.html", "Docs", "every built-in style side by side")],
    "dataviz-w3-l1": [R("Overview of seaborn plotting functions", SNS + "tutorial/function_overview.html", "Docs", "axes-level vs figure-level"),
                      R("Data structures accepted by seaborn", SNS + "tutorial/data_structure.html", "Docs", "long-form vs wide-form")],
    "dataviz-w3-l2": [R("Visualizing distributions of data", SNS + "tutorial/distributions.html", "Docs")],
    "dataviz-w3-l3": [R("Visualizing categorical data", SNS + "tutorial/categorical.html", "Docs"),
                      R("Statistical estimation and error bars", SNS + "tutorial/error_bars.html", "Docs", "what the barplot whiskers mean")],
    "dataviz-w3-l4": [R("Visualizing statistical relationships", SNS + "tutorial/relational.html", "Docs"),
                      R("seaborn.heatmap", SNS + "generated/seaborn.heatmap.html", "Docs")],
    "dataviz-w3-l5": [R("Building structured multi-plot grids", SNS + "tutorial/axis_grids.html", "Docs")],
    "dataviz-w4-l1": [R("Plotly Express in Python", PLY + "plotly-express/", "Docs")],
    "dataviz-w4-l2": [R("The figure data structure in Python", PLY + "figure-structure/", "Docs"),
                      R("Graph objects in Python", PLY + "graph-objects/", "Docs"),
                      R("Multiple axes in Python", PLY + "multiple-axes/", "Docs")],
    "dataviz-w4-l3": [R("Hover text and formatting", PLY + "hover-text-and-formatting/", "Docs"),
                      R("Intro to animations in Python", PLY + "animations/", "Docs")],
    "dataviz-w4-l4": [R("Choropleth maps in Python", PLY + "choropleth-maps/", "Docs"),
                      R("Scatter plots on tile maps", PLY + "tile-scatter-maps/", "Docs", "scatter_map — MapLibre, no token")],
    "dataviz-w4-l5": [R("Static image export in Python", PLY + "static-image-export/", "Docs", "Kaleido and Chrome"),
                      R("Interactive HTML export in Python", PLY + "interactive-html-export/", "Docs")],
    "dataviz-w5-l1": [R("Dash in 20 minutes", DASH + "tutorial", "Tutorial"),
                      R("Dash layout", DASH + "layout", "Docs")],
    "dataviz-w5-l2": [R("Basic Dash callbacks", DASH + "basic-callbacks", "Docs", "Inputs, Outputs and State"),
                      R("Advanced callbacks", DASH + "advanced-callbacks", "Docs", "PreventUpdate, ctx.triggered_id")],
    "dataviz-w5-l3": [R("Dash Core Components", DASH + "dash-core-components", "Docs"),
                      R("Dash DataTable", DASH + "datatable", "Docs"),
                      R("dcc.Store", DASH + "dash-core-components/store", "Docs")],
    "dataviz-w5-l4": [R("Multi-page apps and URL support", DASH + "urls", "Docs"),
                      R("dash-bootstrap-components: themes", "https://www.dash-bootstrap-components.com/docs/themes/", "Docs")],
    "dataviz-w5-l5": [R("Publishing your Dash app", DASH + "deployment", "Docs"),
                      R("Render: deploy for free", "https://render.com/docs/free", "Docs", "what the free plan includes and when it sleeps"),
                      R("Docker Spaces — Hugging Face", "https://huggingface.co/docs/hub/spaces-sdks-docker", "Docs")],
    "dataviz-w6-l1": [R("Group by: split-apply-combine — pandas", "https://pandas.pydata.org/docs/user_guide/groupby.html", "Docs"),
                      R("Visualizing trends (Wilke)", WIL + "visualizing-trends.html", "Book chapter")],
    "dataviz-w6-l2": [R("Layout — dash-bootstrap-components", "https://www.dash-bootstrap-components.com/docs/components/layout/", "Docs", "Container, Row, Col")],
    "dataviz-w6-l3": [R("Interactive visualizations (clickData, hoverData)", DASH + "interactive-graphing", "Docs")],
    "dataviz-w6-l4": [R("Text and annotations in Python", PLY + "text-and-annotations/", "Docs"),
                      R("Telling a story and making a point (Wilke)", WIL + "telling-a-story.html", "Book chapter")],
    "dataviz-w6-l5": [R("Balance the data and the context (Wilke)", WIL + "balance-data-context.html", "Book chapter")],
}

# ── Quizzes ─────────────────────────────────────────────────────────────────────────────────────────────────
Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [
        Q("What does Anscombe's quartet show?", "Datasets with the same summary statistics can look completely different", ["Correlation always means causation", "Four datasets need four different models", "Means are more reliable than medians"],
          "All four share means, variances, correlation (0.816) and regression line — only a plot shows how different they are."),
        Q("Which visual channel is the most accurate for comparing quantities?", "Position along a common scale", ["Colour hue", "Area", "Angle"],
          "People judge positions on a shared axis most precisely — that is why bar and dot charts beat pies and bubbles."),
        Q("Temperature in °C is which data type?", "Interval", ["Ratio", "Ordinal", "Nominal"],
          "Equal steps but no true zero: 20 °C is not 'twice as warm' as 10 °C."),
        Q("Which chart shows how sales changed over 36 months?", "A line chart", ["A pie chart", "A grouped bar per month", "A scatter of month vs region"],
          "Lines show the shape of a trend through time; 36 bars or slices hide it."),
        Q("Profit and loss by region — which palette type?", "Diverging, centred on zero", ["Sequential, light to dark", "Categorical", "Rainbow (jet)"],
          "The data has a meaningful centre; a diverging palette shows the direction and size of each deviation."),
        Q("Why avoid the jet (rainbow) colormap for ordered data?", "Its brightness rises and falls, creating bands that are not in the data", ["It is not available in Matplotlib", "It prints too dark", "It only has seven colours"],
          "Perceptually uniform maps such as viridis get steadily lighter, so equal steps in data look like equal steps in colour."),
        Q("Which colour pair is the worst for colour-blind readers?", "Red and green", ["Blue and orange", "Dark blue and light blue", "Black and gold"],
          "Red-green deficiencies are by far the most common — about 8% of men of northern European descent."),
        Q("Tufte's data-ink ratio says…", "Remove ink that does not show data", ["Use as many colours as series", "Every chart needs gridlines", "Charts should fill the page"],
          "Heavy borders, backgrounds and 3-D effects add ink but no information."),
        Q("When may a y-axis start above zero?", "On a line chart where the change is the story", ["On any bar chart", "Never", "Only on pie charts"],
          "A bar's length encodes the value, so bars start at zero. A line encodes change, so a tight range can be honest."),
        Q("What is wrong with a pie chart of 12 product categories?", "People cannot compare 12 similar angles accurately", ["Pies need exactly 100 rows", "Pie charts cannot show percentages", "Nothing, pies suit many categories"],
          "Use a sorted horizontal bar instead; keep pies for two to five parts of one whole."),
    ],
    2: [
        Q("In fig, ax = plt.subplots(), what is ax?", "One Axes: a single chart area with its own axes, title and data", ["The whole window", "The x-axis line only", "A list of every chart"],
          "The Figure is the page; each Axes is one plot on it. Axis (singular) is the x or y line."),
        Q("Why prefer ax.set_title() over plt.title()?", "It names exactly which chart it changes", ["plt.title is removed", "It is faster to run", "Only ax supports bold text"],
          "plt.* acts on the 'current' Axes, which is easy to get wrong once a figure has several."),
        Q("fig, axes = plt.subplots(2, 3). How do you reach the bottom-right panel?", "axes[1, 2]", ["axes[5]", "axes[2, 3]", "axes[-1]"],
          "axes is a 2×3 NumPy array indexed [row, column]; axes[-1] would be the whole bottom row.",
          "fig, axes = plt.subplots(2, 3)"),
        Q("What does this produce?", "An empty legend and a warning", ["A legend with 'line 1' and 'line 2'", "An error", "A legend with the column names"],
          "Only artists with a label= appear in a legend.", "ax.plot(x, a)\nax.plot(x, b)\nax.legend()"),
        Q("Which call writes a vector file that stays sharp at any size?", "fig.savefig('chart.pdf')", ["fig.savefig('chart.png', dpi=72)", "fig.savefig('chart.jpg')", "plt.show()"],
          "PDF and SVG store shapes, not pixels. Use PNG at 150–300 dpi for raster."),
        Q("What does bbox_inches='tight' do in savefig?", "Trims the white margin and keeps labels from being cut off", ["Makes the background transparent", "Compresses the file", "Adds a border"],
          "It fits the saved area to everything drawn, including long tick labels."),
        Q("Which tool lays out panels from an ASCII picture such as 'AAB;CDB'?", "fig.subplot_mosaic()", ["plt.subplots()", "GridSpec only", "fig.add_axes()"],
          "subplot_mosaic returns a dict of named Axes; repeated letters span cells."),
        Q("How do you apply a style to one chart only?", "with plt.style.context('ggplot'): …", ["plt.style.use('ggplot') then undo it", "plt.rcParams.clear()", "sns.set_theme() inside the plot call"],
          "The context manager restores the previous settings when the block ends."),
        Q("Why is the saved file blank in Colab?", "plt.show() displayed and closed the figure before savefig ran", ["PNG needs dpi=300", "savefig needs an absolute path", "Colab cannot save images"],
          "Save first, then show — or call fig.savefig on the figure you made.", "plt.plot(x, y)\nplt.show()\nplt.savefig('out.png')"),
        Q("Bars of 48 and 50 on a y-axis that starts at 47 — how do they look?", "One bar three times as tall as the other", ["About the same height", "4% apart", "Upside down"],
          "Visible lengths are 1 and 3 units, though the values differ by only 4%."),
    ],
    3: [
        Q("What is 'long-form' (tidy) data?", "One row per observation and one column per variable", ["One column per group", "A pivot table", "Data sorted by date"],
          "Seaborn maps columns to x, y, hue and so on, which needs each variable in its own column."),
        Q("In seaborn 0.13, how do you colour bars with a palette without a legend?", "Set hue to the x variable, add palette= and legend=False", ["palette= alone", "color='Set2'", "cmap='Set2'"],
          "Passing palette without hue is deprecated and will be removed in 0.14."),
        Q("Which plot answers 'what share of orders arrive within 3 days?' directly?", "ecdfplot", ["histplot", "kdeplot", "boxplot"],
          "The ECDF's y-value at x = 3 is that share — no bins to choose."),
        Q("The whiskers on sns.barplot show by default…", "A 95% confidence interval for the mean", ["The standard deviation", "The minimum and maximum", "The interquartile range"],
          "errorbar=('ci', 95) is the default; use errorbar='sd' to show spread."),
        Q("Which plot shows the full shape of each group's distribution?", "violinplot", ["barplot", "countplot", "pointplot"],
          "A violin is a mirrored KDE per group; bar and point plots show only an estimate."),
        Q("What does center=0 do in sns.heatmap of correlations?", "Puts the palette's neutral colour at zero correlation", ["Moves the plot to the middle", "Removes the diagonal", "Sorts the variables"],
          "Combine with vmin=-1 and vmax=1 so colours mean the same thing on every heatmap."),
        Q("Why mask the upper triangle of a correlation heatmap?", "The matrix is symmetric, so the upper half repeats the lower", ["Upper values are wrong", "seaborn cannot draw it", "To hide the strongest correlations"],
          "mask=np.triu(np.ones_like(corr, dtype=bool)) also hides the diagonal of 1s."),
        Q("sns.displot(df, x='tip', col='day', ax=ax) — what happens to ax?", "It is ignored, with a warning", ["The grid is drawn inside ax", "An error stops the code", "Only the first panel uses ax"],
          "Figure-level functions build their own FacetGrid. Use height= and aspect= to size them."),
        Q("Which function makes one histogram per species in a row of panels?", "sns.displot(penguins, x='body_mass_g', col='species')", ["sns.histplot(penguins, x='body_mass_g', col='species')", "sns.kdeplot(penguins, col='species')", "sns.heatmap(penguins)"],
          "col= is a figure-level option; histplot (axes-level) has no col argument."),
        Q("What does corner=True do in pairplot?", "Draws only the lower triangle of the grid", ["Puts the legend in a corner", "Shows only corner panels", "Rounds the panel corners"],
          "The upper triangle mirrors the lower one, so corner=True halves the clutter."),
    ],
    4: [
        Q("What does every Plotly Express function return?", "A plotly.graph_objects.Figure", ["A PNG image", "A Matplotlib Axes", "An HTML string"],
          "You can then change it with update_layout, update_traces or add_trace, just like a go.Figure."),
        Q("color='year' with a numeric year column gives…", "A continuous colour bar", ["One legend entry per year", "An error", "Random colours"],
          "Numbers are treated as continuous; use df['year'].astype(str) for one colour per year."),
        Q("A Plotly figure has two top-level parts. Which?", "data (traces) and layout", ["x and y", "html and css", "figure and axes"],
          "Traces hold the data series; layout holds titles, axes, legend, annotations and template."),
        Q("How do you plot revenue bars and a growth line on two y-axes?", "make_subplots(specs=[[{'secondary_y': True}]]), then add_trace(…, secondary_y=True)", ["go.Figure().add_trace(…, secondary_y=True)", "px.bar(y=[revenue, growth])", "fig.update_yaxes(two=True)"],
          "secondary_y works only on figures made with make_subplots."),
        Q("What does <extra></extra> do at the end of a hovertemplate?", "Removes the secondary box with the trace name", ["Adds extra data", "Makes the tooltip bigger", "Hides the tooltip"],
          "Plotly shows the trace name in a side box unless the template ends with an empty <extra>."),
        Q("Where does %{customdata[1]} take its value from?", "The second column passed in custom_data=", ["The second row", "The y value", "The colour column"],
          "custom_data=['country', 'pop'] makes customdata[0] the country and customdata[1] the population."),
        Q("Which argument turns a scatter into a play-button animation by year?", "animation_frame='year'", ["frame_by='year'", "slider='year'", "animate=True"],
          "Add animation_group='country' so each bubble moves smoothly between frames."),
        Q("A choropleth with locations='country' (names) shows an empty map. Why?", "The default locationmode expects ISO-3 codes such as IND", ["Names must be lower case", "Choropleths need lat and lon", "The map needs a Mapbox token"],
          "Pass ISO-3 codes (gapminder's iso_alpha) — there is no error, only an empty map."),
        Q("Which tile-map function do current Plotly versions use?", "px.scatter_map (MapLibre, no token)", ["px.scatter_mapbox with a token", "px.tile_scatter", "px.scatter_geo with tiles=True"],
          "The *_mapbox functions were deprecated in Plotly 6 and removed in Plotly 7."),
        Q("fig.write_html('chart.html', include_plotlyjs='cdn') makes a file of roughly…", "A few KB, loading plotly.js from the internet", ["4–5 MB, fully offline", "0 bytes", "The same size as a PNG"],
          "Measured: 7 KB with 'cdn' against 4.7 MB with plotly.js embedded (the default)."),
    ],
    5: [
        Q("What are the two parts of every Dash app?", "A layout and callbacks", ["A model and a view", "HTML and JavaScript files", "A database and an API"],
          "The layout says what the page looks like; callbacks say how it reacts."),
        Q("How do you start a Dash app in Dash 3 or later?", "app.run(debug=True)", ["app.run_server(debug=True)", "app.start()", "dash.run(app)"],
          "run_server was removed in Dash 3."),
        Q("What is the difference between html.* and dcc.* components?", "html mirrors HTML tags; dcc gives interactive widgets such as Graph and Dropdown", ["html is for text only, dcc for images", "dcc runs on the server", "There is none"],
          "Both are Python classes that Dash turns into React components in the browser."),
        Q("When does a callback run?", "When any of its Input properties changes (and once on page load)", ["When any State changes", "Every second", "Only when the page reloads"],
          "Set prevent_initial_call=True to skip the run on page load."),
        Q("Which is true of State?", "Its value is passed to the callback but changing it does not trigger it", ["It triggers the callback", "It stores data in the browser", "It must come before Output"],
          "Typical use: read a text box only when a Submit button's n_clicks (an Input) changes."),
        Q("A callback has two Outputs. What must it return?", "Two values, in the same order as the Outputs", ["One dictionary", "A single figure", "Nothing — Dash finds them"],
          "Return a tuple or list such as return fig, text."),
        Q("A dropdown has multi=True. What type is its value?", "A list", ["A string", "A dict", "A set"],
          "Filter with df[col].isin(values), not ==."),
        Q("Which component keeps data in the browser to share between callbacks?", "dcc.Store", ["dcc.Cache", "html.Data", "dash.Session"],
          "storage_type can be 'memory' (default), 'session' or 'local'."),
        Q("In a multi-page app, what does dash.page_container do?", "Shows the layout of the page that matches the current URL", ["Lists every page", "Stores page data", "Creates the pages folder"],
          "Pages register themselves with dash.register_page; page_registry feeds the navbar."),
        Q("Why add server = app.server before deploying with gunicorn?", "gunicorn needs the underlying Flask app, and 'gunicorn app:server' looks for it", ["It turns on debug mode", "It is needed for callbacks", "It sets the port"],
          "Without it gunicorn fails with 'Failed to find attribute server'."),
    ],
    6: [
        Q("What should come first in a capstone?", "The question a stakeholder needs answered", ["The chart types", "The colour theme", "The deployment platform"],
          "The question decides the data, the charts and what to leave out."),
        Q("In the Superstore data, which region has the lowest profit margin?", "Central (7.9%)", ["West", "East", "South"],
          "Central brings in 22% of sales but only 14% of profit; West has the best margin at 14.9%."),
        Q("Which layout suits a monitoring dashboard?", "KPI cards on top, a wide primary chart, detail charts below", ["Twelve equal charts in a grid", "A single table", "Filters scattered between charts"],
          "Summary first, detail on demand — and the most important number top-left."),
        Q("Where do filters belong?", "Together in one bar or sidebar", ["Next to each chart they affect", "At the bottom", "On a separate page"],
          "One place to change everything; filters between charts get missed."),
        Q("Which title is an insight statement?", "'Central earns 22% of sales but only 14% of profit'", ["'Sales by Region'", "'Region Chart 2014–2017'", "'Profit Overview'"],
          "It states the finding, so the reader knows what to look for."),
        Q("What is 'greying out'?", "Showing the key element in colour and everything else in muted grey", ["Using a grey background", "Hiding outliers", "Making the chart black and white for printing"],
          "When only one bar has colour, the eye goes straight to it."),
        Q("A user clears the region dropdown (multi=True). What reaches the callback?", "None or an empty list", ["Every region", "An error message", "The previous value"],
          "Treat it as 'no filter': dff = df[df['Region'].isin(r)] if r else df."),
        Q("Which input carries the bar a user clicked?", "Input('chart', 'clickData')", ["Input('chart', 'figure')", "Input('chart', 'n_clicks')", "State('chart', 'value')"],
          "clickData holds the clicked points, e.g. clickData['points'][0]['x']."),
        Q("In a stakeholder walkthrough, when do you state the headline finding?", "Right after a short context, before the evidence", ["At the very end", "Only if asked", "Before saying what the data is"],
          "Context → finding → evidence → so what → now what."),
        Q("What is the 'remove test' in a design critique?", "Remove a chart; if nothing is lost, leave it out", ["Remove the colour to test print", "Remove all titles", "Remove the filters"],
          "Every chart must earn its space."),
    ],
}
QUIZ_INTROS = {
    1: "Test your knowledge of why we visualise, choosing charts by data type, colour and accessibility, and Tufte's principles.",
    2: "Test your knowledge of Matplotlib's Figure and Axes, core chart types, labels and legends, multi-panel layouts and exporting.",
    3: "Test your knowledge of seaborn's data format, palettes, distribution and categorical plots, heatmaps and figure-level grids.",
    4: "Test your knowledge of Plotly Express, graph objects, hover templates, animation, maps and exporting.",
    5: "Test your knowledge of Dash layouts, callbacks with Input, Output and State, core components, multi-page apps and deployment.",
    6: "Test your knowledge of EDA for storytelling, dashboard layout, drill-downs, insight titles and presenting to stakeholders.",
}


# ── apply ───────────────────────────────────────────────────────────────────────────────────────────────────
WIRE = re.compile(r"\n<h3>Standard Dashboard Layout Templates</h3>\n<pre>.*?</pre>", re.S)


def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    if WIRE.search(lf.text):            # the ASCII wireframes become the wireframes diagram
        lf.text = WIRE.sub("", lf.text, count=1)
        log.append("removed ASCII wireframes (dataviz-w6-l2)")
    for key, src, alt, cap, pos in FIGURES:
        if not lf.has(key, src):
            obj = {"type": "figure", "src": src, "alt": alt, "caption": cap}
            lf.insert_before_exercise(key, obj) if pos == "ex" else lf.insert_after(key, pos, obj)
            log.append(f"figure   {key} ← {Path(src).stem}")
    for key, items in MISTAKES.items():
        if not (lf.has(key, "type:`mistakes`") or lf.has(key, "type:'mistakes'")):
            lf.insert_after(key, -1, {"type": "mistakes", "lang": "python", "items": items})
            log.append(f"mistakes {key} ({len(items)})")
    for key, items in RESOURCES.items():
        if not (lf.has(key, "type:`resources`") or lf.has(key, "type:'resources'")):
            lf.insert_after(key, -1, {"type": "resources", "items": items})
            log.append(f"deeper   {key} ({len(items)})")
    for k, wk in re.findall(rf"\nL\['({PREFIX}-w(\d)-l\d)'\]", lf.text):
        lf.set_top_field(k, "colab", f"assets/notebooks/{PREFIX}/week-{wk}.ipynb")
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    txt = re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt)
    for wk, intro in QUIZ_INTROS.items():
        txt = re.sub(rf"(L\['{PREFIX}-w{wk}-quiz'\][\s\S]*?\{{ type: ?'text', body: ?`<h2>[^<]*</h2><p>)[^<]*(</p>)",
                     lambda m: m.group(1) + intro + m.group(2), txt, count=1)
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log


WEEK_NAMES = {1: "Visualisation Principles & Chart Selection", 2: "Matplotlib Deep Dive", 3: "Statistical Visualisation with Seaborn",
              4: "Interactive Charts with Plotly", 5: "Dashboard Development with Plotly Dash", 6: "Capstone & Data Storytelling"}
INSTALLS = {   # Colab ships matplotlib, seaborn and plotly; these weeks need newer or extra packages
    4: "# Plotly 6+ for scatter_map / density_map, Kaleido for static export (Kaleido 1.x drives Chrome)\n"
       "%pip install -q -U plotly kaleido\n!plotly_get_chrome -y",
    5: "# Dash and Bootstrap components (Dash apps show inside the notebook: app.run() renders the app below the cell)\n"
       "%pip install -q -U dash dash-bootstrap-components",
    6: "# Dash and Bootstrap components for the capstone app\n%pip install -q -U dash dash-bootstrap-components",
}
WEEK_NOTES = {
    5: "> **Dash in Colab:** `app.run()` shows the running app right under the cell. Re-run the cell after editing the code. "
       "Multi-page examples are written to files with `%%writefile`; run those as a script on your own computer (`python app.py`).",
    6: "> **Data:** download the *Superstore Dataset* from Kaggle (9,994 orders), then upload `superstore.csv` with the "
       "**Files** panel on the left before running the cells below.",
}
DB_TITLES = None


def lesson_title(key: str) -> str:
    global DB_TITLES
    if DB_TITLES is None:
        seed = (ROOT / f"admin/seed-{PREFIX}-course.html").read_text(encoding="utf-8")
        DB_TITLES = dict(re.findall(rf"\['({PREFIX}-w\d-(?:l\d|quiz))',\s*'((?:[^'\\]|\\.)*)'", seed))
    return DB_TITLES.get(key, key).replace("\\'", "'")


def build_notebooks() -> list[str]:
    sys.path.insert(0, str(ROOT / "tools"))
    from lesson_runner import blocks  # noqa: E402
    text = (ROOT / "content/lessons" / FILE).read_text(encoding="utf-8")
    code_by_key: dict[str, list[str]] = {}
    for key, n, src, *_ in blocks(text):
        code_by_key.setdefault(key, []).append(src)
    BT = chr(96)
    ex_re = re.compile(r"\{\s*type:\s*'exercise',\s*title:\s*'((?:[^'\\]|\\.)*)',\s*(?:body:\s*" + BT + r"((?:[^" + BT + r"\\]|\\.)*)" + BT + r",\s*)?hint:\s*'((?:[^'\\]|\\.)*)'", re.S)
    out = []
    for wk in range(1, 7):
        keys = sorted(set(re.findall(rf"\nL\['({PREFIX}-w{wk}-l\d)'\]", text)))
        cells = [("markdown", f"# {COURSE} — Week {wk}: {WEEK_NAMES[wk]}\n"
                              "**Data Science Academia** · practice notebook\n\n"
                              "Run each cell with **Shift + Enter**, top to bottom — later cells reuse variables from earlier ones. "
                              "The datasets come with seaborn and Plotly (they download on first use), so you need nothing on your computer.\n\n"
                              "> Tip: **File → Save a copy in Drive** first, so your edits are kept.")]
        if wk in WEEK_NOTES:
            cells.append(("markdown", WEEK_NOTES[wk]))
        if wk in INSTALLS:
            cells.append(("code", "# Run once per session\n" + INSTALLS[wk]))
        for key in keys:
            cells.append(("markdown", f"## {lesson_title(key)}\n*Lesson `{key}` in the student portal — read it alongside this notebook.*"))
            for src in code_by_key.get(key, []):
                fm = re.match(r"#\s*([\w-]+\.py)\b(.*)", src)   # a file to save (app.py, pages/overview.py), not a cell to run
                if fm:
                    name = ("pages/" if "pages/" in fm.group(2) else "") + fm.group(1)
                    if name.startswith("pages/"):
                        cells.append(("code", "import os\nos.makedirs('pages', exist_ok=True)"))
                    cells.append(("code", f"%%writefile {name}\n{src}"))
                else:
                    cells.append(("code", src))
            for et, eb, hint in ex_re.findall(LessonFile(FILE).body(key)):
                et = et.replace("\\'", "'")
                cells.append(("markdown", f"### ✏️ Exercise: {et}\n{hint.replace(chr(92) + chr(39), chr(39))}\n\n*A full solution is in the portal lesson.*"))
                cells.append(("code", "# Your solution here\n"))
        path = ROOT / f"assets/notebooks/{PREFIX}" / f"week-{wk}.ipynb"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(notebook(cells, f"Week {wk}"), encoding="utf-8", newline="\n")
        out.append(f"{path.relative_to(ROOT)}  ({len(cells)} cells)")
    return out


def build_sql() -> str:
    L = [f"-- {COURSE} — portal update (generated by tools/course_enhancements/{PREFIX}_course.py)",
         "-- Paste into Supabase → SQL Editor → Run. Safe to re-run. Student progress is untouched (lessons keep their ids).",
         "begin;", "",
         "alter table public.quiz_questions add column if not exists explanation text;",
         "alter table public.quiz_questions add column if not exists code text;", "",
         "-- quizzes: 10 questions per week, balanced answer positions, with explanations",
         f"delete from public.quiz_questions where lesson_id in (select id from public.lessons where content_url like '{PREFIX}-w%-quiz');"]
    for wk, qs in QUIZZES.items():
        rows = []
        slots = [0, 1, 2, 3] * 3
        random.Random(f"{PREFIX}-w{wk}").shuffle(slots)
        for i, q in enumerate(qs):
            wrong, _ = shuffled_quiz(q["q"], q["wrong"][0], q["wrong"][1:], f"{PREFIX}-w{wk}-{i}")
            ci = slots[i]
            opts = wrong[:ci] + [q["right"]] + wrong[ci:]
            rows.append(f"  ({i}, {sql_text(q['q'])}, {sql_text(json.dumps(opts, ensure_ascii=False))}::jsonb, {ci}, {sql_text(q['why'])}, {sql_text(q['code'])})")
        L.append("insert into public.quiz_questions (lesson_id, order_index, question, options, correct_index, explanation, code)")
        L.append("select l.id, v.o, v.q, v.opts, v.ci, v.ex, v.code from public.lessons l, (values\n" + ",\n".join(rows) +
                 f"\n) as v(o, q, opts, ci, ex, code) where l.content_url = '{PREFIX}-w{wk}-quiz';")
    L += ["", "commit;", "",
          f"-- check: expect {sum(len(v) for v in QUIZZES.values())} questions, answers spread over positions 0–3",
          "select correct_index, count(*) from public.quiz_questions q join public.lessons l on l.id = q.lesson_id",
          f"where l.content_url like '{PREFIX}-w%-quiz' group by 1 order by 1;"]
    path = ROOT / f"docs/private/sql/{PREFIX}-course.sql"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    return str(path.relative_to(ROOT))


if __name__ == "__main__":
    assert all(len(v) == 10 for v in QUIZZES.values())
    if "--sql-only" not in sys.argv:
        for line in apply_content():
            print(" ", line)
        for line in build_notebooks():
            print(" ", line)
    print("  SQL →", build_sql())
