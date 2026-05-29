-- Query 08: Commit Size vs Test Failures
--
-- Business question: Do larger code changes correlate with more test failures?
--                    Should we encourage smaller commits?
--
-- SQL features: CTE, NTILE for quartile bucketing, aggregation per bucket,
--               correlation analysis

WITH run_failures AS (
    SELECT
        r.id AS run_id,
        r.commit_size,
        COUNT(*) FILTER (WHERE tr.status = 'failed') AS failures,
        COUNT(*) FILTER (WHERE tr.status != 'skipped') AS executed,
        ROUND(100.0 * COUNT(*) FILTER (WHERE tr.status = 'failed')
              / NULLIF(COUNT(*) FILTER (WHERE tr.status != 'skipped'), 0), 2)
            AS failure_rate
    FROM test_runs r
    JOIN test_results tr ON tr.run_id = r.id
    GROUP BY r.id, r.commit_size
),
quartiled AS (
    SELECT
        *,
        NTILE(4) OVER (ORDER BY commit_size) AS size_quartile
    FROM run_failures
)
SELECT
    size_quartile,
    MIN(commit_size) || ' – ' || MAX(commit_size) || ' lines' AS commit_size_range,
    COUNT(*) AS num_runs,
    ROUND(AVG(commit_size), 0) AS avg_commit_size,
    ROUND(AVG(failures), 1) AS avg_failures_per_run,
    ROUND(AVG(failure_rate), 2) AS avg_failure_rate_pct,
    SUM(failures) AS total_failures
FROM quartiled
GROUP BY size_quartile
ORDER BY size_quartile;
