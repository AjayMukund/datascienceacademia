"""Power BI — portal course enhancement (Nov 2026 review).

    python tools/course_enhancements/powerbi_course.py

Idempotent. Writes:
  content/lessons/powerbi-content.js   diagrams, charts, common-mistake boxes, "Go deeper" links, practice-file links
  docs/private/sql/powerbi-course.sql  60 new quiz questions with explanations, for the owner to paste into Supabase
Order: tools/course_enhancements/powerbi_data.py (practice files) → tools/diagrams/powerbi_course.py → this script.
Power BI cannot run in Colab, so instead of notebooks every lesson links to the practice-file zip
(assets/data/powerbi/dsa-powerbi-practice.zip) and the exercises use those files.
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, shuffled_quiz, sql_text  # noqa: E402

FILE = "powerbi-content.js"
COURSE = "Power BI"
PREFIX = "powerbi"
D = "assets/lessons/powerbi/diagrams/"
C = "assets/lessons/powerbi/charts/"
PRACTICE = "assets/data/powerbi/dsa-powerbi-practice.zip"
LESSON_TITLES: dict[str, str] = {}      # every portal title already matches its lesson

# ── Diagrams and charts: lesson → (src, alt, caption) — placed after the lesson's first section ─────────────
FIGURES = {
    "powerbi-w1-l1": (D + "workflow.svg", "Five steps: get data, Power Query, model, report in Power BI Desktop, then publish to the Power BI Service",
                      "Desktop builds the report; the Service shares it, refreshes it and applies security."),
    "powerbi-w2-l1": (D + "applied-steps.svg", "Five applied steps from Source to Removed Duplicates, each an M expression that uses the step before it",
                      "Every click in Power Query writes one line of M. The last step is what loads into the model."),
    "powerbi-w2-l4": (D + "merge-append.svg", "Merge joins a Category column onto Sales rows by ProductID; Append stacks January and February rows into one table",
                      "Merge makes a table wider, Append makes it longer."),
    "powerbi-w3-l1": (D + "star-schema.svg", "Sales fact table in the centre linked many-to-one to Products, Customers and DateTable, with Targets linked to DateTable",
                      "The practice workbook as a star schema. Every relationship is many-to-one and filters flow from the dimensions to the fact."),
    "powerbi-w3-l2": (D + "filter-direction.svg", "A Technology slicer on Products filters Sales through a one-to-many relationship but does not reach Customers",
                      "With single-direction relationships, filters never travel from the many side back to the one side."),
    "powerbi-w3-l3": (D + "column-vs-measure.svg", "A calculated column stores Profit for each row at refresh; a measure returns 20.2M, 9.0M or 3.5M depending on the filters",
                      "Same arithmetic, different timing: a column is fixed per row, a measure answers each cell's question."),
    "powerbi-w3-l5": (D + "calculate.svg", "CALCULATE takes the filters South, 2025, Furniture, replaces Furniture with Technology and evaluates Total Sales",
                      "CALCULATE edits the filter context first, then evaluates the expression."),
    "powerbi-w4-l1": (D + "context-transition.svg", "In a Customers calculated column, CALCULATE turns customer C1002 into a filter on Sales and sums that customer's rows",
                      "Context transition: the current row becomes a filter. Without CALCULATE, every row gets the grand total."),
    "powerbi-w4-l2": (D + "time-intelligence.svg", "Grid of 24 months: for May 2025 year-to-date covers January to May 2025, same period last year May 2024, previous month April 2025, three-month window March to May 2025",
                      "Each time-intelligence function returns a set of dates — read the rows to see which months each one adds up."),
    "powerbi-w4-l5": (C + "pareto.png", "Bar chart of total sales for 34 products, sorted from largest, with a cumulative percentage line that passes 80% at the 13th product",
                      "What your Pareto chart should look like with the practice data: 13 of 34 products bring in 80% of sales.", 1),
    "powerbi-w5-l2": (C + "monthly-sales-vs-target.png", "Line chart of monthly total sales and the monthly sales target from 2023 to 2025; sales swing above and below the smoother target line",
                      "Monthly sales against the Targets table — the line your KPI visual's trend is built from. 2025 finishes just under target.", 2),
    "powerbi-w6-l2": (D + "rls.svg", "The viewer's sign-in email is looked up in UserRegionMap, which limits Customers to North and East and therefore Sales",
                      "Dynamic RLS: one role, one rule — the mapping table decides what each person sees."),
    "powerbi-w6-l3": (D + "gateway.svg", "Cloud sources such as OneDrive and Azure SQL connect to the Power BI Service directly; on-premises sources go through a data gateway",
                      "If the Service cannot reach a source, it cannot refresh it."),
}


# Expected-result charts from the practice workbook (tools/diagrams/powerbi_course.py) — placed before the exercise
CHARTS = {
    "powerbi-w1-l5": (C + "first-report.png", "Horizontal bars of total sales by category: Technology 86.84M, Furniture 25.57M, Office Supplies 13.43M",
                      "What your first report should show: Technology is by far the largest category. The card reads 125.85M for all years."),
    "powerbi-w3-l5": (C + "pct-of-total.png", "Bars of each category's share of the grand total for all regions and for South only; South's bars add up to 43.8%",
                      "With ALL(Sales) in the denominator, picking South in a slicer shrinks every share — together they add up to South's 43.8%."),
    "powerbi-w4-l2": (C + "time-intelligence.png", "Monthly 2025 sales against 2024, and 2025 year-to-date against 2024 year-to-date",
                      "Sales LY sits next to Total Sales for each month; Sales YTD climbs to the year total by December."),
    "powerbi-w4-l3": (C + "product-rank.png", "Top 12 products by total sales with their rank; Laptop 14 inch Core i5 is rank 1",
                      "Your table visual sorted by Product Rank should start like this."),
    "powerbi-w5-l1": (C + "scatter-discount-profit.png", "Bubble chart of average discount against total profit for each sub-category, sized by total sales",
                      "Laptops dominate profit; Tables combine one of the highest average discounts with low profit — the one to investigate."),
    "powerbi-w5-l3": (C + "matrix-formatting.png", "Region by category matrix for 2025 with a sales colour gradient and YoY arrows",
                      "The finished matrix: gradient on Total Sales, icons on YoY % — South Technology grew 36.6%, West Furniture 90%."),
}

# ── Common mistakes ─────────────────────────────────────────────────────────────────────────────────────────
M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {  # key: (lang, items)
    "powerbi-w1-l4": ("m", [M("Changing a DD-MM-YYYY text column to Date with the default locale",
                             'Table.TransformColumnTypes(Source,\n  {{"Date", type date}})\n// 13-06-2025 → Error, 01-06-2025 → 6 January',
                             'Table.TransformColumnTypes(Source,\n  {{"Date", type date}}, "en-IN")\n// right-click → Change Type → Using Locale',
                             "A plain type change reads the text in your computer's regional format. On a US-format PC, day and month swap for days 1–12 and every later day becomes an error. Using Locale tells Power Query how the text is written.")]),
    "powerbi-w1-l5": ("m", [M("Letting Power BI sum a column that should not be summed",
                             "Values: Sum of UnitPrice\nValues: Sum of Year",
                             "Values: Average of UnitPrice\nYear → Column tools →\n  Summarization: Don't summarize",
                             "Power BI sums every numeric column by default — prices, years and IDs included. Adding up unit prices or years gives a meaningless number. Change the aggregation in the field well, or set the column's default summarization once.")]),
    "powerbi-w2-l2": ("m", [M("Splitting names at every space",
                             'Split Column → By Delimiter → Space\n  → Each occurrence\n"Priya Devi Sharma" → 3 columns',
                             'Split Column → By Delimiter → Space\n  → Left-most delimiter\n"Priya" | "Devi Sharma"',
                             "Names have different numbers of parts, so splitting at every space makes a different number of columns per row and later steps break. Split once (left-most or right-most) when you only need first name and the rest.")]),
    "powerbi-w2-l3": ("m", [M("Removing duplicates across all columns",
                             "Table.Distinct(Source)\n// rows that differ in any column stay",
                             'Table.Distinct(Source, {"OrderID"})\n// select OrderID first, then Remove Duplicates',
                             "With no column selected, two rows count as duplicates only when every column matches. Select the key column(s) first so Power Query keeps one row per OrderID."),
                            M("Filtering text with the wrong case",
                              'Table.SelectRows(Source,\n  each [Status] = "completed")   // 0 rows',
                              'Table.SelectRows(Source,\n  each [Status] = "Completed")',
                              "Power Query text comparisons are case-sensitive. Pick values from the filter list rather than typing them, or use Text.Lower on both sides.")]),
    "powerbi-w2-l4": ("m", [M("Using an inner join to add a lookup column",
                             'Table.NestedJoin(Sales, {"ProductID"},\n  Products, {"ProductID"}, "P",\n  JoinKind.Inner)',
                             'Table.NestedJoin(Sales, {"ProductID"},\n  Products, {"ProductID"}, "P",\n  JoinKind.LeftOuter)',
                             "An inner join silently drops every sale whose ProductID is missing from the product list, so totals shrink. Left Outer keeps all sales; check the unmatched ones with a Left Anti join.")]),
    "powerbi-w2-l5": ("m", [M("Leaving a custom column untyped",
                             'Table.AddColumn(Sales, "Profit",\n  each [Amount] - [Cost])\n// type: any (ABC123)',
                             'Table.AddColumn(Sales, "Profit",\n  each [Amount] - [Cost], type number)',
                             "A new custom column has type any. It loads as text or a decimal guess, cannot be summed reliably and wastes memory. Set the type in the same step or right after."),
                            M("Wrong capitalisation in M",
                              "each text.upper([Name])\neach [name]",
                              "each Text.Upper([Name])\neach [Name]",
                              "M is case-sensitive: function names, column names and step names must match exactly. DAX, by contrast, is not case-sensitive.")]),
    "powerbi-w3-l1": ("dax", [M("A date table built from the first and last sale",
                               "DateTable = CALENDAR(\n  MIN(Sales[OrderDate]),\n  MAX(Sales[OrderDate]))",
                               "DateTable = CALENDAR(\n  DATE(2023, 1, 1),\n  DATE(2025, 12, 31))",
                               "If the first sale is on 2 January, the table starts there, and year-to-date and last-year comparisons go wrong at the edges. A date table should cover whole years, every day included (CALENDARAUTO() also gives whole years).")]),
    "powerbi-w3-l2": ("dax", [M("Switching a relationship to Both to answer one question",
                               "Products ↔ Sales ↔ Customers\nCross filter direction: Both",
                               "Customers Buying =\n  DISTINCTCOUNT(Sales[CustomerID])",
                               "Bidirectional relationships slow the model and can make filter paths ambiguous. A measure that counts through the fact table answers \"how many customers bought Technology?\" with single-direction relationships.")]),
    "powerbi-w3-l3": ("dax", [M("Averaging a per-row margin column",
                               "Margin = DIVIDE(Sales[Profit],\n  Sales[Amount])     // column\nVisual: Average of Margin",
                               "Margin % = DIVIDE(\n  SUM(Sales[Profit]),\n  SUM(Sales[Amount]))   // measure",
                               "The average of row margins gives a ₹300 order the same weight as a ₹7 lakh order. The overall margin is total profit ÷ total sales — a measure, recalculated for every filter.")]),
    "powerbi-w3-l4": ("dax", [M("Counting order lines as orders",
                               "Order Count = COUNTROWS(Sales)\n// 3,036 for 2025",
                               "Order Count =\n  DISTINCTCOUNT(Sales[OrderID])\n// 2,029 for 2025",
                               "The Sales table has one row per product in an order. COUNTROWS counts lines; an order is one OrderID however many lines it has."),
                              M("Dividing with /",
                                "Margin % = [Total Profit] / [Total Sales]",
                                "Margin % = DIVIDE([Total Profit], [Total Sales])",
                                "When Total Sales is 0, / returns Infinity (or NaN for 0/0), which shows as ∞ and breaks charts. DIVIDE returns BLANK, so the row simply disappears.")]),
    "powerbi-w3-l5": ("dax", [M("Using FILTER over the whole fact table",
                               'CALCULATE([Total Sales],\n  FILTER(Sales,\n    RELATED(Products[Category])\n      = "Technology"))',
                               'CALCULATE([Total Sales],\n  Products[Category] = "Technology")',
                               "FILTER(Sales, …) makes the engine walk every sales row. A plain column filter is shorter, faster and does the same job. Keep FILTER for conditions on measures, such as customers with more than 5 orders."),
                              M("ALL on the whole table for a % of category",
                                "DIVIDE([Total Sales],\n  CALCULATE([Total Sales], ALL(Sales)))",
                                "DIVIDE([Total Sales],\n  CALCULATE([Total Sales],\n    ALL(Products[Category])))",
                                "ALL(Sales) removes every filter that reaches Sales — slicers on Region and Year too — so the percentages no longer add up to 100% within the selection. Remove only the filter you mean to ignore.")]),
    "powerbi-w4-l1": ("dax", [M("Multiplying inside SUM",
                               "Gross Sales =\n  SUM(Sales[Quantity] * Sales[UnitPrice])",
                               "Gross Sales =\n  SUMX(Sales, Sales[Quantity] * Sales[UnitPrice])",
                               "SUM accepts one column, nothing else. SUMX goes row by row, multiplies, then adds up. SUM(Quantity) * SUM(UnitPrice) runs but multiplies two totals — a meaningless number."),
                              M("A calculated column on Customers without CALCULATE",
                                "Customer Total = SUM(Sales[Amount])\n// every row: 125,848,255",
                                "Customer Total = CALCULATE(SUM(Sales[Amount]))\n// or: = [Total Sales]",
                                "Row context does not filter other tables. CALCULATE (or a measure reference, which has a hidden CALCULATE) turns the current customer into a filter.")]),
    "powerbi-w4-l2": ("dax", [M("Time intelligence on the fact table's date column",
                               "Sales YTD = TOTALYTD([Total Sales],\n  Sales[OrderDate])",
                               "Sales YTD = TOTALYTD([Total Sales],\n  DateTable[Date])",
                               "Sales[OrderDate] has gaps (days without sales) and repeats, so the date arithmetic misses days. Use the Date table's column in the measure and on the visual's axis."),
                              M("Showing 0% when there is nothing to compare",
                                "YoY % = DIVIDE([Total Sales] - [Sales LY],\n  [Sales LY], 0)",
                                "YoY % = DIVIDE([Total Sales] - [Sales LY],\n  [Sales LY])",
                                "For the first year there is no last year. An alternate result of 0 says \"no growth\", which is wrong; BLANK says \"nothing to compare\" and hides the cell.")]),
    "powerbi-w4-l3": ("dax", [M("Ranking over the filtered table",
                               "Product Rank =\n  RANKX(Products, [Total Sales])\n// every row shows 1",
                               "Product Rank =\n  RANKX(ALL(Products[ProductName]),\n    [Total Sales])",
                               "On a table visual row, Products is filtered to that one product, so it ranks first among one. ALL(...) gives RANKX the full list to rank against."),
                              M("Writing TOPN as a measure",
                                "Top 5 = TOPN(5, Customers, [Total Sales])\n// measure → error: returns a table",
                                "Top 5 Sales = CALCULATE([Total Sales],\n  TOPN(5, ALL(Customers[CustomerID]),\n    [Total Sales]))",
                                "TOPN returns a table. Use it in a calculated table, or as a filter inside CALCULATE when you want a number.")]),
    "powerbi-w4-l4": ("dax", [M("Expecting CALCULATE to change a variable",
                               'VAR s = [Total Sales]\nRETURN\n  CALCULATE(s, Products[Category]\n    = "Technology")',
                               'VAR s = CALCULATE([Total Sales],\n  Products[Category] = "Technology")\nRETURN s',
                               "A variable is calculated once, where it is defined, and then it is a constant. CALCULATE cannot re-evaluate it in a new filter context, so the first version simply returns Total Sales.")]),
    "powerbi-w4-l5": ("dax", [M("MAX of a measure in a Pareto filter",
                               "FILTER(ALL(Products[ProductName]),\n  [Product Rank] <= MAX([Product Rank]))",
                               "VAR CurrentRank = [Product Rank]\nRETURN CALCULATE([Total Sales],\n  FILTER(ALL(Products[ProductName]),\n    [Product Rank] <= CurrentRank))",
                               "MAX takes a column, not a measure, so the first version is an error. Store the current product's rank in a variable before FILTER changes the context."),
                              M("Averaging days instead of months",
                                "AVERAGEX(\n  DATESINPERIOD(DateTable[Date],\n    MAX(DateTable[Date]), -3, MONTH),\n  [Total Sales])",
                                "CALCULATE(\n  AVERAGEX(VALUES(DateTable[YearMonth]),\n    [Total Sales]),\n  DATESINPERIOD(DateTable[Date],\n    MAX(DateTable[Date]), -3, MONTH))",
                                "Iterating over dates averages daily sales — about 30 times smaller than a monthly figure. Iterate over the months (YearMonth) to average three monthly totals.")]),
    "powerbi-w5-l1": ("m", [M("A pie chart with 34 slices",
                             "Pie chart\n  Legend: Products[ProductName]",
                             "Bar chart, sorted descending\n  Y-axis: Products[ProductName]\n  Filter: Top N = 10 by Total Sales",
                             "People cannot compare dozens of thin slices. A sorted bar chart shows the ranking at a glance; keep pies for 2–4 parts of a whole.")]),
    "powerbi-w5-l3": ("dax", [M("Returning colour names a formatting rule cannot read",
                               'Profit Color = IF([Profit Margin %] < 0,\n  "dark red", "green")',
                               'Profit Color = IF([Profit Margin %] < 0,\n  "#B3261E", "#2E7A72")',
                               "Field-value formatting needs a valid colour: a hex code such as \"#B3261E\" (named CSS colours like \"Red\" also work, but \"dark red\" does not). Hex codes keep you on your theme's exact colours.")]),
    "powerbi-w6-l2": ("dax", [M("Filtering the mapping table on the many side of a relationship",
                               "// on UserRegionMap, related *:1 to Regions\n[Email] = USERPRINCIPALNAME()",
                               "// on Customers\n[Region] IN CALCULATETABLE(\n  VALUES(UserRegionMap[Region]),\n  UserRegionMap[Email] = USERPRINCIPALNAME())",
                               "Filters flow from the one side to the many side. A filter on the mapping table (the many side) never reaches Regions, Customers or Sales, so everyone sees everything. Put the rule on the table you want filtered."),
                              M("USERNAME instead of USERPRINCIPALNAME",
                                "[Email] = USERNAME()\n// Desktop: DOMAIN\\priya",
                                "[Email] = USERPRINCIPALNAME()\n// priya@company.com",
                                "USERNAME() returns DOMAIN\\user in Desktop, so tests do not match the emails in your table. USERPRINCIPALNAME() returns the sign-in name in both Desktop and the Service.")]),
    "powerbi-w6-l3": ("m", [M("Overlapping incremental refresh boundaries",
                             "each [OrderDate] >= RangeStart\n  and [OrderDate] <= RangeEnd",
                             "each [OrderDate] >= RangeStart\n  and [OrderDate] < RangeEnd",
                             "Partitions sit side by side: one partition's RangeEnd is the next one's RangeStart. With <= on both ends, rows exactly on a boundary load twice and totals are inflated.")]),
    "powerbi-w6-l4": ("dax", [M("Evaluating the same measure twice",
                               "IF([Total Sales] > 1000000,\n  [Total Sales] * 1.05,\n  [Total Sales])",
                               "VAR s = [Total Sales]\nRETURN IF(s > 1000000, s * 1.05, s)",
                               "Each reference to a measure can be evaluated again, for every cell of a large matrix. A variable computes it once and reuses the result — faster and easier to read.")]),
}

# ── "Go deeper" reading ────────────────────────────────────────────────────────────────────────────────────
R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
LRN = "https://learn.microsoft.com/en-us/"
RESOURCES = {
    "powerbi-w1-l1": [R("What is Power BI?", LRN + "power-bi/fundamentals/power-bi-overview", "Docs"),
                      R("Power BI pricing", "https://www.microsoft.com/en-us/microsoft-fabric/features/power-bi/pricing", "Official", "check current prices before quoting them")],
    "powerbi-w1-l2": [R("Get started with Power BI Desktop", LRN + "power-bi/fundamentals/desktop-getting-started", "Tutorial"),
                      R("Use Performance Analyzer", LRN + "power-bi/create-reports/performance-analyzer", "Docs")],
    "powerbi-w1-l3": [R("Data sources for Power BI", LRN + "power-bi/connect-data/power-bi-data-sources", "Docs"),
                      R("DirectQuery in Power BI", LRN + "power-bi/connect-data/desktop-directquery-about", "Docs")],
    "powerbi-w1-l4": [R("What is Power Query?", LRN + "power-query/power-query-what-is-power-query", "Docs"),
                      R("Data types and locale in Power Query", LRN + "power-query/data-types", "Docs", "see 'Document or project locale'")],
    "powerbi-w1-l5": [R("Tutorial: from Excel workbook to report", LRN + "power-bi/create-reports/desktop-excel-stunning-report", "Tutorial"),
                      R("Slicers in Power BI", LRN + "power-bi/visuals/power-bi-visualization-slicers", "Docs")],
    "powerbi-w2-l1": [R("Query overview in Power BI Desktop", LRN + "power-bi/transform-model/desktop-query-overview", "Docs"),
                      R("Query folding", LRN + "power-query/query-folding-basics", "Docs")],
    "powerbi-w2-l2": [R("Split columns by delimiter", LRN + "power-query/split-columns-delimiter", "Docs"),
                      R("Data profiling tools (column quality)", LRN + "power-query/data-profiling-tools", "Docs")],
    "powerbi-w2-l3": [R("Group by in Power Query", LRN + "power-query/group-by", "Docs"),
                      R("Filter by values in a column", LRN + "power-query/filter-values", "Docs")],
    "powerbi-w2-l4": [R("Merge queries overview", LRN + "power-query/merge-queries-overview", "Docs"),
                      R("Append queries", LRN + "power-query/append-queries", "Docs"),
                      R("Combine files overview (Folder connector)", LRN + "power-query/combine-files-overview", "Docs")],
    "powerbi-w2-l5": [R("Add a custom column", LRN + "power-query/add-custom-column", "Docs"),
                      R("Add a column from examples", LRN + "power-query/column-from-example", "Docs"),
                      R("Power Query M function reference", LRN + "powerquery-m/power-query-m-function-reference", "Reference")],
    "powerbi-w3-l1": [R("Understand star schema and why it matters", LRN + "power-bi/guidance/star-schema", "Guide"),
                      R("Date table guidance", LRN + "power-bi/guidance/model-date-tables", "Guide")],
    "powerbi-w3-l2": [R("Model relationships in Power BI Desktop", LRN + "power-bi/transform-model/desktop-relationships-understand", "Docs"),
                      R("Active vs inactive relationship guidance", LRN + "power-bi/guidance/relationships-active-inactive", "Guide"),
                      R("Bi-directional relationship guidance", LRN + "power-bi/guidance/relationships-bidirectional-filtering", "Guide")],
    "powerbi-w3-l3": [R("Calculated columns in Power BI Desktop", LRN + "power-bi/transform-model/desktop-calculated-columns", "Docs"),
                      R("Measures in Power BI Desktop", LRN + "power-bi/transform-model/desktop-measures", "Docs")],
    "powerbi-w3-l4": [R("DAX overview", LRN + "dax/dax-overview", "Docs"),
                      R("DAX: DIVIDE function vs divide operator", LRN + "dax/best-practices/dax-divide-function-operator", "Guide")],
    "powerbi-w3-l5": [R("CALCULATE function", LRN + "dax/calculate-function-dax", "Reference"),
                      R("Avoid using FILTER as a filter argument", LRN + "dax/best-practices/dax-avoid-avoid-filter-as-filter-argument", "Guide")],
    "powerbi-w4-l1": [R("Understanding context transition", "https://www.sqlbi.com/articles/understanding-context-transition/", "Article", "SQLBI"),
                      R("Row context and filter context in DAX", "https://www.sqlbi.com/articles/row-context-and-filter-context-in-dax/", "Article", "SQLBI")],
    "powerbi-w4-l2": [R("Time intelligence functions", LRN + "dax/time-intelligence-functions-dax", "Reference"),
                      R("Rolling 12 months average in DAX", "https://www.sqlbi.com/articles/rolling-12-months-average-in-dax/", "Article", "SQLBI")],
    "powerbi-w4-l3": [R("RANKX function", LRN + "dax/rankx-function-dax", "Reference"),
                      R("SWITCH function", LRN + "dax/switch-function-dax", "Reference"),
                      R("SELECTEDVALUE function", LRN + "dax/selectedvalue-function-dax", "Reference")],
    "powerbi-w4-l4": [R("Use variables to improve your DAX formulas", LRN + "dax/best-practices/dax-variables", "Guide"),
                      R("VAR keyword", LRN + "dax/var-dax", "Reference")],
    "powerbi-w4-l5": [R("ABC classification pattern", "https://www.daxpatterns.com/abc-classification/", "Pattern", "DAX Patterns"),
                      R("Cumulative total pattern", "https://www.daxpatterns.com/cumulative-total/", "Pattern", "DAX Patterns")],
    "powerbi-w5-l1": [R("Overview of visualizations in Power BI", LRN + "power-bi/visuals/power-bi-visualizations-overview", "Docs"),
                      R("Get started with the Azure Maps Power BI visual", LRN + "azure/azure-maps/power-bi-visual-get-started", "Docs")],
    "powerbi-w5-l2": [R("KPI visuals", LRN + "power-bi/visuals/power-bi-visualization-kpi", "Docs"),
                      R("Card visualizations", LRN + "power-bi/visuals/power-bi-visualization-card", "Docs")],
    "powerbi-w5-l3": [R("Apply conditional table formatting", LRN + "power-bi/create-reports/desktop-conditional-table-formatting", "Docs")],
    "powerbi-w5-l4": [R("Set up drillthrough in Power BI reports", LRN + "power-bi/create-reports/desktop-drillthrough", "Docs"),
                      R("Drill mode in visuals (drill down and up)", LRN + "power-bi/explore-reports/end-user-drill", "Docs")],
    "powerbi-w5-l5": [R("Create bookmarks", LRN + "power-bi/create-reports/desktop-bookmarks", "Docs"),
                      R("Create buttons in Power BI reports", LRN + "power-bi/create-reports/desktop-buttons", "Docs")],
    "powerbi-w6-l1": [R("Roles in workspaces", LRN + "fabric/fundamentals/roles-workspaces", "Docs"),
                      R("Publish an app", LRN + "power-bi/collaborate-share/service-create-distribute-apps", "Docs")],
    "powerbi-w6-l2": [R("Row-level security (RLS) with Power BI", LRN + "fabric/security/service-admin-row-level-security", "Docs"),
                      R("Row-level security guidance", LRN + "power-bi/guidance/rls-guidance", "Guide")],
    "powerbi-w6-l3": [R("Data refresh in Power BI", LRN + "power-bi/connect-data/refresh-data", "Docs"),
                      R("What is an on-premises data gateway?", LRN + "data-integration/gateway/service-gateway-onprem", "Docs"),
                      R("Incremental refresh overview", LRN + "power-bi/connect-data/incremental-refresh-overview", "Docs")],
    "powerbi-w6-l4": [R("Optimization guide for Power BI", LRN + "power-bi/guidance/power-bi-optimization", "Guide"),
                      R("DAX Studio", "https://daxstudio.org/", "Tool", "free")],
    "powerbi-w6-l5": [R("Create mobile-optimized reports", LRN + "power-bi/create-reports/power-bi-create-mobile-optimized-report-about", "Docs"),
                      R("Publish an app", LRN + "power-bi/collaborate-share/service-create-distribute-apps", "Docs")],
}

# ── Quizzes: 10 per week ───────────────────────────────────────────────────────────────────────────────────
Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [Q("Where do you connect to data, shape it, build the model and design the report pages?", "Power BI Desktop",
          ["Power BI Service", "Power BI Mobile", "Power BI Report Builder"],
          "Desktop is the free Windows authoring tool. The Service (app.powerbi.com) is for publishing, sharing and refresh; Mobile is for viewing; Report Builder makes paginated reports."),
        Q("What do you need to publish to a shared workspace and share reports with colleagues?", "A Pro (or Premium Per User) licence",
          ["Nothing — Power BI Desktop is free", "A free Power BI account", "Power BI Mobile"],
          "Desktop is free, but sharing in the Service needs Pro or PPU for the people sharing (and, outside large capacities, for the people viewing)."),
        Q("Power BI Report Builder is used for…", "Paginated, print-ready reports such as invoices and statements",
          ["Phone layouts of normal reports", "Real-time streaming dashboards", "Writing Power Query transformations"],
          "Report Builder makes pixel-perfect paginated reports (.rdl) — a different tool from the interactive reports you build in Desktop."),
        Q("Which view of Power BI Desktop shows your tables and the relationships between them as a diagram?", "Model view",
          ["Report view", "Data view", "The Power Query data preview"],
          "Report view is the canvas, Data view shows rows of one table, Model view shows tables as boxes with relationship lines."),
        Q("What is true of DirectQuery compared with Import?", "Each interaction sends a query to the source; the data is not copied into the file",
          ["It copies all the data into the .pbix file", "It is always faster than Import", "It only works with Excel files"],
          "DirectQuery keeps data at the source and queries it live, so speed depends on the database. Import loads a compressed copy into the model, which is usually faster."),
        Q("Why import named Excel tables rather than whole sheets?", "Tables have clear headers and grow automatically, with no stray blank cells",
          ["Sheets cannot be imported", "Tables are always faster to refresh", "Named tables are encrypted"],
          "A sheet brings in every used cell, including blank rows and notes. An Excel table has exact boundaries that expand when rows are added."),
        Q("A CSV has dates like 13-06-2025 and your PC uses the US date format. What is the safest way to make the column a date?", "Change Type → Using Locale → Date, English (India)",
          ["Replace \"-\" with \"/\", then change the type to Date", "Change the type to Whole Number", "Leave it as text — visuals will still sort it"],
          "A plain type change uses your PC's locale, so 13-06-2025 becomes an error and 01-06-2025 becomes 6 January. Using Locale tells Power Query the text is day-month-year."),
        Q("In Power Query you click an earlier step in Applied Steps. What happens?", "The preview shows the data as it was at that step",
          ["All later steps are deleted", "The data source is changed", "The query is loaded into the model"],
          "Clicking a step only previews it. Deleting is the ✕ next to a step; loading happens on Close & Apply."),
        Q("You add Sales[Amount] to a card visual. What does the card show by default?", "The sum of Amount for the current filters",
          ["The first Amount in the table", "The number of rows", "The average Amount"],
          "Numeric columns are summed by default. You can change the aggregation in the field well — or better, write an explicit measure."),
        Q("You click \"South\" in a Region slicer. What happens to the other visuals on the page?", "They are filtered to South",
          ["Nothing — slicers only filter themselves", "Rows outside South are deleted from the model", "Only visuals on other pages change"],
          "Slicers filter the other visuals on the same page (and other pages too if you sync the slicer). The model's data is never deleted."),
        ],
    2: [Q("What is the difference between Merge Queries and Append Queries?", "Merge adds columns from a matching table; Append stacks rows of similar tables",
          ["Merge stacks rows; Append adds columns", "They are two names for the same operation", "Merge works only on CSV files"],
          "Merge is a join on key columns (like SQL JOIN). Append is UNION ALL — tables with the same columns placed one under the other."),
        Q("Which join kind returns the rows of the left table that have NO match in the right table?", "Left Anti",
          ["Left Outer", "Inner", "Full Outer"],
          "Left Anti is the quick way to find orphans — for example sales whose ProductID is missing from the product list."),
        Q("What does Add Column → Column From Examples do?", "You type the result you want for a few rows and Power Query writes the M formula",
          ["It copies a column from another query", "It creates sample data for testing", "It adds a column of random numbers"],
          "Type \"example.com\" next to \"priya@example.com\" and Power Query infers Text.AfterDelimiter([Email], \"@\")."),
        Q("Home → Group By in Power Query is equivalent to…", "SQL GROUP BY with aggregations such as Sum or Count Rows",
          ["A DAX measure", "Sorting the table", "Creating a relationship"],
          "Group By collapses rows into one row per group with the aggregations you choose — useful to pre-aggregate large data."),
        Q("You select the OrderID column and choose Remove Duplicates. What does Power Query compare?", "Only OrderID — one row per OrderID is kept",
          ["Every column of the row", "OrderID and the first column", "Nothing — it removes blank rows"],
          "With columns selected, duplicates are judged on those columns only. With none selected, all columns must match."),
        Q("What is query folding?", "Power Query turns steps into a query the source runs itself, such as SQL",
          ["Collapsing the Queries pane", "Merging two queries into one", "Compressing data in the model"],
          "When steps fold, the database does the filtering and grouping, so less data travels to Power BI. Right-click a step → View Native Query to check."),
        Q("What does this step do?", "Keeps only rows where Sales is greater than 1000",
          ["Adds a column with Sales over 1000", "Removes rows where Sales is greater than 1000", "Sorts the table by Sales"],
          "each … defines a function applied to every row; Table.SelectRows keeps the rows where it returns true.",
          'Table.SelectRows(#"Changed Type", each [Sales] > 1000)'),
        Q("In this query, what does Power Query load into the model?", "The result of the step named after in — #\"Changed Type\"",
          ["The Source step", "Every step as a separate table", "Only the column names"],
          "A query is a let … in expression. Steps can refer to earlier steps; the expression after in is the query's result.",
          'let\n  Source = Csv.Document(File.Contents("sales.csv")),\n  #"Promoted Headers" = Table.PromoteHeaders(Source),\n  #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {{"Sales", type number}})\nin\n  #"Changed Type"'),
        Q("A new CSV of last month's sales arrives every month. What is the best way to combine them all?", "Get data → Folder and combine the files",
          ["Append each new file by hand every month", "Copy them into one Excel sheet first", "Use a DAX UNION measure"],
          "The Folder connector reads every file in the folder; new files are picked up on the next refresh with no extra steps."),
        Q("Why does this custom column formula fail?", "M is case-sensitive: the function is Text.Upper",
          ["Custom columns cannot use text functions", "Column names need single quotes", "each cannot be used in a custom column"],
          "Function names, column names and step names in M must match their capitalisation exactly.",
          "= Table.AddColumn(Source, \"Upper\", each text.upper([Name]))"),
        ],
    3: [Q("Which description fits a fact table?", "Long and narrow: keys and numbers, one row per event",
          ["Short and wide: one row per product with many descriptions", "A table with no relationships", "A table used only for slicers"],
          "Facts (sales, orders) have many rows and few columns. Dimensions (products, customers, dates) have fewer rows and many descriptive columns."),
        Q("Why is a star schema usually better than one big flat table?", "Less repeated data, better compression and simpler DAX",
          ["Flat tables cannot be loaded into Power BI", "Star schemas need no relationships", "It makes Power Query steps unnecessary"],
          "Repeating customer and product text on every sales row wastes memory; dimensions store each description once and filter the fact through relationships."),
        Q("What is the cardinality of the relationship between Sales and Products (on ProductID)?", "Many-to-one: many sales rows, one product row",
          ["One-to-one", "Many-to-many", "One-to-many from Sales to Products"],
          "Each product appears once in Products and many times in Sales — the standard dimension-to-fact relationship."),
        Q("Sales has OrderDate and ShipDate, both related to DateTable. How does Power BI handle the second relationship?", "It is inactive; a measure can switch it on with USERELATIONSHIP",
          ["Both are active at once", "Power BI deletes the second one", "You must merge the two date columns first"],
          "Only one active path is allowed between two tables. CALCULATE(…, USERELATIONSHIP(Sales[ShipDate], DateTable[Date])) uses the inactive one inside a measure."),
        Q("With a single-direction relationship, which way do filters flow?", "From the one side (dimension) to the many side (fact)",
          ["From the many side to the one side", "Both ways", "They don't — only slicers filter"],
          "A slicer on Products filters Sales, but a filter on Sales does not reach Products or Customers unless the relationship is set to Both."),
        Q("Which is computed once per row at refresh and stored in the model?", "A calculated column",
          ["A measure", "A slicer", "A visual-level filter"],
          "Calculated columns are stored (they use memory) and do not react to slicers. Measures are computed for each visual cell when it is shown."),
        Q("You want a \"High / Medium / Low\" customer tier to use in a slicer. What should it be?", "A calculated column",
          ["A measure", "A visual-level filter", "A bookmark"],
          "Slicers, axes and legends need column values. A measure's result cannot be used as a slicer field."),
        Q("Which gives the correct overall profit margin in a card?", "DIVIDE(SUM(Sales[Profit]), SUM(Sales[Amount]))",
          ["Average of a per-row margin column", "SUM of a per-row margin column", "MAX(Sales[Profit]) / MAX(Sales[Amount])"],
          "Averaging row margins weights a small order the same as a huge one. Total profit ÷ total sales is the true margin."),
        Q("In the practice data, COUNTROWS(Sales) for 2025 is 3,036 but DISTINCTCOUNT(Sales[OrderID]) is 2,029. Why?", "Sales has one row per order line; an order with three products has three rows",
          ["DISTINCTCOUNT ignores 2025", "COUNTROWS counts blank rows twice", "One of the measures is wrong"],
          "Know your table's grain. Rows are order lines; OrderID identifies an order."),
        Q("In a matrix row for Furniture, what does this measure show?", "Technology's sales — the Category filter is replaced",
          ["Furniture's sales", "Blank, because the filters conflict", "Total sales of all categories"],
          "A filter argument on a column replaces any existing filter on that column. Use KEEPFILTERS to intersect instead.",
          'Technology Sales = CALCULATE([Total Sales], Products[Category] = "Technology")'),
        ],
    4: [Q("What creates a row context in DAX?", "Calculated columns and iterator functions such as SUMX and FILTER",
          ["Slicers", "The Filters pane", "Visual axes"],
          "Slicers, axes and the Filters pane create filter context. Row context means \"the current row\" while DAX walks a table."),
        Q("What is context transition?", "CALCULATE turning the current row context into an equivalent filter context",
          ["Switching from Import to DirectQuery", "A relationship changing direction", "Moving a measure to another table"],
          "Inside a calculated column or an iterator, CALCULATE (or a measure reference) makes the current row's values into filters."),
        Q("A calculated column on Customers is defined as SUM(Sales[Amount]) without CALCULATE. What does each row show?", "The grand total of all sales",
          ["That customer's total sales", "Blank", "An error"],
          "Row context does not filter other tables. Wrap it in CALCULATE — or reference [Total Sales] — to get each customer's own total."),
        Q("Why is SUMX(Sales, Sales[Quantity] * Sales[UnitPrice]) different from SUM(Sales[Quantity]) * SUM(Sales[UnitPrice])?", "SUMX multiplies on each row and then adds; the other multiplies two totals",
          ["They always give the same result", "SUMX ignores filters", "SUM is an iterator too"],
          "For subtraction the two orders give the same answer; for multiplication and division they do not."),
        Q("What does TOTALYTD need to work correctly?", "A Date table with every day of every year, related to the fact table",
          ["A DirectQuery connection", "A bidirectional relationship", "The fact table's own date column on the axis"],
          "Time-intelligence functions shift and extend sets of dates, so they need a complete, contiguous calendar (marked as a date table)."),
        Q("For a cell showing May 2025, which dates does SAMEPERIODLASTYEAR(DateTable[Date]) return?", "1–31 May 2024",
          ["1 January – 31 May 2025", "April 2025", "All of 2024"],
          "It shifts the current dates back one year. Year-to-date would be January–May 2025; DATEADD(…, -1, MONTH) would be April 2025."),
        Q("Two products tie for second place. What ranks does RANKX give by default?", "1, 2, 2, 4 — ties SKIP the next rank",
          ["1, 2, 2, 3", "1, 2, 3, 4", "1, 1, 2, 3"],
          "The default ties argument is SKIP. Pass DENSE as the fifth argument for 1, 2, 2, 3."),
        Q("What does TOPN return?", "A table — use it as a calculated table or as a filter inside CALCULATE",
          ["A single number", "A text label", "A relationship"],
          "Because it returns a table, TOPN cannot be a measure on its own: CALCULATE([Total Sales], TOPN(5, ALL(Customers[CustomerID]), [Total Sales])) gives a number."),
        Q("What does this measure return?", "Total Sales for the current filters — the Technology filter has no effect",
          ["Technology's sales", "An error", "Blank"],
          "A variable is evaluated once, where it is defined; after that it is a constant that CALCULATE cannot change. Put the measure inside CALCULATE instead.",
          'Tech = \nVAR s = [Total Sales]\nRETURN CALCULATE(s, Products[Category] = "Technology")'),
        Q("Why does [Product Rank] <= MAX([Product Rank]) fail in a Pareto measure?", "MAX accepts a column, not a measure",
          ["Measures cannot be compared with <=", "RANKX cannot be used in FILTER", "ALL removes the rank"],
          "Store the rank first — VAR CurrentRank = [Product Rank] — and compare against the variable inside FILTER."),
        ],
    5: [Q("Which chart is best for showing monthly sales over three years?", "A line chart",
          ["A pie chart", "A scatter chart", "A filled map"],
          "Lines show change over time. Bars compare categories; pies show parts of a whole; scatters compare two measures."),
        Q("You need to compare sales of 34 products. Which visual reads best?", "A bar chart sorted from largest to smallest",
          ["A pie chart with 34 slices", "A line chart with products on the axis", "A donut chart"],
          "Sorted bars make ranking obvious. A line implies an order between products that does not exist, and thin slices cannot be compared."),
        Q("In a scatter chart, what does the Values (Details) field set?", "What each dot represents, for example one dot per sub-category",
          ["The colour scale", "The size of the bubbles", "The chart title"],
          "X and Y take measures; Values/Details sets the granularity; Legend colours by category; Size encodes a third measure."),
        Q("What does a KPI visual need?", "An indicator measure, a target and a trend axis",
          ["Only a slicer", "A map and a legend", "Two date tables"],
          "The KPI visual compares the indicator with the target (green or red) and draws the trend along a date axis."),
        Q("How does field-value conditional formatting work?", "A measure returns a colour such as \"#B3261E\" and the cell uses it",
          ["Power BI picks random colours", "You type a colour for each row", "It only works on maps"],
          "Field value formatting gives full control: any DAX logic can decide the colour, as long as it returns a valid colour."),
        Q("What is the difference between drill-down and drill-through?", "Drill-down moves through a hierarchy inside one visual; drill-through opens another page filtered to what you right-clicked",
          ["They are the same feature", "Drill-down works only on maps", "Drill-through needs a date hierarchy"],
          "Drill-down: Year → Quarter → Month in the same chart. Drill-through: right-click South → open the Region Detail page for South."),
        Q("How do you make a page a drill-through target?", "Add the field (e.g. Customers[Region]) to that page's drill-through well",
          ["Hide the page", "Add a bookmark to the page", "Mark the page as a date table"],
          "The page then appears under Drill through when you right-click a data point that has that field. Power BI adds a Back button."),
        Q("A bookmark has its \"Data\" option switched off. What happens when it is applied?", "Filters and slicers stay as they are; only visibility and other display settings change",
          ["Every filter is cleared", "The bookmark is deleted", "The data is refreshed"],
          "Switching off Data is how show/hide and navigation bookmarks avoid resetting the viewer's slicer choices."),
        Q("How do you build a \"Show help\" / \"Hide help\" toggle?", "Two bookmarks (help visible / hidden) with Display and Selected visuals, each assigned to a button",
          ["A slicer on the help text box", "Drill-through to a help page", "A measure that returns the help text"],
          "The Selection pane shows and hides visuals; bookmarks remember that state; buttons apply the bookmarks."),
        Q("In Power BI Desktop, how do you test a button while you are editing the report?", "Ctrl + click it",
          ["Double-click it", "Right-click → Run", "Buttons only work after publishing"],
          "In Desktop a normal click selects the button for editing; Ctrl + click performs its action. In the Service a normal click works."),
        ],
    6: [Q("What is a \"semantic model\" in the Power BI Service?", "The data model you published from Desktop — the new name for a dataset",
          ["A report page", "A dashboard tile", "A workspace role"],
          "Tables, relationships and measures published from Desktop become a semantic model. Reports and dashboards are built on top of it."),
        Q("Which workspace role can view content but not edit or publish it?", "Viewer",
          ["Contributor", "Member", "Admin"],
          "Admin manages the workspace, Member also manages members and apps, Contributor publishes and edits, Viewer only views."),
        Q("Who is filtered by row-level security in a workspace?", "Viewers and people who get the report through an App or sharing",
          ["Admins", "Members", "Contributors"],
          "Admins, Members and Contributors can edit the model, so RLS does not apply to them. Give report readers the Viewer role or App access."),
        Q("What does USERPRINCIPALNAME() return?", "The viewer's sign-in name (UPN), usually their work email",
          ["The workspace name", "The report author's email", "The name of the RLS role"],
          "That is why dynamic RLS rules compare it with an Email column. USERNAME() returns DOMAIN\\user in Desktop, so prefer USERPRINCIPALNAME()."),
        Q("Why put the dynamic RLS rule on Customers instead of filtering the email mapping table?", "Filters flow from the one side to the many side, so a filter on the mapping table would not reach Customers",
          ["Mapping tables cannot be filtered", "RLS rules only work on fact tables", "USERPRINCIPALNAME() works only on dimension tables"],
          "The rule [Region] IN CALCULATETABLE(VALUES(UserRegionMap[Region]), UserRegionMap[Email] = USERPRINCIPALNAME()) filters Customers directly; the relationship then filters Sales."),
        Q("Your report reads an Excel file on your C: drive. Why does scheduled refresh in the Service fail?", "The Service cannot reach your PC — move the file to OneDrive/SharePoint or use a gateway",
          ["Excel files can never be refreshed", "Scheduled refresh needs DirectQuery", "The file must be renamed"],
          "Cloud sources refresh directly. Anything on a local disk or inside a company network needs an on-premises data gateway."),
        Q("Which gateway mode should a team use in production?", "Standard mode — a shared Windows service on an always-on machine",
          ["Personal mode on a laptop", "No gateway — it is optional for on-premises SQL Server", "A separate gateway per report"],
          "Standard mode serves many users and data sources. Personal mode is for one person and stops when their machine is off."),
        Q("How many scheduled refreshes a day does a Pro licence allow?", "8",
          ["48", "1", "Unlimited"],
          "Pro allows up to 8 a day; Premium/Fabric capacity and PPU allow up to 48."),
        Q("Which two Power Query parameters does incremental refresh need?", "RangeStart and RangeEnd (Date/Time)",
          ["StartDate and EndDate (Text)", "FromDate and ToDate (Whole Number)", "None — it is set only in the Service"],
          "You filter the date column with them (>= RangeStart, < RangeEnd), define the policy in Desktop, and the Service manages the partitions."),
        Q("What does Performance Analyzer show for each visual?", "How long its DAX query, visual display and other work took",
          ["The licence of each viewer", "How many people opened the report", "The size of the .pbix file"],
          "Use it to find the slow visual, copy its query, and study it in DAX Studio."),
        ],
}
QUIZ_INTROS = {
    1: "Test your knowledge of the Power BI product family and licences, the three views of Desktop, connecting to data (Import vs DirectQuery), Power Query basics, and building your first report.",
    2: "Test your knowledge of the Power Query Editor, Applied Steps and M, column operations, filtering, removing duplicates and grouping, merging and appending queries, and query folding.",
    3: "Test your knowledge of star schemas, relationships (cardinality, direction, active and inactive), calculated columns vs measures, basic DAX aggregations, and CALCULATE.",
    4: "Test your knowledge of row and filter context, context transition, iterators, time intelligence, RANKX and TOPN, variables, and advanced patterns like Pareto.",
    5: "Test your knowledge of choosing chart types, slicers, cards and KPI visuals, conditional formatting, drill-down and drill-through, and bookmarks and buttons.",
    6: "Test your knowledge of the Power BI Service, workspace roles and apps, row-level security, scheduled refresh and gateways, and performance tuning.",
}


# ── apply ───────────────────────────────────────────────────────────────────────────────────────────────────
def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, (src, alt, cap, *pos) in FIGURES.items():   # optional 4th item: insert after that section (default: the first)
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
    for k in re.findall(rf"\nL\['({PREFIX}-w\d-l\d)'\]", lf.text):
        lf.set_top_field(k, "practice", PRACTICE)
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    txt = re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt)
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
         "alter table public.quiz_questions add column if not exists code text;", ""]
    if LESSON_TITLES:
        L.append("-- 2) lesson titles that match the lesson content")
        for key, title in LESSON_TITLES.items():
            L.append(f"update public.lessons set title = {sql_text(title)} where content_url = {sql_text(key)};")
        L.append("")
    L += ["-- quizzes: 10 questions per week, varied answer positions, with explanations",
          f"delete from public.quiz_questions where lesson_id in (select id from public.lessons where content_url like '{PREFIX}-w%-quiz');"]
    for wk, qs in QUIZZES.items():
        rows = []
        slots = [0, 1, 2, 3] * 3                       # balanced answer positions: each used 2–3 times a week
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
