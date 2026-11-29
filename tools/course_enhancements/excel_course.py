"""Excel for Data Analysis — portal course enhancement (Nov 2026 review).

    python tools/course_enhancements/excel_course.py

Idempotent. Writes:
  content/lessons/excel-content.js    diagrams, Excel-rendered figures, common-mistake boxes, "Go deeper" links, practice files
  docs/private/sql/excel-course.sql   60 new quiz questions with explanations, for the owner to paste into Supabase
Practice data: tools/course_enhancements/excel_data.py → assets/data/excel/. Every "Check:" value in the lessons was
calculated by Microsoft Excel (2019) on that workbook; renders come from tools/diagrams/excel_renders.py (Excel itself).
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, shuffled_quiz, sql_text  # noqa: E402

FILE = "excel-content.js"
COURSE = "Excel for Data Analysis"
PREFIX = "excel"
D = "assets/lessons/excel/diagrams/"
X = "assets/lessons/excel/renders/"
PRACTICE = "assets/data/excel/dsa-excel-practice.zip"

# (lesson, src, alt, caption, position: section index or "ex" = just before the exercise)
FIGURES = [
    ("excel-w1-l2", D + "date-serial.svg", "Serial numbers 1, 45658, 46355 and 46355.5 above the dates and time they represent",
     "Dates are numbers: format changes how they look, not what they are.", 0),
    ("excel-w1-l3", D + "references.svg", "Relative, absolute and mixed references and how each changes when a formula is copied down and across",
     "The dollar sign pins the column, the row, or both.", 0),
    ("excel-w2-l2", D + "lookups.svg", "A product table with the same price lookup written as VLOOKUP, INDEX MATCH and XLOOKUP",
     "One lookup, three formulas — this lesson and the next two cover each in turn.", 0),
    ("excel-w3-l1", D + "sumifs.svg", "Six rows checked against two conditions; the three rows meeting both are summed",
     "SUMIFS adds only the rows that pass every condition.", 0),
    ("excel-w3-l4", D + "spill.svg", "A SORT UNIQUE formula in F2 spilling four region names down, and the SPILL error explained",
     "One formula fills as many cells as the result needs.", 0),
    ("excel-w3-l5", D + "table-refs.svg", "The SalesData table with a calculated Margin column and examples of structured references",
     "Structured references name the column instead of the cell range.", 1),
    ("excel-w5-l1", D + "pivot-areas.svg", "The four PivotTable areas and the region by month table they produce",
     "Four boxes, one summary.", 1),
    ("excel-w6-l3", D + "vba-model.svg", "The VBA object hierarchy from Application to Range with a code example",
     "Every line of VBA walks down this hierarchy.", 0),
    ("excel-w4-l2", X + "combo-chart.png", "Excel combo chart of 2025 monthly revenue columns with a margin percentage line on a secondary axis",
     "Made in Excel from the practice workbook: revenue on the left axis, margin % on the right. November is the peak month.", "ex"),
    ("excel-w4-l3", X + "colour-scale.png", "Region by month revenue grid with a red-yellow-green colour scale; East's weak months stand out in red",
     "A 3-colour scale on the Grid sheet, exactly as Excel draws it — East in Jan, Feb and Jul is the weakest.", "ex"),
    ("excel-w4-l4", X + "sparklines.png", "Product by month revenue table with line sparklines in the last column, high points green and low points red",
     "Line sparklines on the Monthly sheet with the high and low points marked — each product's year at a glance.", "ex"),
    ("excel-w5-l1", X + "pivot-region-month.png", "Excel PivotTable of revenue with regions in rows and months in columns and grand totals",
     "The PivotTable from this lesson's exercise, built by Excel: Grand Total 1,95,27,570.", "ex"),
    ("excel-w5-l2", X + "pivot-top5.png", "PivotTable of the top 5 products by revenue with a percentage of grand total column",
     "Top 5 value filter plus Show Values As → % of Grand Total. Note: after a Top 5 filter the grand total is the total of the five shown.", "ex"),
    ("excel-w5-l5", X + "pivot-chart.png", "Excel PivotChart of 2025 revenue by region, sorted from South to East",
     "A PivotChart is just a chart of a PivotTable — sort the PivotTable and the bars follow.", "ex"),
]

M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "excel-w1-l2": ("excel", [M("Numbers stored as text",
                                "=SUM('Raw Data'!F2:F1351)\n→ 73 quantities are text and are skipped",
                                "Data → Text to Columns → Finish\n(or =VALUE(F2) in a helper column)",
                                "Text that looks like a number is left-aligned and ignored by SUM. Convert the column first — the Raw Data sheet has 73 of them.")]),
    "excel-w1-l3": ("excel", [M("Copying a formula with an unlocked rate cell",
                                "D2: =C2*G1   copied down → D3: =C3*G2 → 0",
                                "D2: =C2*$G$1  copied down → D3: =C3*$G$1",
                                "Relative references move when copied, so the rate cell drifts to empty cells. Lock it with F4.")]),
    "excel-w1-l4": ("excel", [M("Dividing by a cell that can be zero",
                                "=C8/B8   → #DIV/0!",
                                "=IFERROR(C8/B8, 0)\n(or =IF(B8=0, \"no target\", C8/B8))",
                                "Row 8 of the Reps sheet has a target of 0. Wrap divisions that can legitimately hit zero — but don't wrap everything, or real mistakes disappear too.")]),
    "excel-w1-l5": ("excel", [M("FIND on text that still has stray spaces",
                                "=LEFT(A2, FIND(\" \",A2)-1)\n→ \"\" for \"  gautam nair  \"",
                                "=LEFT(TRIM(A2), FIND(\" \",TRIM(A2))-1)\n→ \"gautam\"",
                                "The first space in the raw text is the leading one, so LEFT returns nothing. Clean with TRIM first, then split.")]),
    "excel-w2-l1": ("excel", [M("A COUNTIF range that slides as you copy",
                                "D2: =COUNTIF(A2:A46, A2)\n→ D3: =COUNTIF(A3:A47, A3) …",
                                "D2: =COUNTIF($A$2:$A$46, A2)",
                                "Without $ the range moves down with each row and stops counting earlier rows, so duplicates go unflagged.")]),
    "excel-w2-l2": ("excel", [M("Leaving out FALSE",
                                "=VLOOKUP(B2, Products!$A$2:$D$13, 4)",
                                "=VLOOKUP(B2, Products!$A$2:$D$13, 4, FALSE)",
                                "Without FALSE, VLOOKUP does an approximate match and assumes the first column is sorted. On unsorted data it returns a wrong row with no error."),
                              M("An unlocked table range",
                                "=VLOOKUP(B2, Products!A2:D13, 4, FALSE)\ncopied down → A3:D14, A4:D15 …",
                                "=VLOOKUP(B2, Products!$A$2:$D$13, 4, FALSE)",
                                "As the range slides down, the first products drop out of it and their lookups return #N/A.")]),
    "excel-w2-l3": ("excel", [M("MATCH without the 0",
                                "=MATCH(\"Monitor\", Products!B2:B13)",
                                "=MATCH(\"Monitor\", Products!B2:B13, 0)",
                                "MATCH's default (1) is approximate and needs sorted data. 0 means exact — almost always what you want for names and codes.")]),
    "excel-w2-l4": ("excel", [M("XLOOKUP arrays of different sizes",
                                "=XLOOKUP(B2, Products!A2:A13, Products!D2:D12)",
                                "=XLOOKUP(B2, Products!A2:A13, Products!D2:D13)",
                                "lookup_array and return_array must line up row for row; a one-row difference returns #VALUE!.")]),
    "excel-w3-l1": ("excel", [M("Comparing with a cell inside the quotes",
                                "=COUNTIF(SalesData[Revenue], \">E1\")",
                                "=COUNTIF(SalesData[Revenue], \">\"&E1)",
                                "Inside quotes, E1 is just text. Join the operator and the cell with & so the comparison uses E1's value.")]),
    "excel-w3-l3": ("excel", [M("Calling WEEKNUM(…, 2) the ISO week",
                                "=WEEKNUM(DATE(2027,1,1), 2)   → 1",
                                "=ISOWEEKNUM(DATE(2027,1,1))   → 53",
                                "WEEKNUM puts 1 January in week 1. ISO weeks start on the Monday of the week containing the first Thursday, so early-January dates can belong to week 52 or 53 of the previous year.")]),
    "excel-w3-l4": ("excel", [M("Something in the way of a spill",
                                "F2: =SORT(UNIQUE(SalesData[Region]))\nF4 already contains \"x\" → #SPILL!",
                                "Clear F3:F5 (or move the formula)\n→ East, North, South, West",
                                "A dynamic array needs empty cells for its whole result. Excel shows a dashed border around the range it wants.")]),
    "excel-w4-l3": ("excel", [M("A row-highlighting rule without the $",
                                "Applies to A2:D100, rule: =C2<0",
                                "Applies to A2:D100, rule: =$C2<0",
                                "Without $ the column shifts too, so cell B2 tests B2, D2 tests D2… Lock the column so every cell in the row checks column C.")]),
    "excel-w5-l1": ("text", [M("Expecting a PivotTable to update itself",
                               "Add 100 rows to the data\n→ PivotTable shows the old totals",
                               "Data in an Excel table → PivotTable Analyze → Refresh (Alt+F5)",
                               "PivotTables read a snapshot (the pivot cache). Refresh after every data change; an Excel table as the source also picks up the new rows.")]),
    "excel-w6-l1": ("excel", [M("Averaging percentages in the total row",
                                "Total row on Margin %: Average\n→ every order weighted equally",
                                "=SUM(SalesData[Margin]) / SUM(SalesData[Revenue])\n→ 21.2%",
                                "A ₹450 order's margin would count as much as a ₹1,74,000 order's. The overall margin is total margin ÷ total revenue.")]),
    "excel-w6-l2": ("text", [M("Saving a macro in a .xlsx file",
                               "File → Save As → Excel Workbook (*.xlsx)\n→ \"VB project cannot be saved\" — macros deleted",
                               "File → Save As → Excel Macro-Enabled Workbook (*.xlsm)",
                               "The .xlsx format cannot hold VBA. Keep macros in .xlsm (or in your Personal Macro Workbook).")]),
    "excel-w6-l3": ("text", [M("Unqualified Range in a macro",
                               "Range(\"A1\").Value = \"Report\"\n' writes to whichever sheet is active",
                               "ThisWorkbook.Sheets(\"Dashboard\").Range(\"A1\").Value = \"Report\"",
                               "A bare Range refers to the active sheet, so the macro edits different sheets depending on what the user last clicked. Name the sheet.")]),
}

R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
MS = "https://support.microsoft.com/en-us/office/"
RESOURCES = {
    "excel-w1-l1": [R("Keyboard shortcuts in Excel", "https://support.microsoft.com/en-us/accessibility/excel/keyboard-shortcuts-in-excel", "Reference")],
    "excel-w1-l2": [R("Apply data validation to cells", "https://support.microsoft.com/en-us/excel/get-started/apply-data-validation-to-cells", "Docs")],
    "excel-w1-l3": [R("Switch between relative, absolute and mixed references", "https://support.microsoft.com/en-us/excel/switch-between-relative-absolute-and-mixed-references", "Docs")],
    "excel-w1-l4": [R("IFS function", "https://support.microsoft.com/en-us/excel/functions/ifs-function", "Reference")],
    "excel-w1-l5": [R("TEXT function", "https://support.microsoft.com/en-us/excel/functions/text-function", "Reference"),
                    R("TRIM function", "https://support.microsoft.com/en-us/excel/functions/trim-function", "Reference")],
    "excel-w2-l1": [R("Filter for unique values or remove duplicates", "https://support.microsoft.com/en-us/excel/get-started/filter-for-unique-values-or-remove-duplicate-values", "Docs")],
    "excel-w2-l2": [R("VLOOKUP function", "https://support.microsoft.com/en-us/excel/functions/vlookup-function", "Reference")],
    "excel-w2-l3": [R("Look up values with VLOOKUP, INDEX or MATCH", "https://support.microsoft.com/en-us/excel/look-up-values-with-vlookup-index-or-match", "Docs")],
    "excel-w2-l4": [R("XLOOKUP function", "https://support.microsoft.com/en-us/excel/functions/xlookup-function", "Reference")],
    "excel-w2-l5": [R("Create a drop-down list", "https://support.microsoft.com/en-us/excel/get-started/create-a-drop-down-list", "Docs")],
    "excel-w3-l1": [R("SUMIFS function", "https://support.microsoft.com/en-us/excel/functions/sumifs-function", "Reference"),
                    R("COUNTIFS function", "https://support.microsoft.com/en-us/excel/functions/countifs-function", "Reference")],
    "excel-w3-l3": [R("DATEDIF function", "https://support.microsoft.com/en-us/excel/functions/datedif-function", "Reference"),
                    R("ISOWEEKNUM function", "https://support.microsoft.com/en-us/excel/functions/isoweeknum-function", "Reference")],
    "excel-w3-l4": [R("Dynamic array formulas and spilled array behaviour", "https://support.microsoft.com/en-us/excel/dynamic-array-formulas-and-spilled-array-behavior", "Docs"),
                    R("FILTER function", "https://support.microsoft.com/en-us/excel/functions/filter-function", "Reference")],
    "excel-w3-l5": [R("Using structured references with Excel tables", "https://support.microsoft.com/en-us/excel/using-structured-references-with-excel-tables", "Docs")],
    "excel-w4-l1": [R("Create a chart from start to finish", "https://support.microsoft.com/en-us/excel/get-started/create-a-chart-from-start-to-finish", "Docs")],
    "excel-w4-l3": [R("Use conditional formatting to highlight information", "https://support.microsoft.com/en-us/excel/use-conditional-formatting-to-highlight-information-in-excel", "Docs")],
    "excel-w4-l4": [R("Use sparklines to show data trends", "https://support.microsoft.com/en-us/excel/get-started/use-sparklines-to-show-data-trends", "Docs")],
    "excel-w5-l1": [R("Create a PivotTable to analyse worksheet data", "https://support.microsoft.com/en-us/excel/get-started/create-a-pivottable-to-analyze-worksheet-data", "Docs")],
    "excel-w5-l2": [R("Group or ungroup data in a PivotTable", "https://support.microsoft.com/en-us/excel/get-started/group-or-ungroup-data-in-a-pivottable", "Docs")],
    "excel-w5-l3": [R("Calculate values in a PivotTable", "https://support.microsoft.com/en-us/excel/calculate-values-in-a-pivottable", "Docs")],
    "excel-w5-l4": [R("Use slicers to filter data", "https://support.microsoft.com/en-us/excel/get-started/use-slicers-to-filter-data", "Docs")],
    "excel-w5-l5": [R("Create a PivotChart", "https://support.microsoft.com/en-us/excel/get-started/create-a-pivotchart", "Docs")],
    "excel-w6-l2": [R("Automate tasks with the Macro Recorder", "https://support.microsoft.com/en-us/excel/automate-tasks-with-the-macro-recorder", "Docs")],
    "excel-w6-l3": [R("Excel VBA reference", "https://learn.microsoft.com/en-us/office/vba/api/overview/excel", "Reference")],
    "excel-w6-l4": [R("openpyxl documentation", "https://openpyxl.readthedocs.io/en/stable/", "Docs"),
                    R("XlsxWriter documentation", "https://xlsxwriter.readthedocs.io/", "Docs")],
}

Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [Q("What is the difference between a workbook and a worksheet?", "A workbook is the whole file; a worksheet is one tab (grid) inside it",
          ["They are the same thing", "A worksheet contains several workbooks", "A workbook is a single cell range"],
          "One .xlsx file = one workbook, which can hold many worksheets."),
        Q("What does Excel actually store for the date 29-Nov-2026?", "The number 46,355, displayed with a date format",
          ["The text \"29-Nov-2026\"", "Three numbers: day, month and year", "A timestamp in seconds"],
          "Dates are serial numbers (days since 1-Jan-1900), so you can subtract and add them."),
        Q("A column of numbers is left-aligned, has green triangles and SUM returns 0. What is wrong?", "The numbers are stored as text",
          ["The column is hidden", "The workbook is in manual calculation", "The numbers are negative"],
          "Convert them with Text to Columns → Finish, or VALUE()."),
        Q("D2 contains =C2*$G$1. What is in D3 after copying it down one row?", "=C3*$G$1", ["=C3*$G$2", "=C2*$G$1", "=D3*$G$1"],
          "Relative parts move with the copy; $-locked parts stay."),
        Q("Which reference keeps the row fixed but lets the column change when copied across?", "A$1", ["$A1", "$A$1", "A1"],
          "The $ sits in front of the part that must not change — here the row number."),
        Q("Which function counts cells that contain numbers only?", "COUNT", ["COUNTA", "COUNTBLANK", "SUM"],
          "COUNTA counts any non-empty cell, including text."),
        Q("What does this return when C8 is 9,00,000 and B8 is 0?", "0", ["#DIV/0!", "9,00,000", "TRUE"],
          "IFERROR replaces the division-by-zero error with the value you give.", "=IFERROR(C8/B8, 0)"),
        Q("Which IFS formula correctly gives \"F\" for anything below 70?", "=IFS(A2>=90,\"A\", A2>=80,\"B\", A2>=70,\"C\", TRUE,\"F\")",
          ["=IFS(A2>=70,\"C\", A2>=80,\"B\", A2>=90,\"A\", TRUE,\"F\")", "=IFS(A2>=90,\"A\", A2>=80,\"B\", A2>=70,\"C\")", "=IF(A2>=90,\"A\",\"B\",\"C\",\"F\")"],
          "Test the highest band first; TRUE at the end is the \"everything else\" case. The first wrong option gives a 95 a \"C\"."),
        Q("What does =MID(\"James Bond 007\", 7, 4) return?", "Bond", ["James", "007", "Bond 007"],
          "MID takes 4 characters starting at position 7."),
        Q("Why use =PROPER(TRIM(A2)) on imported names?", "TRIM removes stray spaces and PROPER fixes the capitalisation",
          ["It converts names to numbers", "It sorts the names", "It removes duplicate names"],
          "Imported text often has leading, trailing or double spaces and inconsistent case."),
        ],
    2: [Q("Which formula flags every copy of a duplicated ID in A2:A46 when copied down?", "=COUNTIF($A$2:$A$46, A2)>1",
          ["=COUNTIF(A2:A46, A2)>1", "=COUNT($A$2:$A$46)>1", "=A2=A3"], "Lock the range; only the value being counted (A2) should move."),
        Q("What does Data → Remove Duplicates do?", "Deletes duplicate rows in place, keeping the first of each",
          ["Highlights duplicates in red", "Creates a new sheet of unique values", "Counts duplicates without changing data"],
          "It is destructive — work on a copy or be ready to Ctrl+Z."),
        Q("What does FALSE do as VLOOKUP's fourth argument?", "Asks for an exact match", ["Returns FALSE when not found", "Searches from the bottom up", "Makes the lookup case-sensitive"],
          "Without it VLOOKUP does an approximate match on what it assumes is sorted data."),
        Q("Why can't VLOOKUP return a product's code when you search by its name in column B and the code is in column A?",
          "VLOOKUP can only return columns to the right of the lookup column", ["Codes are text", "VLOOKUP cannot search text", "Column A is hidden"],
          "INDEX/MATCH or XLOOKUP can look left."),
        Q("What does MATCH return?", "The position of the value in the range", ["The value itself", "TRUE or FALSE", "The cell address"],
          "INDEX then uses that position to fetch a value from any column."),
        Q("Which formula returns Monitor's code (column A) by searching its name (column B)?", "=INDEX(A2:A13, MATCH(\"Monitor\", B2:B13, 0))",
          ["=VLOOKUP(\"Monitor\", A2:B13, 1, FALSE)", "=MATCH(\"Monitor\", A2:A13, 0)", "=INDEX(B2:B13, MATCH(\"Monitor\", A2:A13, 0))"],
          "MATCH finds the row in the name column; INDEX returns that row from the code column."),
        Q("What is XLOOKUP's default match mode?", "Exact match", ["Approximate match", "Wildcard match", "Binary search"],
          "That makes it safer than VLOOKUP, whose default is approximate."),
        Q("How does XLOOKUP handle a missing value without IFERROR?", "Through its fourth argument, if_not_found", ["It returns 0 automatically", "It cannot", "Through search_mode -1"],
          "=XLOOKUP(B2, codes, prices, 0) returns 0 for an unknown code."),
        Q("Which XLOOKUP search_mode finds the most recent entry in a date-ordered list?", "-1 (last to first)", ["1 (first to last)", "2 (binary ascending)", "0"],
          "Searching from the bottom returns the latest matching row."),
        Q("A second drop-down should list the cities of the country chosen in A2. What goes in its List source?", "=INDIRECT(A2)",
          ["=A2", "=VLOOKUP(A2, Cities, 2, FALSE)", "=UNIQUE(A2)"],
          "INDIRECT turns the text in A2 into a reference to the named range with that name."),
        ],
    3: [Q("In SUMIFS, which argument comes first?", "The range to sum", ["The first criteria range", "The first criteria", "The number of conditions"],
          "SUMIFS(sum_range, criteria_range1, criteria1, …) — unlike SUMIF, where sum_range is last."),
        Q("Which formula counts revenue values greater than the number in E1?", "=COUNTIF(SalesData[Revenue], \">\"&E1)",
          ["=COUNTIF(SalesData[Revenue], \">E1\")", "=COUNTIF(SalesData[Revenue], >E1)", "=COUNTIF(E1, SalesData[Revenue])"],
          "Join the operator and the cell with &; inside quotes E1 is just text."),
        Q("Conditions in SUMIFS are combined with…", "AND — a row must meet every condition", ["OR", "XOR", "Whichever is listed first"],
          "For OR, add two SUMIFS together (or use SUMPRODUCT)."),
        Q("Which function gives the ISO week number?", "ISOWEEKNUM", ["WEEKNUM(date, 2)", "WEEKDAY(date, 2)", "DATEDIF(date, \"W\")"],
          "WEEKNUM(…, 2) starts weeks on Monday but still puts 1 January in week 1; ISO weeks can put it in week 53."),
        Q("What does =EDATE(DATE(2026,1,31), 1) return?", "28-Feb-2026", ["31-Feb-2026", "03-Mar-2026", "01-Mar-2026"],
          "EDATE moves whole months and clips to the end of shorter months."),
        Q("Why group by =DATE(YEAR(A2), MONTH(A2), 1) rather than =TEXT(A2, \"mmm-yy\")?", "The DATE version sorts in time order; text sorts alphabetically",
          ["TEXT is slower", "DATE shows the month name", "TEXT cannot handle years"], "\"Apr-25\" would sort before \"Jan-25\"."),
        Q("What does #SPILL! mean?", "Cells needed for a dynamic array result are not empty", ["The formula has a typo", "The data has duplicates", "Excel ran out of memory"],
          "Clear the blocking cells and the result appears."),
        Q("Which formula returns all SalesData rows for the North region (Excel 365)?", "=FILTER(SalesData, SalesData[Region]=\"North\")",
          ["=SORT(SalesData, \"North\")", "=UNIQUE(SalesData[Region])", "=SUMIF(SalesData[Region], \"North\")"],
          "FILTER keeps the rows where the condition is TRUE."),
        Q("Inside an Excel table, what does [@Revenue] refer to?", "The Revenue value in the same row", ["The whole Revenue column", "The Revenue header", "The total of Revenue"],
          "SalesData[Revenue] is the whole column; @ means \"this row\"."),
        Q("Why is a table better than a fixed range like $A$2:$I$1351 for formulas and PivotTables?", "The table grows automatically as rows are added",
          ["Tables calculate faster", "Ranges cannot be used in SUMIFS", "Tables hide errors"],
          "New rows are included in every formula, chart and (after Refresh) PivotTable that uses the table."),
        ],
    4: [Q("Which chart best shows monthly revenue over a year?", "A line chart", ["A pie chart", "A scatter plot", "A 3-D column chart"],
          "Lines show change over time; columns also work for few periods."),
        Q("What is a combo chart's secondary axis for?", "Showing a second series with a different scale, such as margin % next to revenue",
          ["Adding a second chart title", "Showing data labels", "Sorting the categories"],
          "Without it a percentage series would be squashed flat against a revenue axis in lakhs."),
        Q("Why avoid 3-D pie charts?", "Perspective makes front slices look bigger than they are", ["Excel cannot print them", "They only allow 3 slices", "They are slower"],
          "Use a 2-D bar chart when exact comparison matters."),
        Q("A rule applied to A2:D100 should colour a whole row when column C is negative. Which rule?", "=$C2<0", ["=C2<0", "=$C$2<0", "=C$2<0"],
          "Lock the column, let the row move."),
        Q("Why do icon sets need numbers, not text like \"Above\"?", "Icon thresholds compare values numerically", ["Icons are only for dates", "Text cells cannot be formatted", "They work only on percentages"],
          "Use an attainment % column for the icons; add a text label next to it if you want one."),
        Q("What is a sparkline?", "A tiny chart inside a single cell", ["A chart animation", "A conditional formatting rule", "A pivot filter"],
          "Line, Column and Win/Loss sparklines show a row's trend at a glance."),
        Q("When should sparklines share the same vertical axis?", "When comparing the size of values across rows matters",
          ["Always", "Never", "Only for Win/Loss sparklines"], "Independent axes show each row's shape; a shared axis shows which rows are bigger."),
        Q("What does the number format \"₹#,##0.0,,\"&\"M\" (via TEXT) do to 19527570?", "Shows ₹19.5M", ["Shows ₹19,527,570", "Shows ₹195.3M", "Shows ₹1.95Cr"],
          "Each trailing comma divides by 1,000."),
        Q("Which is the one-screen rule for dashboards?", "Everything important is visible without scrolling", ["Use only one chart", "Use one colour", "Put all data on the dashboard"],
          "Readers should see the key message at a glance."),
        Q("How do you make a chart title follow a cell?", "Select the title, type = in the formula bar and click the cell",
          ["Double-click the title and type the cell address", "Right-click → Link title", "Titles cannot be linked"],
          "The title then changes whenever the cell's value changes."),
        ],
    5: [Q("Which PivotTable area turns field values into column headers?", "Columns", ["Rows", "Values", "Filters"],
          "Rows → labels down the side; Columns → labels across the top; Values → the numbers."),
        Q("You add 200 rows to the source table. What must you do for the PivotTable to include them?", "Refresh the PivotTable (Alt+F5)",
          ["Nothing — it updates itself", "Rebuild it from scratch", "Save and reopen the file"], "PivotTables read a cached copy of the data until refreshed."),
        Q("Why might Group be greyed out for a date field?", "The \"dates\" are stored as text", ["The PivotTable is filtered", "There are too many rows", "Grouping only works on numbers"],
          "Real Excel dates are needed for date grouping."),
        Q("How do you keep only the five largest products?", "Row Labels → Value Filters → Top 10 → set to Top 5", ["Sort and delete the rest", "Label Filters → Begins With", "Use a slicer"],
          "A value filter keeps working after every refresh."),
        Q("A calculated field (Revenue - COGS) / Revenue is computed from…", "The SUMs of Revenue and COGS for each cell", ["Each source row, then averaged", "The first row only", "The column averages"],
          "Calculated fields always work on summed values."),
        Q("Which Show Values As option gives month-on-month change?", "% Difference From → Base Item: (previous)", ["% of Grand Total", "Running Total In", "Rank Largest to Smallest"],
          "It compares each month with the one before."),
        Q("How do you make one slicer filter two PivotTables?", "Right-click the slicer → Report Connections → tick both", ["Copy the slicer", "Group the PivotTables", "It happens automatically"],
          "Both PivotTables must come from the same data source."),
        Q("What is a Timeline?", "A slicer for date fields that selects a period by dragging", ["A chart of dates", "A list of refresh times", "A filter for text fields"],
          "Switch between days, months, quarters and years in its corner."),
        Q("How is a PivotChart different from a normal chart?", "It is tied to a PivotTable and follows its filters, grouping and refreshes",
          ["It cannot be formatted", "It can only be a pie chart", "It ignores slicers"], "Change the PivotTable layout and the chart follows."),
        Q("After a Top 5 filter, what does % of Grand Total compare each product with?", "The total of the five products shown", ["The total of all products", "The largest product", "The previous month"],
          "Filtered-out items are not in the grand total; on the practice data Laptop shows 39.0% of the top-5 total."),
        ],
    6: [Q("What does Ctrl+T do?", "Turns the selected range into an Excel table", ["Opens a new tab", "Creates a PivotTable", "Toggles the total row"],
          "Name the table on the Table Design tab afterwards."),
        Q("In which format must you save a workbook with macros?", ".xlsm", [".xlsx", ".csv", ".xltx"], ".xlsx cannot store VBA; Excel removes the macros."),
        Q("What does \"Use Relative References\" change when recording a macro?", "Actions are recorded relative to the active cell rather than fixed addresses",
          ["Formulas become relative", "The macro runs faster", "The macro works in other workbooks"], "Useful when the macro should act wherever the user starts it."),
        Q("Which shortcut opens the Visual Basic Editor?", "Alt+F11", ["Ctrl+F11", "Alt+F8", "F5"], "Alt+F8 lists macros to run."),
        Q("In VBA, what does ws.Cells(ws.Rows.Count, \"A\").End(xlUp).Row find?", "The last used row in column A", ["The first empty row", "The number of sheets", "The header row"],
          "It jumps up from the very bottom of the sheet, like Ctrl+Up."),
        Q("Why turn Application.ScreenUpdating off in a macro?", "Excel stops redrawing the screen, so the macro runs faster without flicker",
          ["It hides the workbook", "It stops other users", "It disables formulas"], "Switch it back on at the end (and in error handling)."),
        Q("Which Python library can read AND modify an existing .xlsx file?", "openpyxl", ["xlsxwriter", "csv", "matplotlib"],
          "xlsxwriter only writes new files."),
        Q("What does pd.read_excel('quarterly.xlsx', sheet_name=None) return?", "A dictionary of DataFrames, one per sheet", ["Only the first sheet", "A list of sheet names", "An error"],
          "None means \"all sheets\"."),
        Q("Why base a dashboard's PivotTables on an Excel table?", "One Refresh then includes all new rows", ["Tables hide the data", "PivotTables need tables", "Tables protect the sheet"],
          "The table grows; the PivotTable reads the table, not a fixed range."),
        Q("How can a chart title show which region a slicer has selected?", "Connect the slicer to a small helper PivotTable and build the title from its rows",
          ["=GETPIVOTDATA(\"Region\", …)", "Link the title directly to the slicer", "Slicer selections cannot be read"],
          "A slicer's state is visible only through the PivotTables it filters."),
        ],
}
QUIZ_INTROS = {
    1: "Test your knowledge of workbooks and data types, cell references, the core functions (SUM, COUNT, AVERAGE, IF, IFERROR, IFS) and text functions.",
    2: "Test your knowledge of finding and removing duplicates, VLOOKUP, INDEX/MATCH, XLOOKUP and drop-down lists.",
    3: "Test your knowledge of SUMIFS and COUNTIFS, logical functions, dates, dynamic arrays and Excel tables.",
    4: "Test your knowledge of choosing and formatting charts, conditional formatting, sparklines and dashboard design.",
    5: "Test your knowledge of PivotTables, grouping and filtering, calculated fields, slicers, timelines and PivotCharts.",
    6: "Test your knowledge of Excel tables, recording macros, VBA basics, Python with Excel and the capstone dashboard.",
}


def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, src, alt, cap, pos in FIGURES:
        if not lf.has(key, src):
            obj = {"type": "figure", "src": src, "alt": alt, "caption": cap}
            lf.insert_before_exercise(key, obj) if pos == "ex" else lf.insert_after(key, pos, obj)
            log.append(f"figure   {key} ← {Path(src).stem}")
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

    def ex_lang(m):      # Python solutions as Python, VBA as text, Excel steps/formulas with the Excel colouring
        start = m.end()
        sol = txt[start:txt.find("` }", start)]
        lang = "python" if re.search(r"^\s*import ", sol, re.M) else "excel"
        return m.group(0).replace("{ type: 'exercise',", "{ type: 'exercise', lang: '" + lang + "',")
    txt = re.sub(r"\{ type: 'exercise', (?!lang:)title:", ex_lang, txt)
    for wk, intro in QUIZ_INTROS.items():
        txt = re.sub(rf"(L\['{PREFIX}-w{wk}-quiz'\][^\n]*\n  \{{ type:'text', body:`<h2>[^<]*</h2><p>)[^<]*(</p>)", lambda m: m.group(1) + intro + m.group(2), txt)
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log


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
    print("  SQL →", build_sql())
