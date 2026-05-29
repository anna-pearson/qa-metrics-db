-- Query 05: Execution Time Trend by Browser
--
-- Business question: How does test execution time compare across browsers?
--                    Is any browser consistently slower?
--
-- SQL features: Window function (AVG OVER with PARTITION BY + ORDER BY),
--               DATE_TRUNC, multiple aggregations

WITH weekly_browser_stats AS (
    SELECT
        DATE_TRUNC('week', tr.executed_at)::date AS week_start,
        b.name AS browser,
        ROUND(AVG(tr.duration_ms), 0) AS avg_duration_ms,
        ROUND(PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY tr.duration_ms)::numeric, 0)
            AS p95_duration_ms,
        COUNT(*) AS executions
    FROM test_results tr
    JOIN browsers b ON b.id = tr.browser_id
    WHERE tr.status != 'skipped'
    GROUP BY 1, 2
)
SELECT
    week_start,
    browser,
    avg_duration_ms,
    p95_duration_ms,
    executions,
    ROUND(AVG(avg_duration_ms) OVER (
        PARTITION BY browser
        ORDER BY week_start
        ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
    ), 0) AS rolling_4wk_avg_ms
FROM weekly_browser_stats
ORDER BY week_start, browser;
