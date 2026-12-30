# NYSDOT Bridge Conditions & Traffic Exposure Analysis

**[Live Tableau Dashboard](<https://public.tableau.com/views/NYSDOTBridgeRiskTrafficExposure/NYSDOTBridgeConditionsTrafficExposureOct2026AADT20102019?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link>)** • **[1-Page Executive Brief (PDF)](docs/executive_brief.pdf)** • **[Excel Risk Scorecard (.xlsx)](excel/nysdot_risk_summary.xlsx)**

An end-to-end **SQL, Python, Excel, and Tableau** portfolio project analyzing New York State bridge conditions alongside historical traffic exposure using public datasets from [Open Data NY](https://data.ny.gov/).

> **Goal:** Identify where structurally poor bridges intersect with high daily traffic exposure—helping prioritize inspections, capital maintenance, and local-bridge outreach.

---

## Datasets & Scoping

| Dataset | Source | Records Loaded | Data Vintage |
|---|---|---|---|
| **Bridge Conditions, NYS DOT** (`wpyb-cjy8`) | Open Data NY | **17,689 rows** (11 cols) | Updated Oct 5, 2026 |
| **Annual Average Daily Traffic (AADT)** (`6amx-2pbv`) | Open Data NY | **603,210 rows** (17 cols, scoped to **2010–2019**; 143,220 flagged `bridge = 'Y'`) | Data last updated Feb 4, 2020 |

*Scoping note:* The raw AADT export begins in 1977 (2.59M rows). It was scoped to **2010–2019** to focus on recent corridor exposure and optimize local ingestion performance.

---

## Data Quality Issues Caught & Fixed

This project explicitly preserves and documents real-world messy state-data challenges encountered during ETL and SQL modeling:

1. **Comma-formatted numbers stored as text (`count` column):**
   AADT values like `'81,839'` and `'140,871'` caused SQLite's `CAST([count] AS REAL)` to truncate at the comma (reading `81` instead of `81,839`) and sort alphabetically (`MAX = '999'`).
   **Fix:** Normalized with `CAST(REPLACE([count], ',', '') AS REAL)`.
2. **Municipality naming mismatch (`0.0%` → `87.4%` join match rate):**
   Bridge Conditions appends suffixes such as `(City)`, `(Town)`, and `(Village)` (e.g., `Herkimer (Village)`), while AADT omits them (`Herkimer`).
   **Fix:** Stripped parenthetical suffixes and normalized case/whitespace before joining, improving the municipality match rate from **0 / 1,459 (0.0%)** to **1,115 / 1,276 (87.4%)**.
3. **Query optimization (eliminating a cross-table nested loop):**
   Running `UPPER(TRIM(...))` directly inside a row-level join between 17.7K and 603K rows bypassed indexes and stalled execution.
   **Fix:** Pre-aggregated both tables inside CTEs prior to joining, reducing runtime to under 2 seconds.
4. **Duplicate Bridge Identification Numbers (`BIN`):**
   Found **3 duplicate `BIN`s** (17,689 rows vs. 17,686 unique IDs), including **`BIN 5009929`** (Oneida County, Whitesboro, NYS Thruway Authority, built 1954), which appears twice with **conflicting `poor_status` values (`N` and `Y`)**. Saved for audit in `data/processed/01_duplicate_bins.csv`.
5. **Temporal gap & station-mix bias:**
   Because underlying AADT data stops in 2019, traffic figures represent *pre-pandemic baseline exposure*. Naive county averages also exhibit station-mix shifts across years (e.g., Queens dropping from 31,016 in 2010 to 12,074 in 2019), so trend charts use a **balanced station panel** (stations counted in ≥8 of 10 years).

---

## Key Findings

- **1,791 of 17,689 bridges (`10.1%`)** are rated in **Poor** condition under FHWA criteria.
- **Top 5 Counties by Daily Risk Exposure Index** (`poor_bridges × avg_bridge_segment_AADT / 1,000`):

| Rank | Region | County | Total Bridges | Poor Bridges | % Poor | Avg Age (yrs) | Avg Bridge-Seg AADT | Exposure Index |
|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 8 | Westchester | 779 | 96 | 12.3% | 64.5 | 17,236 | **1,654.7** |
| 2 | 11 | Queens | 512 | 52 | 10.2% | 59.9 | 31,206 | **1,622.7** |
| 3 | 4 | Monroe | 620 | 104 | 16.8% | 50.4 | 14,517 | **1,509.7** |
| 4 | 5 | Erie | 911 | 77 | 8.5% | 52.2 | 14,059 | **1,082.5** |
| 5 | 11 | Kings (Brooklyn) | 241 | 34 | 14.1% | 73.2 | 30,736 | **1,045.0** |

---

## Visualizations

[docs/figures/01_top10_county_risk.png]
[docs/figures/02_poor_rate_by_owner.png]
[docs/figures/03_bridge_age_cohort.png]
[docs/figures/04_aadt_trend_and_forecast.png]

---

## Repository Structure

```text
nysdot-bridge-project/
├── load_to_sql.py            # Chunked Python ETL loader -> SQLite + indexes
├── export_summaries.py       # Runs SQL analysis & exports clean CSVs
├── generate_charts.py        # Builds EDA charts & balanced-panel forecast
├── sql/
│   ├── 01_audit.sql          # Initial data profiling queries
│   └── 02_analysis.sql       # Cleaning, CTEs, joins, window-function rankings
├── data/
│   ├── raw/                  # Raw CSVs (gitignored)
│   └── processed/            # Clean summary CSVs for Excel & Tableau
├── docs/
│   ├── figures/              # Generated PNG charts
│   └── executive_brief.pdf   # (Coming next) 1-page director memo
└── excel/                    # (Coming next) XLOOKUP & PivotTable scorecard