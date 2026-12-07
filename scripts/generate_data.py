"""Generate a synthetic university admissions dataset (2020-2026).

The raw output intentionally contains realistic data-quality problems
(duplicates, nulls, inconsistent text, logic errors) so that the cleaning
and validation steps have real work to do.
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

YEARS = range(2020, 2027)

# program_id, name, department, level, seats, popularity (applicants per seat)
PROGRAMS = [
    (1, "BS Computer Science", "Computer Science", "Undergraduate", 120, 5.5),
    (2, "BS Software Engineering", "Computer Science", "Undergraduate", 80, 4.5),
    (3, "BS Data Science", "Computer Science", "Undergraduate", 60, 5.0),
    (4, "BBA", "Business Administration", "Undergraduate", 160, 4.0),
    (5, "BS Accounting & Finance", "Business Administration", "Undergraduate", 100, 3.5),
    (6, "BS Economics", "Economics & Social Sciences", "Undergraduate", 70, 3.0),
    (7, "BS Social Sciences", "Economics & Social Sciences", "Undergraduate", 60, 2.5),
    (8, "MBA", "Business Administration", "Graduate", 90, 3.2),
    (9, "MS Computer Science", "Computer Science", "Graduate", 40, 3.0),
    (10, "MS Data Science", "Computer Science", "Graduate", 40, 3.8),
]
PROVINCES = ["Sindh", "Punjab", "Balochistan", "Khyber Pakhtunkhwa", "Islamabad", "Other"]
PROV_P = [0.62, 0.18, 0.08, 0.07, 0.03, 0.02]


def build():
    prog_df = pd.DataFrame(PROGRAMS, columns=["program_id", "program_name", "department",
                                              "degree_level", "seats", "popularity"])
    rows, app_id = [], 1
    for year in YEARS:
        growth = 1 + 0.07 * (year - 2020)
        if year == 2021:           # post-COVID dip
            growth *= 0.9
        for _, p in prog_df.iterrows():
            n = int(p.seats * p.popularity * growth * rng.normal(1, 0.05))
            test = np.clip(rng.normal(62, 14, n), 0, 100).round(1)
            prior = np.clip(rng.normal(72, 9, n), 40, 100).round(1)
            composite = 0.6 * test + 0.4 * prior
            order = np.argsort(-composite)
            n_offers = int(p.seats * 1.25)
            offered = np.zeros(n, dtype=int)
            offered[order[:n_offers]] = 1
            offered[composite < 55] = 0
            withdrawn = (rng.random(n) < 0.04) & (offered == 0)
            # higher-ranked candidates are more likely to accept
            rank_pct = np.argsort(order) / n
            accept_p = 0.80 - 0.4 * rank_pct
            accepted = ((rng.random(n) < accept_p) & (offered == 1)).astype(int)
            enrolled = ((rng.random(n) < 0.93) & (accepted == 1)).astype(int)
            dates = pd.to_datetime(f"{year}-03-01") + pd.to_timedelta(rng.integers(0, 120, n), "D")
            genders = rng.choice(["Male", "Female"], size=n, p=[0.55, 0.45])
            provs = rng.choice(PROVINCES, size=n, p=PROV_P)
            for i in range(n):
                if offered[i]:
                    status = "Enrolled" if enrolled[i] else ("Offer Accepted" if accepted[i] else "Offer Declined")
                else:
                    status = "Withdrawn" if withdrawn[i] else "Rejected"
                rows.append((app_id, year, int(p.program_id), dates[i].date(),
                             genders[i], provs[i], test[i], prior[i],
                             int(offered[i]), int(accepted[i]), int(enrolled[i]), status))
                app_id += 1
    fact = pd.DataFrame(rows, columns=[
        "application_id", "admission_year", "program_id", "application_date", "gender",
        "province", "test_score", "prior_percentage", "offer_made", "offer_accepted",
        "enrolled", "application_status"])
    return prog_df.drop(columns="popularity"), fact


def inject_issues(fact):
    """Add realistic dirt to the raw extract."""
    f = fact.copy()
    n = len(f)
    f.loc[rng.choice(n, int(n * 0.007), replace=False), "test_score"] = np.nan
    f.loc[rng.choice(n, int(n * 0.005), replace=False), "prior_percentage"] = np.nan
    idx = rng.choice(n, int(n * 0.03), replace=False)
    f.loc[idx, "province"] = [rng.choice([s.upper(), " " + s.lower() + " ", s[:-1]])
                              for s in f.loc[idx, "province"]]
    f.loc[rng.choice(n, 6, replace=False), "gender"] = "M"
    bad = f[(f.offer_made == 0)].sample(5, random_state=1).index   # enrolled without an offer
    f.loc[bad, "enrolled"] = 1
    dups = f.sample(int(n * 0.008), random_state=2)
    return pd.concat([f, dups], ignore_index=True).sample(frac=1, random_state=3).reset_index(drop=True)


if __name__ == "__main__":
    programs, fact = build()
    programs.to_csv(RAW / "programs_raw.csv", index=False)
    raw = inject_issues(fact)
    raw.to_csv(RAW / "applications_raw.csv", index=False)
    print(f"programs: {len(programs)} rows | applications (raw, with issues): {len(raw):,} rows")
