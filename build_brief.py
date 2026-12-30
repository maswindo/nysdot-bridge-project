from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)

# --- Customize these 3 lines with your details ---
AUTHOR_NAME = "Mason Hotaling"
GITHUB_URL = "github.com/maswindo/nysdot-bridge-project"
MEMO_DATE = "December 30, 2026"
# -------------------------------------------------

OUT_PATH = Path("docs/executive_brief.pdf")
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#1B365D")
SLATE = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")
ACCENT_RED = colors.HexColor("#991B1B")

doc = SimpleDocTemplate(
    str(OUT_PATH),
    pagesize=letter,
    leftMargin=0.55 * inch,
    rightMargin=0.55 * inch,
    topMargin=0.45 * inch,
    bottomMargin=0.45 * inch,
)

styles = getSampleStyleSheet()
title_style = ParagraphStyle(
    "Title", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=16, leading=19, textColor=colors.white
)
subtitle_style = ParagraphStyle(
    "Subtitle", parent=styles["Normal"], fontName="Helvetica",
    fontSize=8.5, leading=11, textColor=colors.HexColor("#E2E8F0")
)
h2_style = ParagraphStyle(
    "H2", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=10.5, leading=13, textColor=NAVY, spaceBefore=9, spaceAfter=4
)
body_style = ParagraphStyle(
    "Body", parent=styles["Normal"], fontName="Helvetica",
    fontSize=8.8, leading=12.2, textColor=colors.HexColor("#1E293B")
)
bullet_style = ParagraphStyle(
    "Bullet", parent=body_style, leftIndent=12, firstLineIndent=-8, spaceAfter=3
)
small_style = ParagraphStyle(
    "Small", parent=styles["Normal"], fontName="Helvetica",
    fontSize=7.4, leading=9.5, textColor=SLATE
)
kpi_num = ParagraphStyle(
    "KpiNum", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=14, leading=16, textColor=NAVY, alignment=1
)
kpi_lbl = ParagraphStyle(
    "KpiLbl", parent=styles["Normal"], fontName="Helvetica",
    fontSize=7.2, leading=9, textColor=SLATE, alignment=1
)

story = []

# Header banner
banner = Table(
    [[
        Paragraph("EXECUTIVE BRIEF  |  NYSDOT BRIDGE RISK & TRAFFIC EXPOSURE", title_style),
    ], [
        Paragraph(f"Portfolio Analysis &amp; Operational Recommendations  •  Data: Open Data NY (Oct 2026 &amp; Feb 2020)  •  {GITHUB_URL}", subtitle_style),
    ]],
    colWidths=[7.4 * inch],
)
banner.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), NAVY),
    ("LEFTPADDING", (0, 0), (-1, -1), 12),
    ("RIGHTPADDING", (0, 0), (-1, -1), 12),
    ("TOPPADDING", (0, 0), (-1, 0), 10),
    ("BOTTOMPADDING", (0, 1), (-1, 1), 9),
    ("TOPPADDING", (0, 1), (-1, 1), 2),
]))
story.append(banner)
story.append(Spacer(1, 7))

# Memo block
memo_data = [
    [Paragraph("<b>TO:</b>", body_style), Paragraph("Director, Office of Structures &amp; Highway Data Services (Hypothetical Unit Brief)", body_style),
     Paragraph("<b>DATE:</b>", body_style), Paragraph(MEMO_DATE, body_style)],
    [Paragraph("<b>FROM:</b>", body_style), Paragraph(AUTHOR_NAME, body_style),
     Paragraph("<b>SUBJECT:</b>", body_style), Paragraph("Prioritizing High-Exposure Poor-Condition Bridges", body_style)],
]
memo_tbl = Table(memo_data, colWidths=[0.55 * inch, 3.6 * inch, 0.7 * inch, 2.55 * inch])
memo_tbl.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
]))
story.append(memo_tbl)
story.append(Spacer(1, 8))

