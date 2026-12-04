-- ============================================================================
-- UKZN PGDip Data Science Portfolio: Relational Schema & Analytical Queries
-- ============================================================================

-- 1. DDL: Create Normalized Tables with Primary & Foreign Key Constraints
CREATE TABLE dim_missions (
    mission_id VARCHAR(10) PRIMARY KEY,
    mission_name VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL,
    country VARCHAR(50) NOT NULL,
    staff_count INT CHECK (staff_count > 0)
);

CREATE TABLE dim_service_types (
    service_id VARCHAR(10) PRIMARY KEY,
    service_name VARCHAR(100) NOT NULL,
    sla_target_days INT NOT NULL,
    category VARCHAR(50) NOT NULL
);

CREATE TABLE fact_service_requests (
    request_id VARCHAR(15) PRIMARY KEY,
    mission_id VARCHAR(10) REFERENCES dim_missions(mission_id),
    service_id VARCHAR(10) REFERENCES dim_service_types(service_id),
    submission_date DATE NOT NULL,
    turnaround_days INT,
    status VARCHAR(20) NOT NULL
);

CREATE TABLE fact_budget_allocations (
    budget_id SERIAL PRIMARY KEY,
    mission_id VARCHAR(10) REFERENCES dim_missions(mission_id),
    allocated_zar NUMERIC(15, 2) NOT NULL,
    actual_spend_zar NUMERIC(15, 2) NOT NULL
);

-- Create indexes on foreign keys to optimize analytical join performance
CREATE INDEX idx_requests_mission ON fact_service_requests(mission_id);
CREATE INDEX idx_requests_date ON fact_service_requests(submission_date);

-- ============================================================================
-- 2. DML: Analytical Queries for Operational Reporting
-- ============================================================================

-- Query A: Average Turnaround & Requests per Mission (Joins & Grouping)
SELECT 
    m.mission_name,
    m.region,
    COUNT(r.request_id) AS total_requests,
    ROUND(AVG(r.turnaround_days), 2) AS avg_turnaround_days
FROM fact_service_requests r
JOIN dim_missions m ON r.mission_id = m.mission_id
GROUP BY m.mission_name, m.region
ORDER BY avg_turnaround_days ASC;

-- Query B: Budget Allocation & Utilization Variance
SELECT 
    m.mission_name,
    b.allocated_zar,
    b.actual_spend_zar,
    (b.allocated_zar - b.actual_spend_zar) AS variance_zar,
    ROUND((b.actual_spend_zar / b.allocated_zar) * 100, 2) AS utilization_pct
FROM fact_budget_allocations b
JOIN dim_missions m ON b.mission_id = m.mission_id;