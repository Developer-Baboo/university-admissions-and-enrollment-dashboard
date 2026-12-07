# Data Dictionary

## Sources
| Source | Type | Owner | Refresh |
|---|---|---|---|
| `fact_applications`, `dim_program`, `dim_calendar` (MySQL `admissions_dw`) | Synthetic admissions data | Project author | Daily 06:00 (see schedule below) |

## Tables
### fact_applications (one row per application)
| Column | Type | Description |
|---|---|---|
| application_id | INT, PK | Unique application number |
| admission_year | INT | Intake year |
| program_id | INT, FK | Links to dim_program |
| application_date | DATE | Date application was submitted |
| gender | VARCHAR | Male / Female |
| province | VARCHAR | Applicant's province (6 standard values) |
| test_score | DECIMAL | Admission test score, 0-100. NULL if missing |
| prior_percentage | DECIMAL | Prior qualification marks (%), NULL if missing |
| offer_made | 0/1 | 1 if an offer was issued |
| offer_accepted | 0/1 | 1 if applicant accepted the offer |
| enrolled | 0/1 | 1 if fee paid and enrolled |
| application_status | VARCHAR | Rejected, Withdrawn, Offer Declined, Offer Accepted, Enrolled |

### dim_program
`program_id`, `program_name`, `department`, `degree_level` (Undergraduate / Graduate), `seats` (annual intake capacity).

### dim_calendar
`date`, `year`, `month_num`, `month_name`, `quarter`.

## Metric definitions
| Metric | Definition |
|---|---|
| Applications | Count of applications |
| Offer Rate % | Offers / Applications |
| Acceptance Rate % | Accepted offers / Offers made |
| Enrolled | Count where enrolled = 1 |
| Yield % | Enrolled / Offers made |
| Seat Utilisation % | Enrolled / Seats |
| Enrolment YoY % | (Enrolled this year - last year) / last year |

## Refresh schedule
| Layer | Schedule | Method |
|---|---|---|
| Python pipeline (clean + load) | Daily 05:30 | Windows Task Scheduler / cron running `clean_data.py` then `load_to_mysql.py` |
| Data-quality report | Daily 05:45 | `data_quality_checks.py`; review any FAIL before dashboard refresh |
| Power BI dataset | Daily 06:00 | Scheduled refresh via on-premises data gateway |

## Data-quality rules
No duplicate `application_id`; no null keys or flags; every `program_id` exists in dim_program;
enrolled <= accepted <= offered; test_score within 0-100; province in the standard list; enrolled
never exceeds seats; null test_score below 2%.