# KPI Strip
kpis = [
    [Paragraph("17,689", kpi_num), Paragraph("1,791 (10.1%)", kpi_num), Paragraph("54.1%", kpi_num), Paragraph("87.4%", kpi_num)],
    [Paragraph("Total NYS Bridges Analyzed", kpi_lbl), Paragraph("Rated Poor (FHWA Criteria)", kpi_lbl), Paragraph("Poor Bridges Locally Owned (969)", kpi_lbl), Paragraph("Municipality Join Match Rate", kpi_lbl)],
]
kpi_tbl = Table(kpis, colWidths=[1.85 * inch] * 4)
kpi_tbl.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), colors.white),
    ("BOX", (0, 0), (-1, -1), 0.75, NAVY),
    ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
    ("TOPPADDING", (0, 0), (-1, 0), 7),
    ("BOTTOMPADDING", (0, 1), (-1, 1), 6),
    ("LINEBELOW", (0, 0), (-1, 0), 0, colors.white),
]))
story.append(kpi_tbl)

# Purpose
story.append(Paragraph("Purpose", h2_style))
story.append(Paragraph(
    "This brief integrates <b>17,689 NYSDOT Bridge Condition records</b> (updated Oct 2026) with <b>603,210 Annual Average Daily Traffic (AADT) records</b> "
    "(2010–2019; 143,220 flagged on bridge segments) to identify where poor-condition structures intersect with the heaviest daily traffic exposure. "
    "Bridges were scored by a <i>Daily Risk Exposure Index</i> (Poor Bridges × Avg Bridge-Segment AADT ÷ 1,000) to support inspection scheduling and capital outreach.",
    body_style,
))

# Key Findings
story.append(Paragraph("Key Findings", h2_style))
findings = [
    "• <b>Local bridges account for over half of New York's poor-condition backlog:</b> Locally owned bridges (County, Town, City, Village) represent "
    "<b>969 of 1,791 poor bridges (54.1%)</b> and post an <b>11.2% poor rate</b> (969 / 8,655), compared with <b>8.6%</b> for State-owned bridges (670 / 7,787). "
    "Authority bridges sit at 11.1% (120 / 1,084) and Other/Railroad/Private bridges at 19.6% (32 / 163).",
    "• <b>Exposure concentrates in Hudson Valley, NYC, and Western/Central NY hubs:</b> Westchester (Index <b>1,654.7</b>), Queens (<b>1,622.7</b>), and Monroe "
    "(<b>1,509.7</b>; highest raw poor count in top 10 at <b>104</b>) lead statewide exposure. NYC boroughs face the oldest critical structures—Manhattan (<b>80.6 yrs</b>), "
    "Bronx (<b>79.4 yrs</b>), and Kings/Brooklyn (<b>73.2 yrs</b>)—each carrying ~30,700–32,300 vehicles/day on bridge segments.",
    "• <b>Pre-pandemic traffic trend shows steady pressure:</b> Across a balanced panel of <b>83 continuously counted bridge stations</b> (2010–2019, ≥8 yrs observed), "
    "mean bridge-segment AADT rose <b>+157.8 vehicles/day per year</b> (2018–2019 holdout MAPE: <b>10.51%</b>).",
]
for f in findings:
    story.append(Paragraph(f, bullet_style))

