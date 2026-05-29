-- Query 03: Mean Time to Resolution by Severity
--
-- Business question: How long does it take to fix bugs by severity level?
--                    Are critical bugs being prioritized?
--
-- SQL features: AVG with EXTRACT(epoch), CASE for custom sort order,
--               FILTER clause, COUNT for sample size

SELECT
    severity,
    COUNT(*) AS total_defects,
    COUNT(*) FILTER (WHERE resolved_at IS NOT NULL) AS resolved_count,
    COUNT(*) FILTER (WHERE status = 'open') AS still_open,
    ROUND(
        AVG(EXTRACT(EPOCH FROM (resolved_at - created_at)) / 3600)
        FILTER (WHERE resolved_at IS NOT NULL),
        1
    ) AS avg_resolution_hours,
    ROUND(
        MIN(EXTRACT(EPOCH FROM (resolved_at - created_at)) / 3600)
        FILTER (WHERE resolved_at IS NOT NULL),
        1
    ) AS fastest_resolution_hours,
    ROUND(
        MAX(EXTRACT(EPOCH FROM (resolved_at - created_at)) / 3600)
        FILTER (WHERE resolved_at IS NOT NULL),
        1
    ) AS slowest_resolution_hours
FROM defects
GROUP BY severity
ORDER BY
    CASE severity
        WHEN 'critical' THEN 1
        WHEN 'high'     THEN 2
        WHEN 'medium'   THEN 3
        WHEN 'low'      THEN 4
    END;
