-- ============================================================================
-- 11_PowerBI_Views.sql
-- Pre-aggregated, fan-out-safe analytical views for Power BI import
-- ============================================================================

DROP VIEW IF EXISTS vw_Tournament_Summary;
CREATE VIEW vw_Tournament_Summary AS
WITH m_agg AS (
    SELECT
        tournament_id,
        COUNT(*) AS total_matches,
        SUM(home_team_score + away_team_score) AS total_goals,
        SUM(extra_time) AS extra_time_matches,
        SUM(penalty_shootout) AS shootout_matches,
        ROUND(AVG(attendance), 0) AS avg_attendance
    FROM Matches
    GROUP BY tournament_id
)
SELECT
    t.tournament_id,
    t.year,
    t.start_date,
    t.end_date,
    t.host_country,
    t.winner,
    t.count_teams,
    m.total_matches,
    m.total_goals,
    ROUND(m.total_goals * 1.0 / m.total_matches, 2) AS avg_goals_per_match,
    m.extra_time_matches,
    m.shootout_matches,
    m.avg_attendance
FROM Tournaments t
LEFT JOIN m_agg m ON t.tournament_id = m.tournament_id;

DROP VIEW IF EXISTS vw_Team_Performance;
CREATE VIEW vw_Team_Performance AS
WITH tm_agg AS (
    SELECT
        team_id,
        COUNT(*) AS matches_played,
        SUM(CASE WHEN result = 'Win'  THEN 1 ELSE 0 END) AS wins,
        SUM(CASE WHEN result = 'Draw' THEN 1 ELSE 0 END) AS draws,
        SUM(CASE WHEN result = 'Loss' THEN 1 ELSE 0 END) AS losses,
        SUM(goals_for) AS goals_for,
        SUM(goals_against) AS goals_against,
        SUM(CASE WHEN shootout_result = 'Win' THEN 1 ELSE 0 END) AS shootout_wins
    FROM Team_Matches
    GROUP BY team_id
),
part_agg AS (
    SELECT team_id, COUNT(*) AS tournaments_participated
    FROM Participations
    GROUP BY team_id
),
titles AS (
    SELECT winner AS team_name, COUNT(*) AS world_cup_titles
    FROM Tournaments
    GROUP BY winner
)
SELECT
    t.team_id,
    t.team_name,
    t.team_code,
    t.region_name,
    t.confederation_code,
    COALESCE(p.tournaments_participated, 0) AS tournaments_participated,
    COALESCE(tm.matches_played, 0) AS matches_played,
    COALESCE(tm.wins, 0) AS wins,
    COALESCE(tm.draws, 0) AS draws,
    COALESCE(tm.losses, 0) AS losses,
    ROUND(COALESCE(tm.wins, 0) * 100.0 / NULLIF(tm.matches_played, 0), 2) AS win_rate_pct,
    COALESCE(tm.goals_for, 0) AS goals_for,
    COALESCE(tm.goals_against, 0) AS goals_against,
    COALESCE(tm.goals_for, 0) - COALESCE(tm.goals_against, 0) AS goal_difference,
    COALESCE(tm.shootout_wins, 0) AS shootout_wins,
    COALESCE(ti.world_cup_titles, 0) AS world_cup_titles
FROM Teams t
LEFT JOIN tm_agg tm ON t.team_id = tm.team_id
LEFT JOIN part_agg p ON t.team_id = p.team_id
LEFT JOIN titles ti ON t.team_name = ti.team_name;

DROP VIEW IF EXISTS vw_Player_Career_Stats;
CREATE VIEW vw_Player_Career_Stats AS
WITH app_agg AS (
    SELECT
        player_id,
        COUNT(*) AS appearances_1970_2026,
        SUM(starter) AS starts_1970_2026,
        SUM(substitute) AS sub_appearances_1970_2026
    FROM Player_Appearances
    GROUP BY player_id
),
goal_agg AS (
    SELECT
        g.player_id,
        COUNT(*) AS total_goals_all_eras,
        SUM(CASE WHEN tr.year >= 1970 THEN 1 ELSE 0 END) AS goals_1970_2026,
        SUM(CASE WHEN g.penalty = 1 THEN 1 ELSE 0 END) AS penalty_goals_known
    FROM Goals g
    INNER JOIN Matches m ON g.match_id = m.match_id
    INNER JOIN Tournaments tr ON m.tournament_id = tr.tournament_id
    WHERE g.own_goal = 0
    GROUP BY g.player_id
)
SELECT
    p.player_id,
    p.player_name,
    p.birth_date,
    COALESCE(a.appearances_1970_2026, 0) AS appearances_1970_2026,
    COALESCE(a.starts_1970_2026, 0) AS starts_1970_2026,
    COALESCE(a.sub_appearances_1970_2026, 0) AS sub_appearances_1970_2026,
    COALESCE(g.total_goals_all_eras, 0) AS total_goals_all_eras,
    COALESCE(g.goals_1970_2026, 0) AS goals_1970_2026,
    COALESCE(g.penalty_goals_known, 0) AS penalty_goals_known,
    CASE
        WHEN COALESCE(a.appearances_1970_2026, 0) > 0
        THEN ROUND(COALESCE(g.goals_1970_2026, 0) * 1.0 / a.appearances_1970_2026, 3)
        ELSE NULL
    END AS goals_per_appearance_1970_2026
FROM Players p
LEFT JOIN app_agg a ON p.player_id = a.player_id
LEFT JOIN goal_agg g ON p.player_id = g.player_id;

DROP VIEW IF EXISTS vw_Match_Details;
CREATE VIEW vw_Match_Details AS
SELECT
    m.match_id,
    m.tournament_id,
    tr.year,
    tr.host_country,
    m.match_date,
    m.stage_name,
    m.group_name,
    s.stadium_id,
    COALESCE(s.stadium_name, 'Unknown') AS stadium_name,
    s.city_name,
    s.country_name AS stadium_country,
    s.stadium_capacity,
    ht.team_name AS home_team,
    at.team_name AS away_team,
    m.home_team_score,
    m.away_team_score,
    (m.home_team_score + m.away_team_score) AS total_goals,
    m.extra_time,
    m.penalty_shootout,
    m.home_team_score_penalties,
    m.away_team_score_penalties,
    m.attendance
FROM Matches m
INNER JOIN Tournaments tr ON m.tournament_id = tr.tournament_id
INNER JOIN Stadiums s ON m.stadium_id = s.stadium_id
INNER JOIN Teams ht ON m.home_team_id = ht.team_id
INNER JOIN Teams at ON m.away_team_id = at.team_id;
