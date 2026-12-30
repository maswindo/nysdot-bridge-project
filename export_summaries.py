import sqlite3
from pathlib import Path
import pandas as pd

OUT_DIR = Path("data/processed")
OUT_DIR.mkdir(parents=True, exist_ok=True)

sql_text = Path("sql/02_analysis.sql").read_text(encoding="utf-8")
queries = [q.strip() for q in sql_text.split(";") if q.strip()]

outputs = [
    "01_duplicate_bins.csv",
    "02_owner_region_summary.csv",
    "03_county_summary.csv",
    "04_municipality_risk.csv",
    "05_annual_traffic_trend.csv",
]

with sqlite3.connect("data/nysdot.db") as conn:
    for q, filename in zip(queries, outputs):
        df = pd.read_sql_query(q, conn)
        path = OUT_DIR / filename
        df.to_csv(path, index=False)
        print(f"Saved {path} ({len(df):,} rows)")

print("\n--- Top 10 Counties by Risk Exposure Index ---")
county_df = pd.read_csv(OUT_DIR / "03_county_summary.csv")
print(county_df.head(10).to_string(index=False))

print("\n--- Duplicate BINs Found ---")
dup_df = pd.read_csv(OUT_DIR / "01_duplicate_bins.csv")
print(dup_df.to_string(index=False))

muni_df = pd.read_csv(OUT_DIR / "04_municipality_risk.csv")
matched = (muni_df["bridge_stations"] > 0).sum()
print(f"\nMunicipality join match rate: {matched:,} / {len(muni_df):,} ({100*matched/len(muni_df):.1f}%)")