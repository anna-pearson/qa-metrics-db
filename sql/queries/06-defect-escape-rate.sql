-- Query 06: Defect Escape Rate
--
-- Business question: What percentage of bugs are found in production vs.
--                    caught by our test suite? How effective is our testing?
--
-- SQL features: CASE for bucketing, COUNT with FILTER, percentage calculation,
--               cross-tabulation by severity

SELECT
    found_in,
    COUNT(*) AS defect_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_total,
    COUNT(*) FILTER (WHERE severity = 'critical') AS critical,
    COUNT(*) FILTER (WHERE severity = 'high')     AS high,
    COUNT(*) FILTER (WHERE severity = 'medium')   AS medium,
    COUNT(*) FILTER (WHERE severity = 'low')       AS low
FROM defects
GROUP BY found_in
ORDER BY
    CASE found_in
        WHEN 'test'       THEN 1
        WHEN 'staging'    THEN 2
        WHEN 'production' THEN 3
    END;
