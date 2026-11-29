"""Images rendered by Microsoft Excel itself (Windows + Excel required) for the Excel course.

    python tools/diagrams/excel_renders.py

Builds charts, PivotTables, conditional formatting and sparklines from the practice workbook in a hidden Excel
instance (working on a copy), then exports each one as a PNG to assets/lessons/excel/renders/. What students see is
exactly what Excel produces.
"""
from __future__ import annotations

import shutil
import time
from pathlib import Path

import win32com.client as win32
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "assets" / "data" / "excel" / "dsa-excel-practice.xlsx"
OUT = ROOT / "assets" / "lessons" / "excel" / "renders"
WORK = Path(r"E:/dsa-scratch/excel_render/work.xlsx") if Path("E:/").exists() else ROOT / "_excel_work.xlsx"
NAVY, TEAL, GOLD = 0x3D2610, 0x727A2E, 0x4F8DB0          # BGR for Excel's .Color
XL_COLUMN, XL_LINE, XL_PIE = 51, 4, 5


def export_range(ws, rng, name, pad=8):
    """A worksheet range → PNG, rendered by Excel's own PDF export (keeps conditional formatting and sparklines)."""
    import pymupdf as fitz
    pdf = WORK.parent / (Path(name).stem + ".pdf")
    ws.PageSetup.PrintArea = rng
    ws.PageSetup.Zoom = False
    ws.PageSetup.FitToPagesWide = 1
    ws.PageSetup.FitToPagesTall = 1
    ws.PageSetup.Orientation = 2                             # landscape
    ws.ExportAsFixedFormat(0, str(pdf), 0, True, False)      # xlTypePDF, standard quality, include doc properties
    doc = fitz.open(str(pdf))
    doc[0].get_pixmap(dpi=150).save(str(OUT / name))
    doc.close()
    trim(OUT / name)


