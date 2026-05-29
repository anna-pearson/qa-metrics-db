-- Query 01: Daily Pass Rate Trend (Last 30 Days)
--
-- Business question: What is our daily test pass rate over the last 30 days?
--                    Is quality improving or degrading?
--
-- SQL features: CTE, DATE_TRUNC, conditional aggregation with FILTER,
--               window function for 7-day moving average

WITH daily_stats AS (
    SELECT
        DATE_TRUNC('day', tr.executed_at)::date AS run_date,
        COUNT(*)                                 AS total,
        COUNT(*) FILTER (WHERE tr.status = 'passed') AS passed,
        COUNT(*) FILTER (WHERE tr.status = 'failed') AS failed,
        COUNT(*) FILTER (WHERE tr.status = 'flaky')  AS flaky,
        COUNT(*) FILTER (WHERE tr.status = 'skipped') AS skipped
    FROM test_results tr
    JOIN test_runs r ON r.id = tr.run_id
    WHERE tr.executed_at >= CURRENT_DATE - INTERVAL '30 days'
    GROUP BY 1
)
SELECT
    run_date,
    total,
    passed,
    failed,
    flaky,
    ROUND(100.0 * passed / NULLIF(total - skipped, 0), 2) AS pass_rate_pct,
    ROUND(AVG(100.0 * passed / NULLIF(total - skipped, 0))
        OVER (ORDER BY run_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2
    ) AS rolling_7d_avg
FROM daily_stats
ORDER BY run_date;
