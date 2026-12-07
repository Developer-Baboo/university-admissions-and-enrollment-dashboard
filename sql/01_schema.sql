-- MySQL 8 / MariaDB 10.5+
CREATE DATABASE IF NOT EXISTS admissions_dw;
USE admissions_dw;

DROP VIEW IF EXISTS vw_funnel_by_program_year;
DROP VIEW IF EXISTS vw_enrollment_trend;
DROP VIEW IF EXISTS vw_province_summary;
DROP VIEW IF EXISTS vw_score_band_conversion;
DROP TABLE IF EXISTS fact_applications;
DROP TABLE IF EXISTS dim_program;
DROP TABLE IF EXISTS dim_calendar;

CREATE TABLE dim_program (
    program_id    INT PRIMARY KEY,
    program_name  VARCHAR(60) NOT NULL,
    department    VARCHAR(60) NOT NULL,
    degree_level  VARCHAR(20) NOT NULL,
    seats         INT NOT NULL CHECK (seats > 0)
);

CREATE TABLE dim_calendar (
    `date`      DATE PRIMARY KEY,
    `year`      INT,
    month_num   INT,
    month_name  VARCHAR(3),
    quarter     CHAR(2)
);

CREATE TABLE fact_applications (
    application_id     INT PRIMARY KEY,
    admission_year     INT NOT NULL,
    program_id         INT NOT NULL,
    application_date   DATE NOT NULL,
    gender             VARCHAR(10),
    province           VARCHAR(30),
    test_score         DECIMAL(5,1),
    prior_percentage   DECIMAL(5,1),
    offer_made         TINYINT NOT NULL,
    offer_accepted     TINYINT NOT NULL,
    enrolled           TINYINT NOT NULL,
    application_status VARCHAR(20) NOT NULL,
    CONSTRAINT fk_program FOREIGN KEY (program_id) REFERENCES dim_program(program_id),
    CONSTRAINT chk_funnel CHECK (enrolled <= offer_accepted AND offer_accepted <= offer_made),
    INDEX idx_year_program (admission_year, program_id),
    INDEX idx_app_date (application_date)
);
