-- Query 09: Top Skip Reasons
--
-- Business question: Why are tests being skipped? How many tests are
--                    permanently skipped vs. conditionally skipped?
--
-- SQL features: COALESCE, GROUP BY, COUNT DISTINCT, string_agg for examples

SELECT
    COALESCE(tr.skip_reason, '(no reason recorded)') AS skip_reason,
    COUNT(*) AS total_skip_occurrences,
    COUNT(DISTINCT tr.test_case_id) AS unique_tests_affected,
    COUNT(DISTINCT tr.run_id) AS runs_with_this_skip,
    STRING_AGG(DISTINCT tc.title, ', ' ORDER BY tc.title) AS example_tests
FROM test_results tr
JOIN test_cases tc ON tc.id = tr.test_case_id
WHERE tr.status = 'skipped'
GROUP BY tr.skip_reason
ORDER BY total_skip_occurrences DESC;
