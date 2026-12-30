import sqlite3
import pandas as pd

with sqlite3.connect("data/nysdot.db") as conn:
    print("--- AADT SAMPLE ---")
    print(pd.read_sql("SELECT year, county, municipality, road_name, bridge, [count] FROM aadt_raw LIMIT 8", conn).to_string(index=False))

    print("\n--- AADT COUNT STATS ---")
    print(pd.read_sql("SELECT MIN([count]) AS min_c, MAX([count]) AS max_c, AVG([count]) AS avg_c FROM aadt_raw", conn).to_string(index=False))

    print("\n--- AADT HIGHEST VALUES ---")
    print(pd.read_sql("SELECT year, county, municipality, road_name, [count] FROM aadt_raw ORDER BY [count] DESC LIMIT 5", conn).to_string(index=False))

    print("\n--- BRIDGE MUNI SAMPLE ---")
    print(pd.read_sql("SELECT DISTINCT county, municipality FROM bridges_raw WHERE municipality IS NOT NULL LIMIT 8", conn).to_string(index=False))