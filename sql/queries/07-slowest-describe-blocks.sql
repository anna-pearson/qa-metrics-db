-- Query 07: Slowest Describe Blocks
--
-- Business question: Which test groupings are the slowest?
--                    Where would parallelization have the biggest impact?
--
-- SQL features: PERCENTILE_CONT for P95, SUM for total wall time,
--               GROUP BY with multiple aggregations

SELECT
    tc.describe_path,
    ts.file_name,
    COUNT(DISTINCT tc.id) AS num_tests,
    ROUND(AVG(tr.duration_ms), 0) AS avg_ms,
    ROUND(PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY tr.duration_ms)::numeric, 0)
        AS p95_ms,
    MAX(tr.duration_ms) AS max_ms,
    ROUND(SUM(tr.duration_ms) / 1000.0, 1) AS total_seconds,
    ROUND(SUM(tr.duration_ms) / 1000.0 / 60.0, 2) AS total_minutes
FROM test_results tr
JOIN test_cases tc ON tc.id = tr.test_case_id
JOIN test_suites ts ON ts.id = tc.suite_id
WHERE tr.status NOT IN ('skipped')
GROUP BY tc.describe_path, ts.file_name
HAVING COUNT(*) > 10
ORDER BY total_seconds DESC
LIMIT 15;
