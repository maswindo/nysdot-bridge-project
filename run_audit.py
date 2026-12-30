import sqlite3
from pathlib import Path
import pandas as pd

sql_text = Path("sql/01_audit.sql").read_text(encoding="utf-8")
statements = [s.strip() for s in sql_text.split(";") if s.strip()]

with sqlite3.connect("data/nysdot.db") as conn:
    for i, stmt in enumerate(statements, start=1):
        print(f"\n--- Query {i} ---")
        df = pd.read_sql_query(stmt, conn)
        print(df.to_string(index=False))