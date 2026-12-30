import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

FIG_DIR = Path("docs/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)
PROC_DIR = Path("data/processed")
DB_PATH = Path("data/nysdot.db")

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 150

# Load processed summaries
county_df = pd.read_csv(PROC_DIR / "03_county_summary.csv")
owner_df = pd.read_csv(PROC_DIR / "02_owner_region_summary.csv")

# ---------------------------------------------------------
# Chart 1: Top 10 Counties by Risk Exposure Index
# ---------------------------------------------------------
top10 = county_df.head(10).sort_values("daily_risk_exposure_idx", ascending=True)
fig, ax = plt.subplots(figsize=(9, 5.5))
norm = plt.Normalize(top10["pct_poor"].min(), top10["pct_poor"].max())
colors = plt.cm.YlOrRd(norm(top10["pct_poor"]))
bars = ax.barh(top10["county"], top10["daily_risk_exposure_idx"], color=colors, edgecolor="#333333", linewidth=0.5)

for bar, (_, row) in zip(bars, top10.iterrows()):
    ax.text(
        bar.get_width() + 25,
        bar.get_y() + bar.get_height() / 2,
        f"{row['daily_risk_exposure_idx']:,.1f}  ({int(row['poor_bridges'])} poor | {row['pct_poor']:.1f}%)",
        va="center",
        fontsize=8.5,
        color="#222222",
    )

ax.set_xlim(0, top10["daily_risk_exposure_idx"].max() * 1.38)
ax.set_title("Top 10 NYS Counties by Bridge Risk Exposure Index\n(Poor Bridges × Avg Bridge-Segment AADT / 1,000)", fontweight="bold", pad=12)
ax.set_xlabel("Daily Risk Exposure Index (thousands of poor-bridge vehicle crossings)")
ax.set_ylabel("")
sm = plt.cm.ScalarMappable(cmap="YlOrRd", norm=norm)
sm.set_array([])
fig.colorbar(sm, ax=ax, label="% of Bridges Rated Poor", pad=0.02)
plt.tight_layout()
fig.savefig(FIG_DIR / "01_top10_county_risk.png")
plt.close(fig)

# ---------------------------------------------------------
# Chart 2: Poor-Bridge % by Owner Group (Statewide Summary)
# ---------------------------------------------------------
owner_tot = (
    owner_df.groupby("owner_group", as_index=False)[["total_bridges", "poor_bridges"]]
    .sum()
)
owner_tot["pct_poor"] = 100.0 * owner_tot["poor_bridges"] / owner_tot["total_bridges"]
owner_tot = owner_tot.sort_values("pct_poor", ascending=False)

fig, ax = plt.subplots(figsize=(8, 4.8))
palette = ["#b2182b", "#ef8a62", "#4393c3", "#2166ac"]
bars = ax.bar(owner_tot["owner_group"], owner_tot["pct_poor"], color=palette[: len(owner_tot)], edgecolor="#333333", linewidth=0.5)
for bar, (_, row) in zip(bars, owner_tot.iterrows()):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.35,
        f"{row['pct_poor']:.1f}%\n({int(row['poor_bridges']):,} / {int(row['total_bridges']):,})",
        ha="center",
        va="bottom",
        fontsize=9,
    )
ax.set_ylim(0, owner_tot["pct_poor"].max() * 1.28)
ax.set_title("NYS Poor-Condition Bridge Rate by Ownership Group", fontweight="bold", pad=12)
ax.set_ylabel("% of Bridges Rated Poor")
ax.set_xlabel("Ownership Group")
plt.tight_layout()
fig.savefig(FIG_DIR / "02_poor_rate_by_owner.png")
plt.close(fig)

# ---------------------------------------------------------
# Chart 3: Poor-Bridge Rate by Construction Decade Cohort
# ---------------------------------------------------------
with sqlite3.connect(DB_PATH) as conn:
    cohort_df = pd.read_sql_query(
        """
        SELECT
            (year_built_or_replaced / 10) * 10 AS decade,
            COUNT(*) AS total_bridges,
            SUM(CASE WHEN UPPER(TRIM(poor_status)) = 'Y' THEN 1 ELSE 0 END) AS poor_bridges
        FROM bridges_raw
        WHERE year_built_or_replaced BETWEEN 1900 AND 2026
        GROUP BY 1
        ORDER BY 1
        """,
        conn,
    )

cohort_df["pct_poor"] = 100.0 * cohort_df["poor_bridges"] / cohort_df["total_bridges"]
cohort_df["decade_label"] = cohort_df["decade"].astype(int).astype(str) + "s"

