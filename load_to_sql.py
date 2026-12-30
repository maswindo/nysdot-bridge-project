import re
import sqlite3
from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
DB_PATH = Path("data/nysdot.db")


def clean_col(col: str) -> str:
    col = col.strip().lower()
    col = re.sub(r"[^a-z0-9]+", "_", col)
    return col.strip("_")


def find_csv(keyword: str) -> Path:
    matches = [p for p in RAW_DIR.glob("*.csv") if keyword.lower() in p.name.lower()]
    if not matches:
        raise FileNotFoundError(
            f"Could not find a CSV containing '{keyword}' in {RAW_DIR.resolve()}"
        )
    return matches[0]


def load_csv_to_sqlite(csv_path: Path, table_name: str, conn: sqlite3.Connection, chunksize: int = 50_000) -> int:
    print(f"\nLoading {csv_path.name} -> table '{table_name}'...")
    total_rows = 0
    first_chunk = True

    for chunk in pd.read_csv(csv_path, chunksize=chunksize, low_memory=False):
        chunk.columns = [clean_col(c) for c in chunk.columns]

        # Clean whitespace on text columns
        for col in chunk.select_dtypes(include="object").columns:
            chunk[col] = chunk[col].astype("string").str.strip()

        chunk.to_sql(
            table_name,
            conn,
            if_exists="replace" if first_chunk else "append",
            index=False,
        )
        total_rows += len(chunk)
        if first_chunk:
            print(f"  Columns ({len(chunk.columns)}): {list(chunk.columns)}")
            first_chunk = False
        print(f"  Loaded {total_rows:,} rows...", end="\r")

    print(f"\n  Done! Total rows in '{table_name}': {total_rows:,}")
    return total_rows


def main():
    bridges_csv = find_csv("bridge")
    aadt_csv = find_csv("aadt")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        load_csv_to_sqlite(bridges_csv, "bridges_raw", conn)
        load_csv_to_sqlite(aadt_csv, "aadt_raw", conn)

        print("\nCreating indexes for faster SQL joins...")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_bridges_geo ON bridges_raw (county, municipality);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_aadt_geo ON aadt_raw (county, municipality);")
        if "year" in [r[1] for r in conn.execute("PRAGMA table_info(aadt_raw);")]:
            conn.execute("CREATE INDEX IF NOT EXISTS idx_aadt_year ON aadt_raw (year);")
        conn.commit()

    print(f"\nAll set! Database saved to {DB_PATH}")


if __name__ == "__main__":
    main()