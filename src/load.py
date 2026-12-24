from pathlib import Path
import duckdb

Path("data/clean").mkdir(parents=True, exist_ok=True)
con = duckdb.connect("data/clean/zippto.duckdb")

for f in Path("data/raw").glob("*.csv"):
    con.execute(f"""
        CREATE OR REPLACE TABLE raw_{f.stem} AS
        SELECT * FROM read_csv('{f.as_posix()}', header=true, all_varchar=true)
    """)
    rows = con.execute(f"SELECT COUNT(*) FROM raw_{f.stem}").fetchone()[0]
    print(f"raw_{f.stem}: {rows:,} rows")

con.close()
