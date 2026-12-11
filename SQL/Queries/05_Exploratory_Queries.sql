-- ============================================================================
-- 05_Exploratory_Queries.sql
-- High-level KPI overview and coverage checks across 1930-2026
-- ============================================================================

-- Overall Project KPIs
SELECT
    (SELECT COUNT(*) FROM Tournaments) AS total_tournaments,
    (SELECT COUNT(*) FROM Matches) AS total_matches,
    (SELECT SUM(home_team_score + away_team_score) FROM Matches) AS total_goals,
    (SELECT ROUND(AVG(home_team_score + away_team_score), 2) FROM Matches) AS avg_goals_per_match,
    (SELECT COUNT(DISTINCT team_id) FROM Participations) AS total_participating_teams,
    (SELECT COUNT(*) FROM Participations) AS total_participations,
    (SELECT COUNT(*) FROM Players) AS total_players,
    (SELECT COUNT(*) FROM Stadiums) AS total_stadiums;

-- Coverage check by tournament edition
WITH m_agg AS (
    SELECT tournament_id,
           COUNT(*) AS matches_cnt,
           SUM(home_team_score + away_team_score) AS goals_cnt,
           SUM(CASE WHEN attendance IS NOT NULL THEN 1 ELSE 0 END) AS att_rows
    FROM Matches
    GROUP BY tournament_id
),
pa_agg AS (
    SELECT m.tournament_id, COUNT(*) AS appearances_cnt
    FROM Player_Appearances pa
    INNER JOIN Matches m ON pa.match_id = m.match_id
    GROUP BY m.tournament_id
)
SELECT
    t.tournament_id,
    t.year,
    t.host_country,
    t.winner,
    t.count_teams,
    COALESCE(m.matches_cnt, 0) AS matches_cnt,
    COALESCE(m.goals_cnt, 0) AS goals_cnt,
    COALESCE(pa.appearances_cnt, 0) AS appearances_cnt,
    COALESCE(m.att_rows, 0) AS attendance_rows
FROM Tournaments t
LEFT JOIN m_agg m ON t.tournament_id = m.tournament_id
LEFT JOIN pa_agg pa ON t.tournament_id = pa.tournament_id
ORDER BY t.year;
