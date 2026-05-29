-- Query 10: Rolling 7-Day Flakiness Score
--
-- Business question: How does each test's flakiness change over time?
--                    Are our stability efforts working?
--
-- SQL features: Window function (AVG OVER ROWS BETWEEN), DATE filtering,
--               JOIN for test metadata

SELECT
    tc.title,
    tc.describe_path,
    fs.snapshot_date,
    fs.flakiness_score AS daily_score,
    ROUND(AVG(fs.flakiness_score) OVER (
        PARTITION BY fs.test_case_id
        ORDER BY fs.snapshot_date
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 4) AS rolling_3_snapshot_avg,
    fs.total_runs,
    fs.fail_count,
    fs.flaky_count
FROM flaky_snapshots fs
JOIN test_cases tc ON tc.id = fs.test_case_id
WHERE fs.flakiness_score > 0
ORDER BY tc.title, fs.snapshot_date;
