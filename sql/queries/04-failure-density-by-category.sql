-- Query 04: Failure Density by Test Category
--
-- Business question: Which test categories (E2E, API, Security, etc.)
--                    have the highest failure rates?
--
-- SQL features: CTE, conditional aggregation, ROUND, cross-category comparison

WITH category_stats AS (
    SELECT
        tc.category,
        COUNT(DISTINCT tc.id) AS num_tests,
        COUNT(*)              AS total_executions,
        COUNT(*) FILTER (WHERE tr.status = 'passed')  AS passed,
        COUNT(*) FILTER (WHERE tr.status = 'failed')  AS failed,
        COUNT(*) FILTER (WHERE tr.status = 'flaky')   AS flaky,
        COUNT(*) FILTER (WHERE tr.status = 'skipped') AS skipped
    FROM test_results tr
    JOIN test_cases tc ON tc.id = tr.test_case_id
    GROUP BY tc.category
)
SELECT
    category,
    num_tests,
    total_executions,
    failed,
    flaky,
    ROUND(100.0 * failed / NULLIF(total_executions - skipped, 0), 2)
        AS failure_rate_pct,
    ROUND(100.0 * (failed + flaky) / NULLIF(total_executions - skipped, 0), 2)
        AS instability_rate_pct,
    ROUND(1.0 * failed / NULLIF(num_tests, 0), 2)
        AS failures_per_test
FROM category_stats
ORDER BY failure_rate_pct DESC;
