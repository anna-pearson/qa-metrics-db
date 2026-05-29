-- Query 11: Coverage Gap Analysis
--
-- Business question: Which areas have the most defects relative to test count?
--                    Where do we need more coverage?
--
-- SQL features: LEFT JOIN (to include categories with zero defects),
--               COALESCE, ratio calculation, subquery

WITH category_tests AS (
    SELECT
        tc.category,
        COUNT(DISTINCT tc.id) AS test_count
    FROM test_cases tc
    WHERE tc.is_active = TRUE
    GROUP BY tc.category
),
category_defects AS (
    SELECT
        tc.category,
        COUNT(DISTINCT d.id) AS defect_count,
        COUNT(DISTINCT d.id) FILTER (WHERE d.severity IN ('critical', 'high'))
            AS severe_defects
    FROM defects d
    JOIN defect_test_links dtl ON dtl.defect_id = d.id
    JOIN test_cases tc ON tc.id = dtl.test_case_id
    GROUP BY tc.category
)
SELECT
    ct.category,
    ct.test_count,
    COALESCE(cd.defect_count, 0) AS defect_count,
    COALESCE(cd.severe_defects, 0) AS severe_defects,
    ROUND(COALESCE(cd.defect_count, 0)::numeric / NULLIF(ct.test_count, 0), 2)
        AS defects_per_test,
    CASE
        WHEN COALESCE(cd.defect_count, 0)::numeric / NULLIF(ct.test_count, 0) > 0.5
            THEN 'NEEDS MORE COVERAGE'
        WHEN COALESCE(cd.defect_count, 0) = 0
            THEN 'NO DEFECTS LINKED'
        ELSE 'ADEQUATE'
    END AS coverage_assessment
FROM category_tests ct
LEFT JOIN category_defects cd ON cd.category = ct.category
ORDER BY defects_per_test DESC NULLS LAST;
