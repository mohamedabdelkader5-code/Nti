-- ============================================================================
-- 06_Tournament_Analysis.sql
-- Answers Analytical Questions Q1, Q2, Q3, Q4 (and Q11)
-- ============================================================================

-- Q1: How has the number of participating teams changed throughout history (1930-2026)?
SELECT
    t.year,
    t.tournament_id,
    t.host_country,
    t.count_teams AS declared_teams,
    COUNT(p.team_id) AS verified_participations
FROM Tournaments t
LEFT JOIN Participations p ON t.tournament_id = p.tournament_id
GROUP BY t.tournament_id, t.year, t.host_country, t.count_teams
ORDER BY t.year;

-- Q2: Which countries have hosted the most World Cup tournaments?
-- Note: Co-hosted tournaments (2002: Korea, Japan; 2026: Canada, Mexico, United States)
-- are listed both as raw host_country and split by individual host nation.
WITH RECURSIVE split_hosts(tournament_id, year, host, rest) AS (
    SELECT
        tournament_id,
        year,
        TRIM(CASE WHEN INSTR(host_country, ',') > 0
                  THEN SUBSTR(host_country, 1, INSTR(host_country, ',') - 1)
                  ELSE host_country END),
        CASE WHEN INSTR(host_country, ',') > 0
             THEN SUBSTR(host_country, INSTR(host_country, ',') + 1)
             ELSE '' END
    FROM Tournaments
    UNION ALL
    SELECT
        tournament_id,
        year,
        TRIM(CASE WHEN INSTR(rest, ',') > 0
                  THEN SUBSTR(rest, 1, INSTR(rest, ',') - 1)
                  ELSE rest END),
        CASE WHEN INSTR(rest, ',') > 0
             THEN SUBSTR(rest, INSTR(rest, ',') + 1)
             ELSE '' END
    FROM split_hosts
    WHERE rest <> ''
)
SELECT
    host AS host_nation,
    COUNT(*) AS times_hosted,
    GROUP_CONCAT(year, ', ') AS years_hosted
FROM split_hosts
WHERE host <> ''
GROUP BY host
ORDER BY times_hosted DESC, host ASC;

-- Q3 & Q11: How has the average number of goals per match changed across editions?
SELECT
    t.year,
    t.tournament_id,
    t.host_country,
    COUNT(m.match_id) AS matches_played,
    SUM(m.home_team_score + m.away_team_score) AS total_goals,
    ROUND(AVG(m.home_team_score + m.away_team_score), 2) AS avg_goals_per_match
FROM Tournaments t
INNER JOIN Matches m ON t.tournament_id = m.tournament_id
GROUP BY t.tournament_id, t.year, t.host_country
ORDER BY avg_goals_per_match DESC;

-- Q4: Which World Cup editions had the highest and lowest total goals?
WITH edition_goals AS (
    SELECT
        t.year,
        t.tournament_id,
        t.host_country,
        t.count_teams,
        COUNT(m.match_id) AS matches_played,
        SUM(m.home_team_score + m.away_team_score) AS total_goals
    FROM Tournaments t
    INNER JOIN Matches m ON t.tournament_id = m.tournament_id
    GROUP BY t.tournament_id, t.year, t.host_country, t.count_teams
)
SELECT * FROM edition_goals
ORDER BY total_goals DESC;
