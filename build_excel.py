from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.formatting.rule import ColorScaleRule, CellIsRule
from openpyxl.utils import get_column_letter

PROC_DIR = Path("data/processed")
OUT_PATH = Path("excel/nysdot_risk_summary.xlsx")
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

NAVY = "1B365D"
SLATE = "E2E8F0"
SUBTLE = "F8FAFC"
header_fill = PatternFill("solid", fgColor=NAVY)
header_font = Font(color="FFFFFF", bold=True, size=10)
kpi_fill = PatternFill("solid", fgColor=SLATE)
thin = Side(border_style="thin", color="CBD5E1")
border = Border(left=thin, right=thin, top=thin, bottom=thin)

REGIONS = [
    (1, "Capital District", "Albany"),
    (2, "Mohawk Valley", "Utica"),
    (3, "Central New York", "Syracuse"),
    (4, "Genesee Valley", "Rochester"),
    (5, "Western New York", "Buffalo"),
    (6, "Western Southern Tier", "Hornell"),
    (7, "North Country", "Watertown"),
    (8, "Hudson Valley", "Poughkeepsie"),
    (9, "Eastern Southern Tier", "Binghamton"),
    (10, "Long Island", "Hauppauge"),
    (11, "New York City", "New York City"),
]


def style_sheet(ws, freeze="A2", add_filter=True):
    ws.views.sheetView[0].showGridLines = True
    if freeze:
        ws.freeze_panes = freeze
    if add_filter and ws.max_row > 1:
        ws.auto_filter.ref = f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[1].height = 28

    for col_idx in range(1, ws.max_column + 1):
        col_letter = get_column_letter(col_idx)
        max_len = max(
            len(str(ws.cell(row=r, column=col_idx).value or ""))
            for r in range(1, min(ws.max_row + 1, 100))
        )
        ws.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 30)


def write_df(ws, df):
    for row in dataframe_to_rows(df, index=False, header=True):
        ws.append(row)


wb = Workbook()

# ---------------------------------------------------------
# Tab 1: Executive_Summary (live formulas)
# ---------------------------------------------------------
ws_exec = wb.active
ws_exec.title = "Executive_Summary"
ws_exec["A1"] = "NYSDOT Bridge Conditions & Traffic Exposure — Executive Scorecard"
ws_exec["A1"].font = Font(bold=True, size=14, color=NAVY)
ws_exec.merge_cells("A1:D1")
ws_exec["A2"] = "Source: Open Data NY (Bridge Conditions Oct 2026 | AADT 2010–2019, Feb 2020 vintage)"
ws_exec["A2"].font = Font(italic=True, size=9.5, color="475569")
ws_exec.merge_cells("A2:D2")

kpis = [
    ("Total Bridges Analyzed", "=SUM(County_Risk!C2:C63)", "#,##0"),
    ("Total Poor-Condition Bridges", "=SUM(County_Risk!D2:D63)", "#,##0"),
    ("Statewide % Poor", "=SUM(County_Risk!D2:D63)/SUM(County_Risk!C2:C63)", "0.0%"),
    ("Local-Owned Poor Bridges", "=SUM(County_Risk!E2:E63)", "#,##0"),
    ("Local Share of All Poor Bridges", "=SUM(County_Risk!E2:E63)/SUM(County_Risk!D2:D63)", "0.0%"),
    ("High-Risk Counties (Index >= 750)", '=COUNTIF(County_Risk!O2:O63,"High")', "#,##0"),
]

ws_exec["A4"] = "Key Metric"
ws_exec["B4"] = "Value"
for c in ("A4", "B4"):
    ws_exec[c].fill = header_fill
    ws_exec[c].font = header_font
    ws_exec[c].border = border

for idx, (label, formula, fmt) in enumerate(kpis, start=5):
    ws_exec.cell(row=idx, column=1, value=label).border = border
    val_cell = ws_exec.cell(row=idx, column=2, value=formula)
    val_cell.number_format = fmt
    val_cell.font = Font(bold=True, size=11, color=NAVY)
    val_cell.fill = kpi_fill
    val_cell.border = border

ws_exec["A13"] = "Next Manual Step in Excel:"
ws_exec["A13"].font = Font(bold=True, color=NAVY)
ws_exec["A14"] = "Go to the Owner_by_Region tab -> Insert -> PivotTable -> Place it on a new tab named Pivot_Dashboard."
ws_exec["A15"] = "Add Region & Owner Group as Rows/Columns, Total & Poor Bridges as Values, and Insert -> Slicer for Owner Group."
ws_exec.column_dimensions["A"].width = 40
ws_exec.column_dimensions["B"].width = 18
ws_exec.column_dimensions["C"].width = 18
ws_exec.column_dimensions["D"].width = 18

# ---------------------------------------------------------
# Tab 2: County_Risk (with live XLOOKUP + Conditional Formatting)
# ---------------------------------------------------------
county_df = pd.read_csv(PROC_DIR / "03_county_summary.csv")
# Convert percentage columns from 0-100 to Excel decimals (0-1)
county_df["pct_poor"] = county_df["pct_poor"] / 100.0
county_df["pct_aadt_change_2010_2019"] = county_df["pct_aadt_change_2010_2019"] / 100.0

