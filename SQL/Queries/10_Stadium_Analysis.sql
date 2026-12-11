-- ============================================================================
-- 10_Stadium_Analysis.sql
-- Answers Analytical Questions Q19, Q20
-- ============================================================================

-- Q19: Which stadiums have hosted the most World Cup matches?
SELECT
    s.stadium_id,
    COALESCE(s.stadium_name, 'Unknown (' || COALESCE(s.city_name, s.stadium_id) || ')') AS stadium_name,
    s.city_name,
    s.country_name,
    s.stadium_capacity,
    COUNT(m.match_id) AS matches_hosted,
    MIN(t.year) AS first_year,
    MAX(t.year) AS last_year
FROM Stadiums s
INNER JOIN Matches m ON s.stadium_id = m.stadium_id
INNER JOIN Tournaments t ON m.tournament_id = t.tournament_id
GROUP BY s.stadium_id, s.stadium_name, s.city_name, s.country_name, s.stadium_capacity
ORDER BY matches_hosted DESC, stadium_name ASC
LIMIT 20;

-- Q20: How does attendance vary across tournament stages in 2026?
-- Coverage Note: Attendance is available ONLY for WC-2026 (104 matches).
SELECT
    m.stage_name,
    COUNT(*) AS matches_with_attendance,
    ROUND(AVG(m.attendance), 0) AS avg_attendance,
    MIN(m.attendance) AS min_attendance,
    MAX(m.attendance) AS max_attendance,
    SUM(m.attendance) AS total_attendance
FROM Matches m
WHERE m.tournament_id = 'WC-2026'
  AND m.attendance IS NOT NULL
GROUP BY m.stage_name
ORDER BY avg_attendance DESC;
