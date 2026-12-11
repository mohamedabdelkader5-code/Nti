-- ============================================================================
-- 07_Team_Performance.sql
-- Answers Analytical Questions Q5, Q6, Q7, Q8, Q9, Q10
-- ============================================================================

-- Q5, Q6, Q7, Q9: Top Teams by Wins, Win Rate (min 10 matches), Goals, and Goal Difference
WITH team_stats AS (
    SELECT
        tm.team_id,
        COUNT(*) AS matches_played,
        SUM(CASE WHEN tm.result = 'Win'  THEN 1 ELSE 0 END) AS wins,
        SUM(CASE WHEN tm.result = 'Draw' THEN 1 ELSE 0 END) AS draws,
        SUM(CASE WHEN tm.result = 'Loss' THEN 1 ELSE 0 END) AS losses,
        SUM(tm.goals_for) AS goals_for,
        SUM(tm.goals_against) AS goals_against,
        SUM(tm.goals_for) - SUM(tm.goals_against) AS goal_difference
    FROM Team_Matches tm
    GROUP BY tm.team_id
),
titles AS (
    SELECT winner AS team_name, COUNT(*) AS world_cup_titles
    FROM Tournaments
    GROUP BY winner
)
SELECT
    t.team_name,
    t.confederation_code,
    ts.matches_played,
    ts.wins,
    ts.draws,
    ts.losses,
    ROUND(ts.wins * 100.0 / ts.matches_played, 2) AS win_rate_pct,
    ts.goals_for,
    ts.goals_against,
    ts.goal_difference,
    COALESCE(ti.world_cup_titles, 0) AS titles
FROM team_stats ts
INNER JOIN Teams t ON ts.team_id = t.team_id
LEFT JOIN titles ti ON t.team_name = ti.team_name
ORDER BY ts.wins DESC, ts.goal_difference DESC;

-- Q6 Filtered: Highest Win Rate (Minimum 10 Matches Played)
SELECT
    t.team_name,
    t.confederation_code,
    COUNT(*) AS matches_played,
    SUM(CASE WHEN tm.result = 'Win' THEN 1 ELSE 0 END) AS wins,
    ROUND(SUM(CASE WHEN tm.result = 'Win' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 2) AS win_rate_pct
FROM Team_Matches tm
INNER JOIN Teams t ON tm.team_id = t.team_id
GROUP BY t.team_id, t.team_name, t.confederation_code
HAVING COUNT(*) >= 10
ORDER BY win_rate_pct DESC, wins DESC
LIMIT 15;

-- Q8: Host vs Non-Host National Team Performance
-- Note: 2002 co-host South Korea appears as 'South Korea' in Teams and 'Korea' in Tournaments.host_country
WITH host_flags AS (
    SELECT
        tm.match_id,
        tm.team_id,
        tm.result,
        tm.goals_for,
        tm.goals_against,
        CASE
            WHEN tr.host_country LIKE '%' || t.team_name || '%' THEN 'Host'
            WHEN tr.year = 2002 AND t.team_name = 'South Korea' THEN 'Host'
            ELSE 'Non-Host'
        END AS host_status
    FROM Team_Matches tm
    INNER JOIN Matches m ON tm.match_id = m.match_id
    INNER JOIN Tournaments tr ON m.tournament_id = tr.tournament_id
    INNER JOIN Teams t ON tm.team_id = t.team_id
)
SELECT
    host_status,
    COUNT(*) AS team_matches,
    SUM(CASE WHEN result = 'Win'  THEN 1 ELSE 0 END) AS wins,
    SUM(CASE WHEN result = 'Draw' THEN 1 ELSE 0 END) AS draws,
    SUM(CASE WHEN result = 'Loss' THEN 1 ELSE 0 END) AS losses,
    ROUND(SUM(CASE WHEN result = 'Win'  THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 2) AS win_rate_pct,
    ROUND(AVG(goals_for), 2) AS avg_goals_for,
    ROUND(AVG(goals_against), 2) AS avg_goals_against
FROM host_flags
GROUP BY host_status;

-- Q10: Performance of Selected Top National Teams Over Time (Brazil, Germany, Argentina, Italy, France, Spain)
SELECT
    tr.year,
    t.team_name,
    COUNT(*) AS matches_played,
    SUM(CASE WHEN tm.result = 'Win' THEN 1 ELSE 0 END) AS wins,
    SUM(tm.goals_for) AS goals_for,
    SUM(tm.goals_against) AS goals_against,
    ROUND(SUM(CASE WHEN tm.result = 'Win' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 2) AS win_rate_pct
FROM Team_Matches tm
INNER JOIN Matches m ON tm.match_id = m.match_id
INNER JOIN Tournaments tr ON m.tournament_id = tr.tournament_id
INNER JOIN Teams t ON tm.team_id = t.team_id
WHERE t.team_name IN ('Brazil', 'Germany', 'Argentina', 'Italy', 'France', 'Spain')
GROUP BY tr.year, t.team_name
ORDER BY t.team_name, tr.year;
