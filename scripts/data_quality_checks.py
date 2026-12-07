"""Run data-quality checks and write data/clean/dq_report.csv.

Reads from MySQL when MYSQL_USER is set, otherwise from the clean CSVs.
"""
import os
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
PROVINCES = ["Sindh", "Punjab", "Balochistan", "Khyber Pakhtunkhwa", "Islamabad", "Other"]


def load():
    if os.getenv("MYSQL_USER"):
        from sqlalchemy import create_engine
        e = create_engine("mysql+pymysql://{}:{}@{}:{}/admissions_dw".format(
            os.getenv("MYSQL_USER"), os.getenv("MYSQL_PASSWORD", ""),
            os.getenv("MYSQL_HOST", "localhost"), os.getenv("MYSQL_PORT", "3306")))
        return (pd.read_sql("select * from fact_applications", e),
                pd.read_sql("select * from dim_program", e), "MySQL")
    return (pd.read_csv(CLEAN / "fact_applications.csv"),
            pd.read_csv(CLEAN / "dim_program.csv"), "CSV")


def main():
    fact, prog, source = load()
    key_cols = ["program_id", "admission_year", "offer_made", "offer_accepted", "enrolled"]
    seats = (fact.groupby(["admission_year", "program_id"]).enrolled.sum().reset_index()
             .merge(prog, on="program_id"))
    funnel_bad = (fact.enrolled > fact.offer_accepted) | (fact.offer_accepted > fact.offer_made)

    checks = [  # (name, value, passed)
        ("row count > 0", len(fact), len(fact) > 0),
        ("duplicate application_id", int(fact.application_id.duplicated().sum()),
         not fact.application_id.duplicated().any()),
        ("nulls in key / flag columns", int(fact[key_cols].isna().sum().sum()),
         fact[key_cols].isna().sum().sum() == 0),
        ("orphan program_id (no dim_program match)", int((~fact.program_id.isin(prog.program_id)).sum()),
         fact.program_id.isin(prog.program_id).all()),
        ("funnel logic violated (enrolled > accepted > offered)", int(funnel_bad.sum()), not funnel_bad.any()),
        ("test_score outside 0-100", int((~fact.test_score.dropna().between(0, 100)).sum()),
         fact.test_score.dropna().between(0, 100).all()),
        ("null test_score (% of rows, threshold 2%)", round(100 * fact.test_score.isna().mean(), 2),
         fact.test_score.isna().mean() < 0.02),
        ("unexpected province values", int((~fact.province.dropna().isin(PROVINCES)).sum()),
         fact.province.dropna().isin(PROVINCES).all()),
        ("program-years where enrolled > seats", int((seats.enrolled > seats.seats).sum()),
         not (seats.enrolled > seats.seats).any()),
    ]
    rep = pd.DataFrame([{"check": c, "value": v, "status": "PASS" if ok else "FAIL"} for c, v, ok in checks])
    rep.insert(0, "source", source)
    rep.to_csv(CLEAN / "dq_report.csv", index=False)
    print(rep.to_string(index=False))


if __name__ == "__main__":
    main()