# Top 5 Table
story.append(Paragraph("Top 5 Counties by Daily Risk Exposure Index", h2_style))
t_data = [
    ["Rank", "Region", "County", "Total\nBridges", "Poor\nBridges", "% Poor", "Local\nPoor", "Avg Age\n(yrs)", "Avg Bridge\nAADT", "Exposure\nIndex"],
    ["1", "8 — Hudson Valley", "Westchester", "779", "96", "12.3%", "29", "64.5", "17,236", "1,654.7"],
    ["2", "11 — NYC", "Queens", "512", "52", "10.2%", "23", "59.9", "31,206", "1,622.7"],
    ["3", "4 — Genesee Valley", "Monroe", "620", "104", "16.8%", "12", "50.4", "14,517", "1,509.7"],
    ["4", "5 — Western NY", "Erie", "911", "77", "8.5%", "32", "52.2", "14,059", "1,082.5"],
    ["5", "11 — NYC", "Kings (Brooklyn)", "241", "34", "14.1%", "18", "73.2", "30,736", "1,045.0"],
]
col_w = [0.4 * inch, 1.3 * inch, 1.05 * inch, 0.62 * inch, 0.6 * inch, 0.58 * inch, 0.55 * inch, 0.62 * inch, 0.85 * inch, 0.83 * inch]
top_tbl = Table(t_data, colWidths=col_w, repeatRows=1)
top_tbl.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 7.8),
    ("ALIGN", (0, 0), (-1, 0), "CENTER"),
    ("ALIGN", (3, 1), (-1, -1), "RIGHT"),
    ("ALIGN", (0, 1), (0, -1), "CENTER"),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
    ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
    ("FONTNAME", (-1, 1), (-1, -1), "Helvetica-Bold"),
    ("TEXTCOLOR", (-1, 1), (-1, -1), ACCENT_RED),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
]))
story.append(top_tbl)

# Recommended Actions
story.append(Paragraph("Recommended Operational Actions", h2_style))
recs = [
    "<b>1. Target municipal technical assistance &amp; capital outreach to local-owned hotspots:</b> Prioritize funding coordination and grant-readiness outreach "
    "in counties pairing high exposure with high local-poor counts (e.g., <b>Erie: 32</b>, <b>Orange: 31</b>, <b>Westchester: 29</b>, <b>Queens: 23</b>).",
    "<b>2. Layer traffic exposure into inspection &amp; rehabilitation sequencing:</b> Flag corridors where high AADT coincides with elevated age (NYC boroughs averaging "
    "<b>73–81 yrs</b>) and Monroe's <b>104 poor structures</b> for risk-weighted inspection review rather than raw condition score alone.",
    "<b>3. Resolve the conflicting duplicate BIN record immediately:</b> Audit <b>BIN 5009929</b> (Oneida County, Whitesboro, NYS Thruway Authority, built 1954), "
    "which appears twice in the October 2026 extract with conflicting <i>poor_status</i> flags (<b>N</b> and <b>Y</b>), plus duplicate entries for BINs 1020079 and 5516342.",
]
for r in recs:
    story.append(Paragraph(r, bullet_style))

# Data Quality & Limitations
story.append(Paragraph("Data Quality, Methodology &amp; Limitations", h2_style))
caveats = [
    "• <b>ETL &amp; schema cleaning completed:</b> Resolved comma-formatted strings in the AADT <i>count</i> field (preventing truncation errors such as '81,839' → 81) "
    "and stripped <i>(City)/(Town)/(Village)</i> suffixes from Bridge Conditions to lift municipality join coverage from <b>0.0% to 87.4% (1,115 / 1,276)</b>. "
    "Pre-aggregated CTEs eliminated unindexed cross-table scans.",
    "• <b>Key limitations:</b> Underlying AADT data ends in <b>2019</b> (Feb 2020 vintage), so traffic figures reflect <i>pre-pandemic baseline exposure</i>. "
    "Because AADT lacks a direct <i>BIN</i> foreign key, joins occur at the County + Municipality grain, and the balanced trend panel covers <b>83 stations/year</b>. "
    "Future iterations should incorporate post-2020 traffic counts and a GIS spatial join linking traffic stations directly to bridge coordinates.",
]
for c in caveats:
    story.append(Paragraph(c, bullet_style))

story.append(Spacer(1, 8))
story.append(HRFlowable(width="100%", thickness=0.6, color=BORDER))
story.append(Spacer(1, 3))
story.append(Paragraph(
    "Reproducible SQLite pipeline, SQL scripts, Excel Risk Scorecard (XLOOKUP &amp; PivotTables), and visualizations available in the linked GitHub repository.",
    small_style,
))

doc.build(story)
print(f"Saved 1-page Executive Brief to {OUT_PATH}")