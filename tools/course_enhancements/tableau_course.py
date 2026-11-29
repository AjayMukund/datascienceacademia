"""Tableau — portal course enhancement (Nov 2026 review).

    python tools/course_enhancements/tableau_course.py

Idempotent. Writes:
  content/lessons/tableau-content.js   diagrams, common-mistake boxes, "Go deeper" links, practice-file link, exercise colouring
  docs/private/sql/tableau-course.sql  50 new quiz questions with explanations, for the owner to paste into Supabase
The course uses Tableau's built-in Sample - Superstore data (ships with Tableau Desktop and Tableau Public), so the
only practice file is assets/data/tableau/targets.csv for the data-blending exercise. Tableau does not run in Colab,
so there are no notebooks.
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, shuffled_quiz, sql_text  # noqa: E402

FILE = "tableau-content.js"
COURSE = "Tableau"
PREFIX = "tableau"
D = "assets/lessons/tableau/diagrams/"
PRACTICE = {"tableau-w1-l2": "assets/data/tableau/targets.csv"}
LESSON_TITLES: dict[str, str] = {}      # every portal title already matches its lesson

# lesson → (src, alt, caption, insert after section N)
FIGURES = {
    "tableau-w1-l1": (D + "pills.svg", "Two-by-two grid: dimension or measure against discrete (blue) or continuous (green), with example pills in each cell",
                      "Blue/green is about discrete vs continuous — not about dimension vs measure.", 1),
    "tableau-w1-l2": (D + "combine-data.svg", "A join adds a Returned column, a union stacks January and February rows, and a blend shows Superstore sales beside targets from a CSV",
                      "Join or relate tables from the same source; union files with the same columns; blend when the data lives in different sources.", 1),
    "tableau-w1-l4": (D + "order-of-operations.svg", "Tableau's order of operations from extract filters through context filters, sets and FIXED, dimension filters, INCLUDE and EXCLUDE, measure filters and table calculations",
                      "When a filter seems to be ignored, check where it sits in this order.", 0),
    "tableau-w2-l5": (D + "box-plot.svg", "Annotated box plot: whiskers, first and third quartiles, the median and outliers beyond the whiskers",
                      "Tableau's whiskers reach the furthest point within 1.5 × IQR of the box by default.", 0),
    "tableau-w3-l3": (D + "table-calc.svg", "Monthly sales for 2023 and 2024 with a running total that moves across the months and restarts in 2024",
                      "Addressing is the direction the calculation moves; partitioning is where it starts again.", 1),
    "tableau-w3-l4": (D + "lod-levels.svg", "FIXED Region is coarser than a Region by Category view, INCLUDE Customer ID is finer, and EXCLUDE removes one dimension",
                      "An LOD expression changes the level at which the aggregation is done.", 1),
    "tableau-w4-l1": (D + "containers.svg", "A vertical root container holding a title row and two horizontal containers of charts, with a floating legend on top",
                      "Plan the containers first; drop the sheets in second.", 1),
    "tableau-w5-l1": (D + "live-extract.svg", "A live connection queries the source on every click; an extract answers from a local hyper file that is refreshed on a schedule",
                      "Extracts trade freshness for speed — the refresh schedule decides how fresh.", 0),
}


# Expected-result charts (tools/diagrams/tableau_charts.py, from Tableau's own Superstore file) — placed before the exercise
C = "assets/lessons/tableau/charts/"
YEARS = " Newer Tableau versions move Superstore's dates to later years; the values are the same."
CHARTS = {
    "tableau-w1-l3": (C + "subcategory-profit.png", "Horizontal bars of sales for 17 sub-categories, coloured from orange (loss) to blue (profit); Tables is orange",
                      "What your finished exercise should look like: Phones and Chairs sell most, Tables loses money."),
    "tableau-w1-l4": (C + "top10-context.png", "Two bar charts of South's sales: the overall top 10 and South's own top 10, differing in four sub-categories",
                      "Left: Region as a normal filter. Right: Region in context. Furnishings and Paper replace Bookcases and Copiers."),
    "tableau-w2-l1": (C + "monthly-trend.png", "Monthly sales line with a dashed linear trend line, R squared 0.25",
                      "The trend line rises, but R² is only 0.25 — most of the month-to-month movement is seasonality." + YEARS),
    "tableau-w2-l3": (C + "discount-profit.png", "Scatter of average discount against profit for every order, coloured by category, with a downward trend line",
                      "One mark per order. Above about 20% discount, most orders sit below zero profit."),
    "tableau-w2-l4": (C + "dual-axis.png", "Monthly sales as bars on the left axis and profit ratio as a line on the right axis",
                      "Two units, two axes — and the axes are deliberately not synchronised." + YEARS),
    "tableau-w2-l5": (C + "distribution.png", "Histogram of sales per order line with a long right tail, and box plots of sales by category on a log scale",
                      "Most order lines are under $200; Technology and Furniture lines are typically larger than Office Supplies."),
    "tableau-w3-l3": (C + "ytd-total.png", "Four lines of year-to-date sales by month, one per year, each restarting in January",
                      "YTD Total restarts every January; each year finishes higher than the last."),
    "tableau-w3-l4": (C + "cohort-retention.png", "Heatmap of the share of each quarterly customer cohort that ordered again in each later quarter",
                      "Cohorts by first-order quarter (a FIXED LOD). Most of Superstore's customers first ordered in the first year."),
}

M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {  # key: (lang, items)
    "tableau-w1-l2": ("calc", [M("Dividing by a blended field without aggregating it",
                                "[Sales] / [targets.csv].[Target]",
                                "SUM([Sales]) / SUM([targets.csv].[Target])",
                                "A blend joins the two sources after each is aggregated, so fields from the secondary source can only be used aggregated.")]),
    "tableau-w1-l3": ("text", [M("A discrete month when you wanted a timeline",
                                "MONTH(Order Date)  — blue pill\n→ 12 headers, Jan–Dec,\n   all years added together",
                                "MONTH(Order Date)  — green pill\n→ one point per month\n   on a continuous time axis",
                                "The date menu has two MONTH entries. The first (discrete date part) groups every January together; the second (continuous date value) keeps each month of each year.")]),
    "tableau-w1-l4": ("text", [M("Top N that ignores your Region filter",
                                "Filters: Region = South\n         Sub-Category: Top 10 by SUM(Sales)\n→ the overall top 10, shown for South",
                                "Filters: Region = South  (Add to Context)\n         Sub-Category: Top 10 by SUM(Sales)\n→ South's own top 10",
                                "Top N filters run before ordinary dimension filters. Putting the Region filter in context makes it run first.")]),
    "tableau-w2-l3": ("calc", [M("Mixing a row value with an aggregate",
                                'IF [Profit] < PERCENTILE([Profit], 0.05)\nTHEN "Outlier" END',
                                'IF [Profit] < { FIXED : PERCENTILE([Profit], 0.05) }\nTHEN "Outlier" END',
                                "[Profit] is one row; PERCENTILE(…) is an aggregate. Tableau refuses to mix them. A FIXED LOD turns the percentile into a value available on every row."),
                               M("Adding up discounts",
                                 "Columns: SUM(Discount)\nDetail: Order ID\n→ an order with 3 lines at 20% shows 60%",
                                 "Columns: AVG(Discount)\nDetail: Order ID",
                                 "Discount is a rate on each order line. Summing rates across an order's lines gives a meaningless number — average them.")]),
    "tableau-w2-l4": ("text", [M("Synchronising axes with different units",
                                "Dual axis: SUM(Sales) and [Profit Ratio]\nRight axis → Synchronize Axis\n→ the ratio line lies flat at 0",
                                "Dual axis: SUM(Sales) and [Profit Ratio]\nLeave the axes independent,\ntitle both axes",
                                "Synchronising forces both measures onto the same scale. Sales in thousands and a ratio below 1 cannot share a scale; synchronise only when the units match.")]),
    "tableau-w3-l1": ("calc", [M("Mixing aggregate and non-aggregate fields",
                                "[Profit] / SUM([Sales])",
                                "SUM([Profit]) / SUM([Sales])",
                                "Every field in a calculation must be at the same level: all row-level or all aggregated. For a ratio you usually want both aggregated, so the ratio is right at any level of the view."),
                               M("Expecting LOG to be the natural log",
                                 "LOG([Sales])   // log base 10 in Tableau",
                                 "LN([Sales])    // natural log\nLOG([Sales], 2) // base 2",
                                 "In Tableau LOG defaults to base 10. Use LN for the natural logarithm.")]),
    "tableau-w3-l2": ("calc", [M("Using CASE for ranges",
                                'CASE\n  WHEN [Sales] >= 10000 THEN "High"\n  WHEN [Sales] >= 5000 THEN "Medium"\n  ELSE "Low"\nEND',
                                'IF [Sales] >= 10000 THEN "High"\nELSEIF [Sales] >= 5000 THEN "Medium"\nELSE "Low"\nEND',
                                "Tableau's CASE compares one expression with exact values (CASE [Ship Mode] WHEN \"First Class\" …). It has no WHEN condition form — use IF/ELSEIF for ranges and conditions.")]),
    "tableau-w3-l3": ("text", [M("Calling a running total \"year to date\"",
                                "Running Total of SUM(Sales)\nalong a continuous month axis\n→ keeps adding across years",
                                "YEAR(Order Date) and MONTH(Order Date) in the view\nQuick Table Calculation → YTD Total\n(restarts every year)",
                                "A running total only restarts where you partition it. To restart each January, Year must be in the view and the calculation must restart every year.")]),
    "tableau-w3-l4": ("calc", [M("Dividing by an LOD without aggregating it",
                                "SUM([Sales]) / { FIXED [Region] : SUM([Sales]) }",
                                "SUM([Sales]) / MIN({ FIXED [Region] : SUM([Sales]) })",
                                "An LOD expression returns a row-level value, so mixing it with SUM gives \"cannot mix aggregate and non-aggregate\". Wrap it in MIN, MAX or ATTR — the value is the same on every row of the region."),
                               M("A FIXED LOD that ignores your filter",
                                 "Filter: Region = West (blue pill)\n{ FIXED [Customer ID] : SUM([Sales]) }\n→ still counts every region",
                                 "Filter: Region = West → Add to Context (grey)\n{ FIXED [Customer ID] : SUM([Sales]) }",
                                 "FIXED is computed before dimension filters. Context filters run before FIXED, so put the filter in context when the LOD should respect it.")]),
    "tableau-w3-l5": ("calc", [M("A parameter that nothing uses",
                                "Create Parameter \"Top N\" → Show Parameter\n// moving the slider changes nothing",
                                "[In Top N] = RANK(SUM([Sales])) <= [Top N]\n// put [In Top N] on Filters → True",
                                "A parameter is only a value. It does something once a calculated field, filter, reference line or bin size uses it.")]),
    "tableau-w4-l2": ("text", [M("Typing field names into a URL action",
                                "https://example.com/product/[Product ID]",
                                "https://example.com/product/<Product ID>\n(insert it with the ▸ Insert menu)",
                                "URL actions replace fields written in angle brackets with the clicked mark's value. Square brackets are sent as literal text.")]),
    "tableau-w5-l1": ("text", [M("A relative date filter on historical data",
                                "Extract filter: Order Date\n→ Relative date → Last 2 years\n→ 0 rows",
                                "Extract filter: Order Date\n→ Years → tick the latest two\n   years in your data",
                                "Relative dates count back from today. Superstore's orders are years in the past, so \"last 2 years\" matches nothing. Filter on the years that exist.")]),
    "tableau-w5-l4": ("text", [M("Red–green for good and bad",
                                "Colour: Red-Green Diverging",
                                "Colour: Orange-Blue Diverging\n(or Tableau's Color Blind palette)",
                                "About 1 in 12 men cannot tell red from green. Orange–blue keeps the good/bad contrast for everyone.")]),
    "tableau-w5-l5": ("calc", [M("A table-calculation YoY in a single number",
                                "(SUM([Sales]) - LOOKUP(SUM([Sales]), -1))\n  / LOOKUP(SUM([Sales]), -1)\n// BAN with no Year in the view → blank",
                                "SUM(IF YEAR([Order Date]) = { MAX(YEAR([Order Date])) }\n    THEN [Sales] END)\n/ SUM(IF YEAR([Order Date]) = { MAX(YEAR([Order Date])) } - 1\n    THEN [Sales] END) - 1",
                                "LOOKUP needs a previous mark — a year in the view. A KPI number has only one mark. The LOD version finds the latest year itself, so it works anywhere.")]),
}

R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
H = "https://help.tableau.com/current/pro/desktop/en-us/"
RESOURCES = {
    "tableau-w1-l1": [R("Dimensions and measures, blue and green", H + "datafields_typesandroles.htm", "Docs"),
                      R("Tableau Public how-to videos", "https://public.tableau.com/app/learn/how-to-videos", "Video", "free")],
    "tableau-w1-l2": [R("Relate your data (relationships)", H + "relate_tables.htm", "Docs"),
                      R("Union your data", H + "union.htm", "Docs"),
                      R("Blend your data", H + "multiple_connections.htm", "Docs")],
    "tableau-w1-l3": [R("Build a bar chart", H + "buildexamples_bar.htm", "Docs"),
                      R("Build a line chart", H + "buildexamples_line.htm", "Docs")],
    "tableau-w1-l4": [R("Tableau's order of operations", H + "order_of_operations.htm", "Docs"),
                      R("Filter data from your views", H + "filtering.htm", "Docs")],
    "tableau-w1-l5": [R("Annotate marks, points and areas", H + "annotations_annotations_add.htm", "Docs"),
                      R("Create views in tooltips (Viz in Tooltip)", H + "viz_in_tooltip.htm", "Docs")],
    "tableau-w2-l1": [R("Add trend lines", H + "trendlines_add.htm", "Docs"),
                      R("Forecast data", H + "forecast_create.htm", "Docs"),
                      R("Reference lines, bands and distributions", H + "reference_lines.htm", "Docs")],
    "tableau-w2-l2": [R("Get started mapping with Tableau", H + "maps_build.htm", "Tutorial"),
                      R("Create maps with multiple marks layers", H + "maps_marks_layers.htm", "Docs")],
    "tableau-w2-l3": [R("Build a scatter plot", H + "buildexamples_scatter.htm", "Docs"),
                      R("Find clusters in data", H + "clustering.htm", "Docs")],
    "tableau-w2-l4": [R("Compare two measures using dual axes", H + "multiple_measures.htm", "Docs")],
    "tableau-w2-l5": [R("Build a histogram", H + "buildexamples_histogram.htm", "Docs"),
                      R("Build a box plot", H + "buildexamples_boxplot.htm", "Docs")],
    "tableau-w3-l1": [R("Get started with calculations", H + "calculations_calculatedfields_create.htm", "Docs"),
                      R("Date functions", H + "functions_functions_date.htm", "Reference")],
    "tableau-w3-l2": [R("Logical functions (IF, CASE, IIF…)", H + "functions_functions_logical.htm", "Reference")],
    "tableau-w3-l3": [R("Table calculations", H + "calculations_tablecalculations.htm", "Docs"),
                      R("Quick table calculations", H + "calculations_tablecalculations_quick.htm", "Docs")],
    "tableau-w3-l4": [R("Level of detail expressions", H + "calculations_calculatedfields_lod.htm", "Docs"),
                      R("FIXED level of detail expressions", H + "calculations_calculatedfields_lod_fixed.htm", "Docs")],
    "tableau-w3-l5": [R("Create parameters", H + "parameters_create.htm", "Docs"),
                      R("Parameter actions", H + "actions_parameters.htm", "Docs")],
    "tableau-w4-l1": [R("Size and lay out your dashboard", H + "dashboards_organize_floatingandtiled.htm", "Docs")],
    "tableau-w4-l2": [R("Actions", H + "actions.htm", "Docs"),
                      R("URL actions", H + "actions_url.htm", "Docs")],
    "tableau-w4-l3": [R("Create sets", H + "sortgroup_sets_create.htm", "Docs"),
                      R("Set actions", H + "actions_sets.htm", "Docs")],
    "tableau-w4-l4": [R("Stories", H + "stories.htm", "Docs")],
    "tableau-w4-l5": [R("Create dashboard layouts for different device types", H + "dashboards_dsd_create.htm", "Docs")],
    "tableau-w5-l1": [R("Extract your data", H + "extracting_data.htm", "Docs")],
    "tableau-w5-l2": [R("Save workbooks to Tableau Public", H + "publish_workbooks_tableaupublic.htm", "Docs"),
                      R("Tableau Embedding API v3", "https://help.tableau.com/current/api/embedding_api/en-us/index.html", "Docs")],
    "tableau-w5-l3": [R("Create a performance recording", H + "perf_record_create_desktop.htm", "Docs"),
                      R("Optimise workbook performance", H + "performance_tips.htm", "Docs")],
    "tableau-w5-l4": [R("Visual best practices (Tableau Blueprint)", "https://help.tableau.com/current/blueprint/en-us/bp_visual_best_practices.htm", "Guide")],
    "tableau-w5-l5": [R("Tableau Public gallery — Viz of the Day", "https://public.tableau.com/app/discover/viz-of-the-day", "Gallery", "ideas for layouts")],
}

Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [Q("What does a field's colour — blue or green — tell you in Tableau?", "Blue is discrete (headers), green is continuous (an axis)",
          ["Blue is a dimension, green is a measure", "Blue is text, green is a number", "Blue is from Excel, green from a database"],
          "Dimension/measure is a separate choice. Most dimensions are discrete and most measures continuous, but either can be switched."),
        Q("You drag Sales onto Rows. What does Tableau do?", "Creates an axis and aggregates Sales (SUM by default)",
          ["Creates one row header per sales value", "Lists every order as text", "Nothing until you pick a chart in Show Me"],
          "Measures are aggregated to the level of the dimensions in the view; continuous measures draw an axis."),
        Q("Which date option gives a monthly timeline from Order Date?", "MONTH from the second (continuous) group of the date menu",
          ["MONTH from the first (discrete) group", "YEAR", "Exact date as a dimension"],
          "The discrete MONTH groups all Januaries together; the continuous MONTH keeps each month of each year on a time axis."),
        Q("What is the difference between a join and a union?", "A join adds columns from a matching table; a union adds rows from tables with the same columns",
          ["A join adds rows; a union adds columns", "They are the same", "A union only works with databases"],
          "Join (or relate) Orders to Returns on Order ID; union January.csv and February.csv."),
        Q("When is data blending the right tool?", "The data is in two different sources and you combine them in one view on a shared field",
          ["Both tables are in the same Excel file", "You want to add rows from monthly files", "You want to filter by a parameter"],
          "Blending queries each source separately, aggregates, then links on the common dimension (the orange chain link)."),
        Q("Which calculation works with a blended secondary source?", "SUM([Sales]) / SUM([targets.csv].[Target])",
          ["[Sales] / [targets.csv].[Target]", "[Sales] / SUM([Target])", "ATTR([Sales]) / [Target]"],
          "Fields from the secondary source arrive aggregated, so the calculation must be aggregate on both sides."),
        Q("A sheet has a Top 10 Sub-Category filter and Region = South. Without context filters, which 10 sub-categories appear?", "The overall top 10, shown with East's sales",
          ["South's own top 10", "All 17 sub-categories", "Nothing — the filters conflict"],
          "Top N is computed before ordinary dimension filters. Add Region to context to rank within South."),
        Q("What happens when you right-click a filter and choose Add to Context?", "It runs before Top N, sets and FIXED LODs, and its pill turns grey",
          ["It is applied to every workbook", "It becomes a parameter", "It is hidden from viewers"],
          "Context filters create the smaller table that later filters and calculations work on."),
        Q("How does a highlighter differ from a filter?", "It keeps every mark visible and fades the ones that don't match",
          ["It removes the marks that don't match", "It only works on maps", "It changes the data source"],
          "Highlighting keeps context; filtering removes it."),
        Q("What does Viz in Tooltip do?", "Shows another sheet inside the tooltip, filtered to the hovered mark",
          ["Opens a new dashboard", "Exports the sheet as an image", "Adds a URL link to the tooltip"],
          "Insert → Sheets in the tooltip editor; the inserted sheet is filtered to the mark under the pointer."),
        ],
    2: [Q("A trend line has R² = 0.03. What does that mean?", "The line explains almost none of the variation — the trend is weak",
          ["The trend is 3% per month", "The line is 97% accurate", "There are only 3 data points"],
          "R² is the share of variation explained by the model. Also check the p-value before claiming a trend."),
        Q("Which method does Tableau's built-in forecast use?", "Exponential smoothing", ["Linear regression only", "A neural network", "A moving average of three months"],
          "Tableau picks an exponential smoothing model and can detect trend and seasonality."),
        Q("How do you turn a symbol map of states into a filled map?", "Change the mark type to Map, then put a measure on Colour",
          ["Change the mark type to Circle", "Drag the state onto Size", "Use a dual axis on Latitude"],
          "Filled maps need a geographic field Tableau can draw as a polygon, such as country or state."),
        Q("Tableau shows \"12 unknown\" in the corner of a map. What does it mean?", "12 locations could not be geocoded — click it to fix them or use your own latitude/longitude",
          ["12 marks are hidden by a filter", "12 rows contain errors", "12 layers are turned off"],
          "Edit Locations can match ambiguous names; otherwise join a table of coordinates."),
        Q("You put two measures on a scatter plot and see one dot. Why?", "There is no dimension on Detail, so everything is aggregated into one mark",
          ["The measures are identical", "The axis range is too small", "Scatter plots need a date"],
          "Add a dimension such as Order ID or Customer Name to Detail to get one mark per member."),
        Q("For a Discount-vs-Profit scatter with one mark per order, how should Discount be aggregated?", "AVG — discounts are rates and should not be added up",
          ["SUM", "COUNT", "MAX of SUM"], "An order with several lines would show a summed discount above 100%. Average the rate."),
        Q("What is a dual-axis chart?", "Two measures in one pane, each with its own axis (left and right)",
          ["Two charts side by side", "One measure drawn twice", "A chart with two date axes"],
          "Drag the second measure to the right edge of the axis, or right-click its pill → Dual Axis."),
        Q("When should you synchronise the two axes of a dual-axis chart?", "When both measures are in the same units",
          ["Always", "Never", "Only when one measure is a percentage"],
          "Synchronising puts both on one scale — right for Sales and Profit, wrong for Sales and a ratio."),
        Q("How far do the whiskers reach in Tableau's default box plot?", "To the furthest data point within 1.5 × IQR of the box",
          ["To the minimum and maximum", "To 2 standard deviations", "To the 5th and 95th percentiles"],
          "Points beyond the whiskers are drawn as possible outliers. You can switch whiskers to the full data range."),
        Q("What does a histogram need in Tableau?", "Bins of a measure on one axis and a count on the other",
          ["Two dimensions", "A date and a measure", "A dual axis"],
          "Right-click the measure → Create → Bins (or use Show Me); then count rows in each bin."),
        ],
    3: [Q("Why does this calculation fail?", "It mixes a row-level field with an aggregate",
          ["Division is not allowed in calculated fields", "Profit must be a parameter", "SUM needs two arguments"],
          "Make both sides aggregate — SUM([Profit]) / SUM([Sales]) — or both row-level.", "[Profit] / SUM([Sales])"),
        Q("What does LOG([Sales]) return in Tableau?", "The base-10 logarithm", ["The natural logarithm", "The base-2 logarithm", "An error"],
          "Use LN for the natural logarithm, or LOG(x, base) for another base."),
        Q("Why use DATETRUNC('month', [Order Date]) rather than DATENAME('month', [Order Date]) for a time axis?", "DATETRUNC returns a date, which sorts in time order",
          ["DATENAME is slower", "DATETRUNC returns the month name", "DATENAME only works on extracts"],
          "DATENAME returns text such as \"April\", which sorts alphabetically."),
        Q("Which statement about Tableau's CASE is true?", "It compares one expression with exact values; use IF for ranges",
          ["It accepts WHEN conditions like WHEN [Sales] > 100", "It cannot have an ELSE", "It only works on numbers"],
          "CASE [Ship Mode] WHEN \"First Class\" THEN … is valid; CASE WHEN [Sales] > 100 is not."),
        Q("What does ZN([Profit]) return when Profit is null?", "0", ["NULL", "An empty string", "An error"],
          "ZN (zero if null) avoids gaps; IFNULL(expr, value) lets you choose the replacement."),
        Q("Table calculations are computed on…", "The aggregated values already in the view",
          ["Every row of the data source", "The extract before it is built", "Only the first 1,000 rows"],
          "That is why moving a dimension in the view can change a table calculation's result."),
        Q("In a table calculation, what does partitioning control?", "Where the calculation starts again (for example every year)",
          ["The direction it moves", "The colour of the marks", "Which rows are filtered out"],
          "Addressing is the direction; partitioning fields restart it."),
        Q("A FIXED LOD and a normal Region filter (blue pill) are on the same sheet. What happens?", "The FIXED LOD ignores the Region filter unless it is added to context",
          ["The filter always applies to the LOD", "The LOD returns null", "Tableau shows an error"],
          "FIXED is computed after context filters but before dimension filters."),
        Q("How does INCLUDE differ from FIXED?", "INCLUDE adds a dimension to the view's level (finer); FIXED uses only the dimensions you list",
          ["INCLUDE ignores all filters", "They are identical", "INCLUDE only works with dates"],
          "AVG({ INCLUDE [Customer ID] : SUM([Sales]) }) gives average sales per customer at whatever level the view is."),
        Q("What is a parameter?", "A single value a viewer can change, used by calculations, filters, reference lines or bins",
          ["A filter that removes data by itself", "A copy of a dimension", "A saved data source"],
          "A parameter does nothing until something uses it."),
        ],
    4: [Q("What is the difference between tiled and floating objects on a dashboard?", "Tiled objects share the layout grid; floating objects sit on top at a fixed position and size",
          ["Tiled objects are hidden on phones", "Floating objects cannot be filtered", "There is no difference"],
          "Use tiled for the main layout and floating sparingly for legends, logos or overlays."),
        Q("How do you place an object as floating while dragging it onto a dashboard?", "Hold Shift while dragging", ["Hold Ctrl while dragging", "Double-click the sheet", "Right-click → Tile"],
          "Or drop it tiled and choose Floating from its menu."),
        Q("What does the funnel icon on a dashboard sheet do?", "Uses that sheet as a filter for the other sheets (creates a filter action)",
          ["Adds a filter card", "Removes all filters", "Exports the data"],
          "It is the one-click way to create a filter action; edit it later in Dashboard → Actions."),
        Q("What does a highlight action do?", "Emphasises related marks in other sheets without removing anything",
          ["Removes unselected marks", "Opens a web page", "Changes a parameter"],
          "Filter actions remove data; highlight actions only change emphasis."),
        Q("How are field values inserted into a URL action?", "In angle brackets, e.g. https://example.com/p/<Product ID>",
          ["In square brackets, e.g. [Product ID]", "With a $ sign", "They cannot be"],
          "Use the Insert menu in the URL action dialog to add the field."),
        Q("What does a set action do?", "Changes which members are in a set when the viewer clicks or selects marks",
          ["Creates a new data source", "Sorts the view", "Hides a sheet"],
          "Combine it with calculations like IF [Selected Customers] THEN [Sales] END for custom comparisons."),
        Q("A Top 5 set ignores a Region filter on the same sheet. What fixes it?", "Add the Region filter to context",
          ["Make the set fixed", "Convert the set to a parameter", "Move the set to Colour"],
          "Computed sets are evaluated before ordinary dimension filters, like FIXED LODs."),
        Q("What does a story point capture?", "The state of its sheet or dashboard — filters, highlights and parameter values",
          ["Only the sheet title", "A static image only", "The data source connection"],
          "Duplicate a point, change the state, and the story keeps both versions."),
        Q("What are device layouts for?", "Separate phone and tablet arrangements of the same dashboard",
          ["Copies of the data for each device", "Faster extracts on phones", "Printing to PDF"],
          "Add a Phone layout in Device Preview, then remove or rearrange objects for small screens."),
        Q("Which interaction should a phone layout avoid relying on?", "Hover", ["Tap / select", "Scrolling", "Filter cards"],
          "Touch screens have no hover — put key numbers in labels and use select actions."),
        ],
    5: [Q("What is a Tableau extract?", "A snapshot of the data stored in a fast columnar .hyper file",
          ["A live link to the database", "An exported image", "A copy of the workbook layout"],
          "Extracts are fast and work offline, but are only as fresh as their last refresh."),
        Q("What is true of Tableau Public?", "Everything saved to it is public, and data is saved as an extract",
          ["Workbooks can be kept private by default", "It supports live connections to company databases", "It needs a Creator licence"],
          "Never publish confidential data to Tableau Public."),
        Q("You add an extract filter Order Date → Relative date → Last 2 years to Superstore and get 0 rows. Why?", "Superstore's dates are in the past; relative dates count back from today",
          ["Extracts cannot filter dates", "Superstore has no Order Date", "Relative dates only work live"],
          "Filter on the years that exist in the data instead."),
        Q("Where do you schedule extract refreshes for a published workbook?", "On Tableau Server or Tableau Cloud (with Tableau Bridge for on-premises data on Cloud)",
          ["In Tableau Desktop's Format menu", "In the Excel file", "Extracts refresh themselves"],
          "Credentials must be embedded or stored so the server can connect on your behalf."),
        Q("Which licence lets someone edit a published workbook in the browser?", "Creator or Explorer", ["Viewer", "Any free account", "Tableau Reader"],
          "Viewers can look and interact but not edit."),
        Q("How do you see which part of a dashboard is slow?", "Help → Settings and Performance → Start Performance Recording",
          ["File → Export → Speed report", "Analysis → Forecast", "Data → Refresh"],
          "The recording shows every query, layout and render event with its duration."),
        Q("When does a context filter improve performance?", "When it cuts the data a lot (roughly ten times smaller)",
          ["Always", "Never", "Only on Tableau Public"],
          "Building the context table has a cost; small reductions are not worth it."),
        Q("A scatter plot draws 500,000 marks and is slow. What helps most?", "Aggregate to fewer marks (a coarser level of detail)",
          ["Add more colours", "Switch to a dual axis", "Add a trend line"],
          "Every mark has to be rendered; summarise before you plot."),
        Q("Which chart compares one KPI with its target most compactly?", "A bullet chart", ["A gauge", "A pie chart", "A 3D bar"],
          "A bullet chart shows the value, the target line and performance bands in a single bar."),
        Q("What does the five-second test check?", "Whether a new viewer can name the dashboard's main message within five seconds",
          ["Whether the dashboard loads in five seconds", "Whether the extract refreshes every five seconds", "Whether five charts fit on a page"],
          "If they cannot, simplify — usually by removing something."),
        ],
}
QUIZ_INTROS = {
    1: "Test your knowledge of the Tableau workspace, dimensions and measures, discrete and continuous fields, joins, unions and blends, filters and context, and tooltips.",
    2: "Test your knowledge of trend lines and forecasts, maps, scatter plots, dual-axis charts, histograms and box plots.",
    3: "Test your knowledge of calculated fields, logical functions, table calculations, level of detail expressions and parameters.",
    4: "Test your knowledge of dashboard layout, dashboard actions, sets and set actions, stories and device layouts.",
    5: "Test your knowledge of extracts and live connections, publishing, performance, and dashboard design principles.",
}
FORMULA = re.compile(r"\{\s*(FIXED|INCLUDE|EXCLUDE)|\b(IF|CASE)\b.*\b(THEN|WHEN)\b|\b(SUM|AVG|COUNTD|DATEDIFF|DATETRUNC|RANK)\(\[")


def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, (src, alt, cap, *pos) in FIGURES.items():
        if not lf.has(key, src):
            lf.insert_after(key, pos[0] if pos else 0, {"type": "figure", "src": src, "alt": alt, "caption": cap})
            log.append(f"figure   {key} ← {Path(src).stem}")
    for key, (src, alt, cap) in CHARTS.items():
        if not lf.has(key, src):
            lf.insert_before_exercise(key, {"type": "figure", "src": src, "alt": alt, "caption": cap})
            log.append(f"chart    {key} ← {Path(src).stem}")
    for key, (lang, items) in MISTAKES.items():
        if not (lf.has(key, "type:`mistakes`") or lf.has(key, "type:'mistakes'")):
            lf.insert_after(key, -1, {"type": "mistakes", "lang": lang, "items": items})
            log.append(f"mistakes {key} ({len(items)})")
    for key, items in RESOURCES.items():
        if not (lf.has(key, "type:`resources`") or lf.has(key, "type:'resources'")):
            lf.insert_after(key, -1, {"type": "resources", "items": items})
            log.append(f"deeper   {key} ({len(items)})")
    for key, path in PRACTICE.items():
        lf.set_top_field(key, "practice", path)
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    txt = re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt)
    # exercise solutions: colour formulas as Tableau calculations, plain click-steps as plain text
    def ex_lang(m):
        start = m.end()
        sol = txt[start:txt.find("` }", start)]
        return m.group(0).replace("{ type: 'exercise',", "{ type: 'exercise', lang: '" + ("calc" if FORMULA.search(sol) else "text") + "',")
    txt = re.sub(r"\{ type: 'exercise', (?!lang:)title:", ex_lang, txt)
    for wk, intro in QUIZ_INTROS.items():
        txt = re.sub(rf"(L\['{PREFIX}-w{wk}-quiz'\][^\n]*\n  \{{ type:'text', body:`<h2>[^<]*</h2><p>)[^<]*(</p>)", lambda m: m.group(1) + intro + m.group(2), txt)
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log


def build_sql() -> str:
    L = [f"-- {COURSE} — portal update (generated by tools/course_enhancements/{PREFIX}_course.py)",
         "-- Paste into Supabase → SQL Editor → Run. Safe to re-run. Student progress is untouched (lessons keep their ids).",
         "begin;", "",
         "-- 1) quiz explanation + code columns (harmless if they already exist)",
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
    print("  SQL →", build_sql())
