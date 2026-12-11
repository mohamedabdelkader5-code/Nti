-- ============================================================================
-- 08_Player_Analysis.sql
-- Answers Analytical Questions Q15, Q16, Q17, Q18
-- ============================================================================

-- Q15: Top Goal Scorers in FIFA World Cup History (Excluding Own Goals)
-- Coverage: Goals cover 1930-2026. Note: 2026 player IDs are report-derived.
SELECT
    p.player_id,
    p.player_name,
    t.team_name,
    COUNT(g.goal_id) AS total_goals,
    SUM(CASE WHEN g.penalty = 1 THEN 1 ELSE 0 END) AS penalty_goals_known,
    COUNT(DISTINCT m.tournament_id) AS tournaments_scored_in
FROM Goals g
INNER JOIN Players p ON g.player_id = p.player_id
INNER JOIN Teams t ON g.player_team_id = t.team_id
INNER JOIN Matches m ON g.match_id = m.match_id
WHERE g.own_goal = 0
GROUP BY p.player_id, p.player_name, t.team_name
ORDER BY total_goals DESC, p.player_name ASC
LIMIT 20;

-- Q16: Players with Most World Cup Appearances (Coverage: 1970-2026)
SELECT
    p.player_id,
    p.player_name,
    t.team_name,
    COUNT(pa.appearance_id) AS total_appearances,
    SUM(pa.starter) AS starts,
    SUM(pa.substitute) AS sub_appearances,
    COUNT(DISTINCT m.tournament_id) AS tournaments_played
FROM Player_Appearances pa
INNER JOIN Players p ON pa.player_id = p.player_id
INNER JOIN Teams t ON pa.team_id = t.team_id
INNER JOIN Matches m ON pa.match_id = m.match_id
GROUP BY p.player_id, p.player_name, t.team_name
ORDER BY total_appearances DESC, starts DESC
LIMIT 20;

-- Q17: Goals per Appearance (Minimum 5 Appearances; Coverage: 1970-2026)
-- Note: Fact tables are aggregated separately to prevent join fan-out.
WITH app_agg AS (
    SELECT
        pa.player_id,
        COUNT(*) AS appearances
    FROM Player_Appearances pa
    GROUP BY pa.player_id
    HAVING COUNT(*) >= 5
),
goal_agg AS (
    SELECT
        g.player_id,
        COUNT(*) AS goals_scored
    FROM Goals g
    INNER JOIN Matches m ON g.match_id = m.match_id
    INNER JOIN Tournaments tr ON m.tournament_id = tr.tournament_id
    WHERE g.own_goal = 0
      AND tr.year >= 1970
    GROUP BY g.player_id
)
SELECT
    p.player_name,
    a.appearances,
    COALESCE(g.goals_scored, 0) AS goals_1970_2026,
    ROUND(COALESCE(g.goals_scored, 0) * 1.0 / a.appearances, 3) AS goals_per_appearance
FROM app_agg a
INNER JOIN Players p ON a.player_id = p.player_id
LEFT JOIN goal_agg g ON a.player_id = g.player_id
WHERE COALESCE(g.goals_scored, 0) > 0
ORDER BY goals_per_appearance DESC, goals_1970_2026 DESC
LIMIT 20;

-- Q18: Player Age vs World Cup Participation (1970-2026, where birth_date is available)
WITH player_age AS (
    SELECT
        pa.appearance_id,
        pa.player_id,
        (JULIANDAY(m.match_date) - JULIANDAY(p.birth_date)) / 365.25 AS age_years
    FROM Player_Appearances pa
    INNER JOIN Matches m ON pa.match_id = m.match_id
    INNER JOIN Players p ON pa.player_id = p.player_id
    WHERE p.birth_date IS NOT NULL
),
age_buckets AS (
    SELECT
        CASE
            WHEN age_years < 21 THEN 'Under 21'
            WHEN age_years < 25 THEN '21-24'
            WHEN age_years < 29 THEN '25-28'
            WHEN age_years < 33 THEN '29-32'
            ELSE '33+'
        END AS age_group,
        age_years
    FROM player_age
)
SELECT
    age_group,
    COUNT(*) AS appearances,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM age_buckets), 2) AS pct_of_appearances,
    ROUND(AVG(age_years), 2) AS avg_age
FROM age_buckets
GROUP BY age_group
ORDER BY MIN(age_years);