def trim(path):
    im = Image.open(path).convert("RGB")
    bg = Image.new("RGB", im.size, (255, 255, 255))
    from PIL import ImageChops
    box = ImageChops.difference(im, bg).getbbox()
    if box:
        im.crop((max(0, box[0] - 6), max(0, box[1] - 6), min(im.width, box[2] + 6), min(im.height, box[3] + 6))).save(path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(SRC, WORK)
    xl = win32.DispatchEx("Excel.Application")
    xl.Visible = False
    xl.DisplayAlerts = False
    xl.ScreenUpdating = True
    wb = xl.Workbooks.Open(str(WORK))
    try:
        sd = wb.Worksheets("SalesData")
        # Monthly summary with formulas (also a check that SUMIFS by month works)
        ms = wb.Worksheets.Add()
        ms.Name = "Monthly Summary"
        ms.Range("A1:C1").Value = (("Month", "Revenue", "Margin %"),)
        for m in range(1, 13):
            row = m + 1
            ms.Range(f"A{row}").Formula = f"=DATE(2025,{m},1)"
            ms.Range(f"B{row}").Formula = (f'=SUMIFS(SalesData[Revenue],SalesData[Date],">="&A{row},SalesData[Date],"<"&EDATE(A{row},1))')
            ms.Range(f"C{row}").Formula = (f'=1-SUMIFS(SalesData[COGS],SalesData[Date],">="&A{row},SalesData[Date],"<"&EDATE(A{row},1))/B{row}')
        ms.Range("A2:A13").NumberFormat = "mmm"
        ms.Range("B2:B13").NumberFormat = "#,##0"
        ms.Range("C2:C13").NumberFormat = "0.0%"
        xl.CalculateFull()

        # 1. Combo chart: revenue columns + margin % line on a secondary axis (Week 4, Lesson 2)
        co = ms.ChartObjects().Add(250, 10, 620, 320)
        ch = co.Chart
        ch.SetSourceData(ms.Range("A1:C13"))
        ch.ChartType = XL_COLUMN
        s_rev, s_m = ch.SeriesCollection(1), ch.SeriesCollection(2)
        s_m.ChartType = XL_LINE
        s_m.AxisGroup = 2
        s_rev.Format.Fill.ForeColor.RGB = TEAL
        s_m.Format.Line.ForeColor.RGB = GOLD
        s_m.Format.Line.Weight = 2.5
        ch.HasTitle = True
        ch.ChartTitle.Text = "2025 revenue (columns) and margin % (line, secondary axis)"
        ch.Axes(2, 2).MinimumScale = 0
        ch.Axes(2, 2).MaximumScale = 0.3
        ch.ChartArea.Format.Line.Visible = 0
        ch.Export(str(OUT / "combo-chart.png"))

        # 2. Conditional formatting: colour scale on the region × month grid (Week 4, Lesson 3)
        g = wb.Worksheets("Grid")
        cs = g.Range("B2:M5").FormatConditions.AddColorScale(3)
        cs.ColorScaleCriteria(1).FormatColor.Color = 0x6B69F8   # red-ish (BGR)
        cs.ColorScaleCriteria(2).FormatColor.Color = 0x84EBFF   # yellow
        cs.ColorScaleCriteria(3).FormatColor.Color = 0x7BBE63   # green
        g.Range("A1:M5").Columns.AutoFit()
        export_range(g, "A1:M5", "colour-scale.png")

        # 3. Sparklines with high/low points (Week 4, Lesson 4)
        mo = wb.Worksheets("Monthly")
        mo.Range("N1").Value = "Trend"
        mo.Columns("N").ColumnWidth = 22
        sg = mo.Range("N2:N13").SparklineGroups.Add(1, "Monthly!B2:M13")   # xlSparkLine
        sg.Points.Highpoint.Visible = True
        sg.Points.Lowpoint.Visible = True
        sg.Points.Highpoint.Color.Color = 0x50B000      # green (BGR)
        sg.Points.Lowpoint.Color.Color = 0x2626C0       # red (BGR)
        sg.SeriesColor.Color = TEAL
        for r in range(2, 14):
            mo.Rows(r).RowHeight = 22
        mo.Range("B2:M13").NumberFormat = '#,##0,"K"'
        mo.Range("A1:N13").Columns.AutoFit()
        mo.Columns("N").ColumnWidth = 22
        export_range(mo, "A1:N13", "sparklines.png")

        # 4. PivotTable: Region × Month, sum of revenue (Week 5, Lessons 1–2)
        pv = wb.Worksheets.Add()
        pv.Name = "Pivot"
        cache = wb.PivotCaches().Create(1, "SalesData")         # xlDatabase
        pt = cache.CreatePivotTable(pv.Range("A3"), "RegionPivot")
        pt.PivotFields("Region").Orientation = 1                # xlRowField
        pt.AddDataField(pt.PivotFields("Revenue"), "Sum of Revenue", -4157)
        pt.DataBodyRange.NumberFormat = "#,##0"
        pt.PivotFields("Date").Orientation = 2                  # xlColumnField
        pt.PivotFields("Date").DataRange.Cells(1).Group(Start=True, End=True, Periods=(False, False, False, False, True, False, False))
        pv.Columns.AutoFit()
        xl.CalculateFull()
        export_range(pv, pt.TableRange1.Address, "pivot-region-month.png")

        # 5. PivotTable: top 5 products, Show Values As % of Grand Total (Week 5, Lesson 3)
        pt2 = cache.CreatePivotTable(pv.Range("A14"), "ProductPivot")
        pt2.PivotFields("Product").Orientation = 1
        f1 = pt2.AddDataField(pt2.PivotFields("Revenue"), "Revenue ", -4157)
        f1.NumberFormat = "#,##0"
        f2 = pt2.AddDataField(pt2.PivotFields("Revenue"), "% of Grand Total", -4157)
        f2.Calculation = 8                                      # xlPercentOfTotal
        f2.NumberFormat = "0.0%"
        pt2.PivotFields("Product").AutoSort(2, "Revenue ")      # descending
        pt2.PivotFields("Product").PivotFilters.Add2(Type=1, DataField=pt2.PivotFields("Revenue "), Value1=5)   # xlTopCount
        pv.Columns.AutoFit()
        export_range(pv, pt2.TableRange1.Address, "pivot-top5.png")

        # 6. PivotChart of revenue by region (Week 5, Lesson 5)
        pt3 = cache.CreatePivotTable(pv.Range("H14"), "RegionOnly")
        pt3.PivotFields("Region").Orientation = 1
        pt3.AddDataField(pt3.PivotFields("Revenue"), "Total Revenue", -4157)
        pt3.PivotFields("Region").AutoSort(2, "Total Revenue")
        co2 = pv.ChartObjects().Add(400, 10, 460, 280)
        co2.Chart.SetSourceData(pt3.TableRange1)
        co2.Chart.ChartType = XL_COLUMN
        co2.Chart.SeriesCollection(1).Format.Fill.ForeColor.RGB = TEAL
        co2.Chart.HasTitle = True
        co2.Chart.ChartTitle.Text = "PivotChart: 2025 revenue by region (sorted)"
        co2.Chart.HasLegend = False
        co2.Chart.Axes(2).TickLabels.NumberFormat = "#,##0"
        co2.Chart.ChartArea.Format.Line.Visible = 0
        co2.Chart.Export(str(OUT / "pivot-chart.png"))
        print("exported:", sorted(p.name for p in OUT.glob("*.png")))
    finally:
        wb.Close(False)
        xl.Quit()


if __name__ == "__main__":
    main()
