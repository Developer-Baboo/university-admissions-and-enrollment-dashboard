# Power BI Build Guide

Power BI files (.pbix) are built in Power BI Desktop (Windows). Follow these steps to build the dashboard.

## 1. Connect
Get Data > MySQL database > server `localhost`, database `admissions_dw`. (Needs the MySQL
Connector/NET driver.) Import `fact_applications`, `dim_program`, `dim_calendar` and the four
`vw_` views. Alternative: Get Data > Text/CSV and load the files in `data/clean/`.

## 2. Model (star schema)
- `dim_program[program_id]` 1 -> * `fact_applications[program_id]`
- `dim_calendar[date]` 1 -> * `fact_applications[application_date]`
- Mark `dim_calendar` as the date table. Hide the ID columns.

## 3. DAX measures
```DAX
Applications = COUNTROWS ( fact_applications )
Offers = SUM ( fact_applications[offer_made] )
Accepted = SUM ( fact_applications[offer_accepted] )
Enrolled = SUM ( fact_applications[enrolled] )

Offer Rate % = DIVIDE ( [Offers], [Applications] )
Acceptance Rate % = DIVIDE ( [Accepted], [Offers] )
Yield % = DIVIDE ( [Enrolled], [Offers] )

Seats =
SUMX ( VALUES ( dim_program[program_id] ), CALCULATE ( MAX ( dim_program[seats] ) ) )
    * DISTINCTCOUNT ( fact_applications[admission_year] )
Seat Utilisation % = DIVIDE ( [Enrolled], [Seats] )

Enrolled PY =
CALCULATE ( [Enrolled], SAMEPERIODLASTYEAR ( dim_calendar[date] ) )
Enrolment YoY % = DIVIDE ( [Enrolled] - [Enrolled PY], [Enrolled PY] )

Applicants per Seat = DIVIDE ( [Applications], [Seats] )
```

## 4. Report pages
**Page 1: Executive Overview**
- KPI cards: Applications, Offers, Enrolled, Acceptance Rate %, Seat Utilisation %
- Line chart: Applications vs Enrolled by `admission_year`
- Clustered bar: Seat Utilisation % by program
- Slicers: Admission Year, Department, Degree Level

**Page 2: Admissions Funnel**
- Funnel visual: Applications > Offers > Accepted > Enrolled
- Table/matrix by program with Offer Rate %, Acceptance Rate %, Yield % (conditional formatting)
- Bar chart: offer rate by score band (`vw_score_band_conversion`)

**Page 3: Applicant Profile**
- Filled map or bar chart: applications and conversion by province
- Donut: gender split; column chart: applications by month (`month_name`)

**Page 4: Data Quality & Notes**
- Table from `dq_report.csv` (PASS/FAIL), plus `cleaning_log.csv`
- Text box: metric definitions (see DATA_DICTIONARY.md)

## 5. Refresh
Publish to Power BI Service, install an on-premises data gateway, then Dataset > Settings >
Scheduled refresh > Daily 06:00. Pipeline timings are in `DATA_DICTIONARY.md`.

## 6. Finishing touches
Add a screenshot of each page to `docs/screenshots/` and link them in the README. Interviewers
look at the visual first.
