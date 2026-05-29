-- Query 02: Flakiest Tests
--
-- Business question: Which tests are the most unreliable?
--                    Which ones should we fix or quarantine?
--
-- SQL features: CTE, CASE, conditional aggregation, HAVING, percentage calculation

WITH test_reliability AS (
    SELECT
        tc.id AS test_case_id,
        tc.title,
        ts.file_name,
        tc.describe_path,
        tc.category,
        COUNT(*) AS total_executions,
        COUNT(*) FILTER (WHERE tr.status = 'passed') AS pass_count,
        COUNT(*) FILTER (WHERE tr.status = 'failed') AS fail_count,
        COUNT(*) FILTER (WHERE tr.status = 'flaky')  AS flaky_count,
        ROUND(100.0 * COUNT(*) FILTER (WHERE tr.status IN ('failed', 'flaky'))
              / COUNT(*), 2) AS instability_pct
    FROM test_results tr
    JOIN test_cases tc ON tc.id = tr.test_case_id
    JOIN test_suites ts ON ts.id = tc.suite_id
    WHERE tr.status != 'skipped'
    GROUP BY tc.id, tc.title, ts.file_name, tc.describe_path, tc.category
    HAVING COUNT(*) FILTER (WHERE tr.status IN ('failed', 'flaky')) > 0
)
SELECT
    title,
    file_name,
    describe_path,
    category,
    total_executions,
    fail_count,
    flaky_count,
    instability_pct,
    CASE
        WHEN instability_pct >= 20 THEN 'QUARANTINE'
        WHEN instability_pct >= 10 THEN 'HIGH RISK'
        WHEN instability_pct >= 5  THEN 'MODERATE'
        ELSE 'LOW'
    END AS risk_level
FROM test_reliability
ORDER BY instability_pct DESC
LIMIT 20;
