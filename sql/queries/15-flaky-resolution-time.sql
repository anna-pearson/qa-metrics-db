-- Query 15: Flaky Test Resolution Time
--
-- Business question: Once a test becomes flaky, how long until it's stabilized?
--
-- SQL features: LAG window function, date arithmetic, CTEs,
--               state transition detection

WITH flaky_transitions AS (
    SELECT
        fs.test_case_id,
        tc.title,
        tc.describe_path,
        fs.snapshot_date,
        fs.flakiness_score,
        LAG(fs.flakiness_score) OVER (
            PARTITION BY fs.test_case_id ORDER BY fs.snapshot_date
        ) AS prev_score
    FROM flaky_snapshots fs
    JOIN test_cases tc ON tc.id = fs.test_case_id
),
flaky_episodes AS (
    SELECT
        test_case_id,
        title,
        describe_path,
        snapshot_date AS became_flaky_on,
        flakiness_score AS initial_score
    FROM flaky_transitions
    WHERE flakiness_score > 0.05
      AND (prev_score IS NULL OR prev_score <= 0.05)
),
resolutions AS (
    SELECT
        fe.test_case_id,
        fe.title,
        fe.describe_path,
        fe.became_flaky_on,
        fe.initial_score,
        MIN(ft.snapshot_date) FILTER (
            WHERE ft.snapshot_date > fe.became_flaky_on
              AND ft.flakiness_score <= 0.05
        ) AS resolved_on
    FROM flaky_episodes fe
    JOIN flaky_transitions ft ON ft.test_case_id = fe.test_case_id
    GROUP BY fe.test_case_id, fe.title, fe.describe_path,
             fe.became_flaky_on, fe.initial_score
)
SELECT
    title,
    describe_path,
    became_flaky_on,
    resolved_on,
    initial_score,
    CASE
        WHEN resolved_on IS NOT NULL
        THEN resolved_on - became_flaky_on
        ELSE NULL
    END AS days_to_resolve,
    CASE
        WHEN resolved_on IS NULL THEN 'STILL FLAKY'
        WHEN (resolved_on - became_flaky_on) <= 7 THEN 'QUICK FIX'
        WHEN (resolved_on - became_flaky_on) <= 30 THEN 'MODERATE'
        ELSE 'SLOW'
    END AS resolution_speed
FROM resolutions
ORDER BY became_flaky_on DESC;
