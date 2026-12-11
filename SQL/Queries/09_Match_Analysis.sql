-- ============================================================================
-- 09_Match_Analysis.sql
-- Answers Analytical Questions Q12, Q13, Q14
-- ============================================================================

-- Q12: Which match stages produce the highest total goals and goals per match?
SELECT
    stage_name,
    COUNT(*) AS matches_played,
    SUM(home_team_score + away_team_score) AS total_goals,
    ROUND(AVG(home_team_score + away_team_score), 2) AS avg_goals_per_match,
    MAX(home_team_score + away_team_score) AS max_goals_in_match
FROM Matches
GROUP BY stage_name
ORDER BY total_goals DESC;

-- Q13: Distribution of match results (Wins, Draws, Losses) & Home vs Away outcome
SELECT
    result,
    COUNT(*) AS team_match_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Team_Matches), 2) AS pct_of_team_matches
FROM Team_Matches
GROUP BY result
ORDER BY team_match_count DESC;

SELECT
    CASE
        WHEN home_team_score > away_team_score THEN 'Home Win'
        WHEN home_team_score < away_team_score THEN 'Away Win'
        ELSE 'Draw'
    END AS match_outcome,
    COUNT(*) AS match_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Matches), 2) AS pct_of_matches
FROM Matches
GROUP BY match_outcome
ORDER BY match_count DESC;

-- Q14: Frequency of Extra Time and Penalty Shootouts across World Cup history
SELECT
    COUNT(*) AS total_matches,
    SUM(extra_time) AS extra_time_matches,
    ROUND(SUM(extra_time) * 100.0 / COUNT(*), 2) AS extra_time_pct,
    SUM(penalty_shootout) AS penalty_shootout_matches,
    ROUND(SUM(penalty_shootout) * 100.0 / COUNT(*), 2) AS shootout_pct
FROM Matches;

SELECT
    t.year,
    COUNT(m.match_id) AS matches_played,
    SUM(m.extra_time) AS extra_time_matches,
    SUM(m.penalty_shootout) AS shootout_matches
FROM Tournaments t
INNER JOIN Matches m ON t.tournament_id = m.tournament_id
GROUP BY t.year
HAVING SUM(m.extra_time) > 0 OR SUM(m.penalty_shootout) > 0
ORDER BY t.year;
