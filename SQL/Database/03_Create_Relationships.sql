-- ============================================================================
-- 03_Create_Relationships.sql
-- Indexes on Foreign Keys and frequent analytical filter/join columns
-- ============================================================================

CREATE INDEX IF NOT EXISTS idx_matches_tournament   ON Matches(tournament_id);
CREATE INDEX IF NOT EXISTS idx_matches_stadium      ON Matches(stadium_id);
CREATE INDEX IF NOT EXISTS idx_matches_home_team    ON Matches(home_team_id);
CREATE INDEX IF NOT EXISTS idx_matches_away_team    ON Matches(away_team_id);
CREATE INDEX IF NOT EXISTS idx_matches_stage        ON Matches(stage_name);

CREATE INDEX IF NOT EXISTS idx_tm_team              ON Team_Matches(team_id);
CREATE INDEX IF NOT EXISTS idx_tm_opponent          ON Team_Matches(opponent_id);
CREATE INDEX IF NOT EXISTS idx_tm_result            ON Team_Matches(result);

CREATE INDEX IF NOT EXISTS idx_pa_match             ON Player_Appearances(match_id);
CREATE INDEX IF NOT EXISTS idx_pa_team              ON Player_Appearances(team_id);
CREATE INDEX IF NOT EXISTS idx_pa_player            ON Player_Appearances(player_id);

CREATE INDEX IF NOT EXISTS idx_goals_match          ON Goals(match_id);
CREATE INDEX IF NOT EXISTS idx_goals_team           ON Goals(team_id);
CREATE INDEX IF NOT EXISTS idx_goals_player         ON Goals(player_id);
CREATE INDEX IF NOT EXISTS idx_goals_player_team    ON Goals(player_team_id);

CREATE INDEX IF NOT EXISTS idx_squads_player        ON Squads(player_id);
CREATE INDEX IF NOT EXISTS idx_part_team            ON Participations(team_id);
