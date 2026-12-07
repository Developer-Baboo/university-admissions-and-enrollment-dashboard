USE admissions_dw;

-- Funnel metrics per program and year (main dashboard source)
CREATE VIEW vw_funnel_by_program_year AS
SELECT f.admission_year,
       p.program_name, p.department, p.degree_level, p.seats,
       COUNT(*)                                                             AS applications,
       SUM(f.offer_made)                                                    AS offers,
       SUM(f.offer_accepted)                                                AS accepted,
       SUM(f.enrolled)                                                      AS enrolled,
       ROUND(100 * SUM(f.offer_made) / COUNT(*), 1)                         AS offer_rate_pct,
       ROUND(100 * SUM(f.offer_accepted) / NULLIF(SUM(f.offer_made), 0), 1) AS acceptance_rate_pct,
       ROUND(100 * SUM(f.enrolled) / p.seats, 1)                            AS seat_utilization_pct
FROM fact_applications f
JOIN dim_program p ON p.program_id = f.program_id
GROUP BY f.admission_year, p.program_name, p.department, p.degree_level, p.seats;

-- Year-over-year enrollment trend using a CTE and window function
CREATE VIEW vw_enrollment_trend AS
WITH yearly AS (
    SELECT admission_year, COUNT(*) AS applications, SUM(enrolled) AS enrolled
    FROM fact_applications
    GROUP BY admission_year
)
SELECT admission_year, applications, enrolled,
       LAG(enrolled) OVER (ORDER BY admission_year) AS prev_year_enrolled,
       ROUND(100 * (enrolled - LAG(enrolled) OVER (ORDER BY admission_year))
             / NULLIF(LAG(enrolled) OVER (ORDER BY admission_year), 0), 1) AS enrollment_yoy_pct
FROM yearly;

-- Geography
CREATE VIEW vw_province_summary AS
SELECT admission_year, COALESCE(province, 'Unknown') AS province,
       COUNT(*) AS applications, SUM(enrolled) AS enrolled,
       ROUND(100 * SUM(enrolled) / COUNT(*), 1) AS conversion_pct
FROM fact_applications
GROUP BY admission_year, COALESCE(province, 'Unknown');

-- Conversion by test-score band
CREATE VIEW vw_score_band_conversion AS
SELECT CASE WHEN test_score IS NULL THEN 'Missing'
            WHEN test_score < 40 THEN '< 40'
            WHEN test_score < 60 THEN '40-59'
            WHEN test_score < 80 THEN '60-79'
            ELSE '80+' END AS score_band,
       COUNT(*) AS applications, SUM(offer_made) AS offers, SUM(enrolled) AS enrolled,
       ROUND(100 * SUM(offer_made) / COUNT(*), 1) AS offer_rate_pct
FROM fact_applications
GROUP BY CASE WHEN test_score IS NULL THEN 'Missing'
              WHEN test_score < 40 THEN '< 40'
              WHEN test_score < 60 THEN '40-59'
              WHEN test_score < 80 THEN '60-79'
              ELSE '80+' END;
