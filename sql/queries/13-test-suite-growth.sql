-- Query 13: Test Suite Growth Over Time
--
-- Business question: How has our test suite grown?
--                    When were new tests added?
--
-- SQL features: DATE_TRUNC, cumulative SUM window function,
--               COUNT per period, JOIN for suite breakdown

WITH monthly_additions AS (
    SELECT
        DATE_TRUNC('month', tc.created_at)::date AS month,
        ts.file_name,
        tc.category,
        COUNT(*) AS tests_added
    FROM test_cases tc
    JOIN test_suites ts ON ts.id = tc.suite_id
    GROUP BY 1, 2, 3
),
monthly_totals AS (
    SELECT
        DATE_TRUNC('month', tc.created_at)::date AS month,
        COUNT(*) AS tests_added
    FROM test_cases tc
    GROUP BY 1
)
SELECT
    mt.month,
    mt.tests_added,
    SUM(mt.tests_added) OVER (ORDER BY mt.month) AS cumulative_tests,
    STRING_AGG(
        DISTINCT ma.category, ', ' ORDER BY ma.category
    ) AS categories_added
FROM monthly_totals mt
JOIN monthly_additions ma ON ma.month = mt.month
GROUP BY mt.month, mt.tests_added
ORDER BY mt.month;