fig, ax1 = plt.subplots(figsize=(9.5, 5))
ax1.bar(cohort_df["decade_label"], cohort_df["total_bridges"], color="#cbd5e1", label="Total Bridges")
ax1.set_ylabel("Total Bridges", color="#475569")
ax1.set_xlabel("Decade Built or Last Replaced")

ax2 = ax1.twinx()
ax2.plot(cohort_df["decade_label"], cohort_df["pct_poor"], color="#b2182b", marker="o", linewidth=2.2, label="% Rated Poor")
ax2.set_ylabel("% Rated Poor", color="#b2182b")
ax2.grid(False)

ax1.set_title("Bridge Age Cohort Analysis: Inventory Volume vs. % Rated Poor", fontweight="bold", pad=12)
ax1.tick_params(axis="x", rotation=30)
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
plt.tight_layout()
fig.savefig(FIG_DIR / "03_bridge_age_cohort.png")
plt.close(fig)

# ---------------------------------------------------------
# Chart 4: Balanced-Panel AADT Trend (2010-2019) + Baseline Projection
# ---------------------------------------------------------
with sqlite3.connect(DB_PATH) as conn:
    panel_df = pd.read_sql_query(
        """
        WITH clean AS (
            SELECT
                station_id,
                CAST(year AS INTEGER) AS year,
                CAST(REPLACE([count], ',', '') AS REAL) AS aadt_val
            FROM aadt_raw
            WHERE UPPER(TRIM(bridge)) = 'Y'
              AND CAST(REPLACE([count], ',', '') AS REAL) > 0
        ),
        balanced_stations AS (
            SELECT station_id
            FROM clean
            GROUP BY station_id
            HAVING COUNT(DISTINCT year) >= 8
        )
        SELECT
            c.year,
            COUNT(DISTINCT c.station_id) AS stations,
            AVG(c.aadt_val) AS mean_aadt,
            AVG(c.aadt_val) AS val
        FROM clean c
        INNER JOIN balanced_stations b ON c.station_id = b.station_id
        GROUP BY 1
        ORDER BY 1
        """,
        conn,
    )

# Simple linear trend fit on 2010-2017, check 2018-2019 holdout error
train = panel_df[panel_df["year"] <= 2017]
test = panel_df[panel_df["year"] >= 2018]
slope, intercept = np.polyfit(train["year"], train["mean_aadt"], 1)
test_pred = slope * test["year"] + intercept
mape = np.mean(np.abs((test["mean_aadt"] - test_pred) / test["mean_aadt"])) * 100

# Refit on full 2010-2019 for illustrative baseline projection 2020-2023
slope_full, intercept_full = np.polyfit(panel_df["year"], panel_df["mean_aadt"], 1)
future_years = np.array([2020, 2021, 2022, 2023])
future_pred = slope_full * future_years + intercept_full

fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(panel_df["year"], panel_df["mean_aadt"], marker="o", linewidth=2.2, color="#1d4ed8", label="Observed Balanced Panel (2010–2019)")
ax.plot(
    np.concatenate([[2019], future_years]),
    np.concatenate([[panel_df["mean_aadt"].iloc[-1]], future_pred]),
    linestyle="--",
    marker="s",
    color="#d97706",
    linewidth=2,
    label="Pre-Pandemic Linear Baseline (2020–2023)",
)
ax.axvspan(2019.5, 2023.3, color="#fef3c7", alpha=0.45, label="No post-2019 AADT in dataset")
ax.set_title(
    f"Bridge-Segment Mean AADT Trend — Balanced Station Panel\n(Stations counted in ≥8 yrs | 2018–19 Holdout MAPE: {mape:.2f}%)",
    fontweight="bold",
    pad=12,
)
ax.set_xlabel("Year")
ax.set_ylabel("Mean Annual Average Daily Traffic (Vehicles/Day)")
ax.set_xticks(range(2010, 2024))
ax.tick_params(axis="x", rotation=30)
ax.legend(loc="best", fontsize=8.5)
plt.tight_layout()
fig.savefig(FIG_DIR / "04_aadt_trend_and_forecast.png")
plt.close(fig)

print("Saved 4 charts to docs/figures/!")
print("\n--- Ownership Summary ---")
print(owner_tot.to_string(index=False))
print(f"\nBalanced-panel linear trend (2010-2019): {slope_full:+.1f} vehicles/day per year")
print(f"2018-2019 Holdout MAPE: {mape:.2f}%")
print(f"Balanced stations used: {int(panel_df['stations'].median()):,} stations/year")