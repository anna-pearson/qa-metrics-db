-- Query 12: CI Pipeline Efficiency
--
-- Business question: What's the average CI run duration trend?
--                    Which job types fail most often?
--
-- SQL features: CTE, DATE_TRUNC, AVG for duration trend,
--               failure rate by job type, window function

WITH weekly_ci AS (
    SELECT
        DATE_TRUNC('week', cj.started_at)::date AS week_start,
        cj.job_type,
        COUNT(*) AS total_jobs,
        COUNT(*) FILTER (WHERE cj.status = 'failed') AS failed_jobs,
        ROUND(AVG(EXTRACT(EPOCH FROM (cj.finished_at - cj.started_at))), 0)
            AS avg_duration_sec
    FROM ci_jobs cj
    GROUP BY 1, 2
)
SELECT
    week_start,
    job_type,
    total_jobs,
    failed_jobs,
    ROUND(100.0 * failed_jobs / NULLIF(total_jobs, 0), 1) AS failure_rate_pct,
    avg_duration_sec,
    ROUND(avg_duration_sec / 60.0, 1) AS avg_duration_min,
    ROUND(AVG(avg_duration_sec) OVER (
        PARTITION BY job_type
        ORDER BY week_start
        ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
    ), 0) AS rolling_4wk_avg_sec
FROM weekly_ci
ORDER BY week_start, job_type;
