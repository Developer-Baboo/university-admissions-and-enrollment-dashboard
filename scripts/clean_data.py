"""Clean raw extracts with pandas and write analysis-ready tables + a cleaning log."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

PROVINCE_MAP = {"sindh": "Sindh", "sind": "Sindh", "punjab": "Punjab", "punja": "Punjab",
                "balochistan": "Balochistan", "balochista": "Balochistan",
                "khyber pakhtunkhwa": "Khyber Pakhtunkhwa", "khyber pakhtunkhw": "Khyber Pakhtunkhwa",
                "islamabad": "Islamabad", "islamaba": "Islamabad", "other": "Other", "othe": "Other"}

log = []
def note(step, n, detail=""):
    log.append({"step": step, "rows_affected": int(n), "detail": detail})


def main():
    programs = pd.read_csv(RAW / "programs_raw.csv")
    df = pd.read_csv(RAW / "applications_raw.csv", parse_dates=["application_date"])
    note("raw rows loaded", len(df))

    # 1. duplicates
    before = len(df)
    df = df.drop_duplicates(subset="application_id", keep="first")
    note("duplicate application_id removed", before - len(df))

    # 2. standardise text
    before_prov = df["province"].copy()
    df["province"] = df["province"].str.strip().str.lower().map(PROVINCE_MAP)
    note("province values standardised", (before_prov != df["province"]).sum(), "trim + case + typo map")
    before_g = df["gender"].copy()
    df["gender"] = df["gender"].str.strip().str.title().replace({"M": "Male", "F": "Female"})
    note("gender values standardised", (before_g != df["gender"]).sum(), "'M' -> 'Male'")

    # 3. nulls: reported, NOT imputed (scores are evidence, not fillers)
    note("null test_score kept as NULL", df["test_score"].isna().sum(), "not imputed")
    note("null prior_percentage kept as NULL", df["prior_percentage"].isna().sum(), "not imputed")

    # 4. logic validation: enrolled must imply accepted, accepted must imply offered
    bad = df[((df.enrolled == 1) & (df.offer_accepted == 0)) |
             ((df.offer_accepted == 1) & (df.offer_made == 0))]
    bad.to_csv(CLEAN / "quarantined_anomalies.csv", index=False)
    df = df.drop(bad.index)
    note("logic anomalies quarantined", len(bad), "enrolled without accepted offer; see quarantined_anomalies.csv")

    # 5. calendar dimension
    cal = pd.DataFrame({"date": pd.date_range("2020-01-01", "2026-12-31")})
    cal["year"], cal["month_num"] = cal.date.dt.year, cal.date.dt.month
    cal["month_name"], cal["quarter"] = cal.date.dt.strftime("%b"), "Q" + cal.date.dt.quarter.astype(str)

    programs.to_csv(CLEAN / "dim_program.csv", index=False)
    cal.to_csv(CLEAN / "dim_calendar.csv", index=False)
    df.sort_values("application_id").to_csv(CLEAN / "fact_applications.csv", index=False)
    note("clean rows written", len(df))
    pd.DataFrame(log).to_csv(CLEAN / "cleaning_log.csv", index=False)
    print(pd.DataFrame(log).to_string(index=False))


if __name__ == "__main__":
    main()