ws_county = wb.create_sheet("County_Risk")
write_df(ws_county, county_df)
ws_county.cell(row=1, column=14, value="region_name")
ws_county.cell(row=1, column=15, value="risk_tier")

for r in range(2, ws_county.max_row + 1):
    # _xlfn.XLOOKUP displays as clean XLOOKUP(...) inside Excel 365 / 2021+
    ws_county.cell(
        row=r,
        column=14,
value=f'=IFERROR(INDEX(Region_Lookup!$B$2:$B$12,MATCH(A{r},Region_Lookup!$A$2:$A$12,0)),"Unknown")',    )
    ws_county.cell(
        row=r,
        column=15,
        value=f'=IF(M{r}>=750,"High",IF(M{r}>=250,"Medium","Low"))',
    )
    # Number formats
    for c in (3, 4, 5, 8, 9, 10, 12):
        ws_county.cell(row=r, column=c).number_format = "#,##0"
    ws_county.cell(row=r, column=6).number_format = "0.0%"
    ws_county.cell(row=r, column=7).number_format = "0.0"
    ws_county.cell(row=r, column=11).number_format = "0.0%"
    ws_county.cell(row=r, column=13).number_format = "#,##0.0"

style_sheet(ws_county)
ws_county.column_dimensions["N"].width = 24
ws_county.column_dimensions["O"].width = 13

# Conditional formatting: Color scale on % Poor (F) and Exposure Index (M)
ws_county.conditional_formatting.add(
    f"F2:F{ws_county.max_row}",
    ColorScaleRule(start_type="min", start_color="63BE7B", mid_type="percentile", mid_value=50, mid_color="FFEB84", end_type="max", end_color="F8696B"),
)
ws_county.conditional_formatting.add(
    f"M2:M{ws_county.max_row}",
    ColorScaleRule(start_type="min", start_color="DCFCE7", mid_type="percentile", mid_value=50, mid_color="FEF08A", end_type="max", end_color="FCA5A5"),
)
# Highlight "High" / "Medium" / "Low" risk_tier (O)
ws_county.conditional_formatting.add(
    f"O2:O{ws_county.max_row}",
    CellIsRule(operator="equal", formula=['"High"'], fill=PatternFill("solid", fgColor="FECACA"), font=Font(color="991B1B", bold=True)),
)
ws_county.conditional_formatting.add(
    f"O2:O{ws_county.max_row}",
    CellIsRule(operator="equal", formula=['"Medium"'], fill=PatternFill("solid", fgColor="FEF08A"), font=Font(color="854D0E", bold=True)),
)
ws_county.conditional_formatting.add(
    f"O2:O{ws_county.max_row}",
    CellIsRule(operator="equal", formula=['"Low"'], fill=PatternFill("solid", fgColor="DCFCE7"), font=Font(color="166534", bold=True)),
)

# ---------------------------------------------------------
# Tab 3: Municipality_Risk
# ---------------------------------------------------------
muni_df = pd.read_csv(PROC_DIR / "04_municipality_risk.csv")
muni_df["pct_poor"] = muni_df["pct_poor"] / 100.0
ws_muni = wb.create_sheet("Municipality_Risk")
write_df(ws_muni, muni_df)
for r in range(2, ws_muni.max_row + 1):
    ws_muni.cell(row=r, column=6).number_format = "0.0%"
    ws_muni.cell(row=r, column=8).number_format = "#,##0"
    ws_muni.cell(row=r, column=10).number_format = "#,##0.0"
style_sheet(ws_muni)

# ---------------------------------------------------------
# Tab 4: Owner_by_Region (for PivotTable + Slicer)
# ---------------------------------------------------------
owner_df = pd.read_csv(PROC_DIR / "02_owner_region_summary.csv")
owner_df["pct_poor"] = owner_df["pct_poor"] / 100.0
ws_owner = wb.create_sheet("Owner_by_Region")
write_df(ws_owner, owner_df)
for r in range(2, ws_owner.max_row + 1):
    ws_owner.cell(row=r, column=3).number_format = "#,##0"
    ws_owner.cell(row=r, column=4).number_format = "#,##0"
    ws_owner.cell(row=r, column=5).number_format = "0.0%"
style_sheet(ws_owner)

# ---------------------------------------------------------
# Tab 5: Region_Lookup (official NYSDOT Regions 1–11)
# ---------------------------------------------------------
reg_df = pd.DataFrame(REGIONS, columns=["region", "region_name", "headquarters"])
ws_reg = wb.create_sheet("Region_Lookup")
write_df(ws_reg, reg_df)
style_sheet(ws_reg)

# ---------------------------------------------------------
# Tab 6: Data_Quality_Audit (duplicate BINs)
# ---------------------------------------------------------
dup_df = pd.read_csv(PROC_DIR / "01_duplicate_bins.csv")
ws_dup = wb.create_sheet("Data_Quality_Audit")
write_df(ws_dup, dup_df)
style_sheet(ws_dup)

wb.save(OUT_PATH)
print(f"Created {OUT_PATH} with {len(wb.sheetnames)} tabs: {wb.sheetnames}")