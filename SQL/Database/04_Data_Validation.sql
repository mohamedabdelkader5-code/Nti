-- ============================================================================
-- 04_Data_Validation.sql
-- Post-load record counts, FK integrity, and business-rule reconciliation
-- ============================================================================

-- 1. Table Row Counts
SELECT 'Tournaments'        AS table_name, COUNT(*) AS row_count FROM Tournaments
UNION ALL SELECT 'Teams',              COUNT(*) FROM Teams
UNION ALL SELECT 'Stadiums',           COUNT(*) FROM Stadiums
UNION ALL SELECT 'Players',            COUNT(*) FROM Players
UNION ALL SELECT 'Matches',            COUNT(*) FROM Matches
UNION ALL SELECT 'Participations',     COUNT(*) FROM Participations
UNION ALL SELECT 'Squads',             COUNT(*) FROM Squads
UNION ALL SELECT 'Team_Matches',       COUNT(*) FROM Team_Matches
UNION ALL SELECT 'Player_Appearances', COUNT(*) FROM Player_Appearances
UNION ALL SELECT 'Goals',              COUNT(*) FROM Goals;

-- 2. Reconcile Tournaments.count_teams vs Participations
SELECT
    (SELECT SUM(count_teams) FROM Tournaments) AS expected_participations,
    (SELECT COUNT(*) FROM Participations)      AS actual_participations;

-- 3. Reconcile Matches * 2 vs Team_Matches
SELECT
    (SELECT COUNT(*) * 2 FROM Matches) AS expected_team_matches,
    (SELECT COUNT(*) FROM Team_Matches) AS actual_team_matches;

-- 4. Reconcile Matches scores against Goals.csv by credited team_id
WITH goal_counts AS (
    SELECT match_id, team_id, COUNT(*) AS g_cnt
    FROM Goals
    GROUP BY match_id, team_id
)
SELECT COUNT(*) AS score_mismatch_count
FROM Matches m
LEFT JOIN goal_counts gh ON m.match_id = gh.match_id AND m.home_team_id = gh.team_id
LEFT JOIN goal_counts ga ON m.match_id = ga.match_id AND m.away_team_id = ga.team_id
WHERE COALESCE(gh.g_cnt, 0) <> m.home_team_score
   OR COALESCE(ga.g_cnt, 0) <> m.away_team_score;

-- 5. Reconcile penalty_shootout flag between Matches and Team_Matches
SELECT
    (SELECT COUNT(*) FROM Matches WHERE penalty_shootout = 1) AS matches_shootout_cnt,
    (SELECT COUNT(DISTINCT match_id) FROM Team_Matches WHERE shootout_result IS NOT NULL) AS tm_shootout_cnt;
