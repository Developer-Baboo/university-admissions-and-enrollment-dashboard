"""Create schema + views in MySQL and load the clean CSVs.

Set connection details with environment variables:
  MYSQL_USER, MYSQL_PASSWORD, MYSQL_HOST (default localhost), MYSQL_PORT (default 3306)
"""
import os
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
URL = "mysql+pymysql://{u}:{p}@{h}:{port}/".format(
    u=os.getenv("MYSQL_USER", "root"), p=os.getenv("MYSQL_PASSWORD", ""),
    h=os.getenv("MYSQL_HOST", "localhost"), port=os.getenv("MYSQL_PORT", "3306"))


def run_sql_file(conn, path):
    for stmt in path.read_text().split(";"):
        if stmt.strip():
            conn.execute(text(stmt))


def main():
    engine = create_engine(URL)
    with engine.begin() as conn:
        run_sql_file(conn, ROOT / "sql" / "01_schema.sql")
    engine = create_engine(URL + "admissions_dw")
    for table in ["dim_program", "dim_calendar", "fact_applications"]:
        df = pd.read_csv(ROOT / "data" / "clean" / f"{table}.csv")
        df.to_sql(table, engine, if_exists="append", index=False, chunksize=2000)
        print(f"loaded {table}: {len(df):,} rows")
    with engine.begin() as conn:
        run_sql_file(conn, ROOT / "sql" / "02_views.sql")
    print("views created")


if __name__ == "__main__":
    main()
