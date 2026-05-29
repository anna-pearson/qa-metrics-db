-- Query 14: Browser-Specific Failures
--
-- Business question: Which tests fail only on specific browsers?
--                    These are likely environment-specific bugs.
--
-- SQL features: Subquery with HAVING, ARRAY_AGG, EXCEPT logic,
--               conditional aggregation per browser

WITH per_test_browser AS (
    SELECT
        tc.id AS test_case_id,
        tc.title,
        tc.describe_path,
        b.name AS browser,
        COUNT(*) FILTER (WHERE tr.status = 'failed') AS fail_count,
        COUNT(*) FILTER (WHERE tr.status != 'skipped') AS total_runs
    FROM test_results tr
    JOIN test_cases tc ON tc.id = tr.test_case_id
    JOIN browsers b ON b.id = tr.browser_id
    GROUP BY tc.id, tc.title, tc.describe_path, b.name
),
tests_with_browser_failures AS (
    SELECT
        test_case_id,
        title,
        describe_path,
        ARRAY_AGG(browser ORDER BY browser)
            FILTER (WHERE fail_count > 0) AS failing_browsers,
        ARRAY_AGG(browser ORDER BY browser)
            FILTER (WHERE fail_count = 0 AND total_runs > 0) AS passing_browsers,
        SUM(fail_count) AS total_failures
    FROM per_test_browser
    GROUP BY test_case_id, title, describe_path
    HAVING COUNT(DISTINCT browser) FILTER (WHERE fail_count > 0) > 0
       AND COUNT(DISTINCT browser) FILTER (WHERE fail_count = 0 AND total_runs > 0) > 0
)
SELECT
    title,
    describe_path,
    failing_browsers,
    passing_browsers,
    total_failures
FROM tests_with_browser_failures
ORDER BY total_failures DESC
LIMIT 20;
