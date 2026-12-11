-- ============================================================================
-- 02_Create_Tables.sql
-- Normalized 10-table relational schema with Primary Keys and Foreign Keys
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Goals;
DROP TABLE IF EXISTS Player_Appearances;
DROP TABLE IF EXISTS Team_Matches;
DROP TABLE IF EXISTS Squads;
DROP TABLE IF EXISTS Participations;
DROP TABLE IF EXISTS Matches;
DROP TABLE IF EXISTS Players;
DROP TABLE IF EXISTS Stadiums;
DROP TABLE IF EXISTS Teams;
DROP TABLE IF EXISTS Tournaments;

CREATE TABLE Tournaments (
    tournament_id   TEXT PRIMARY KEY,
    year            INTEGER NOT NULL,
    start_date      TEXT NOT NULL,
    end_date        TEXT NOT NULL,
    host_country    TEXT NOT NULL,
    winner          TEXT NOT NULL,
    count_teams     INTEGER NOT NULL
);

CREATE TABLE Teams (
    team_id             TEXT PRIMARY KEY,
    team_name           TEXT NOT NULL,
    team_code           TEXT NOT NULL,
    region_name         TEXT,
    confederation_code  TEXT NOT NULL
);

CREATE TABLE Stadiums (
    stadium_id          TEXT PRIMARY KEY,
    stadium_name        TEXT,
    city_name           TEXT,
    country_name        TEXT,
    stadium_capacity    INTEGER
);

CREATE TABLE Players (
    player_id       TEXT PRIMARY KEY,
    player_name     TEXT NOT NULL,
    birth_date      TEXT
);

CREATE TABLE Matches (
    match_id                    TEXT PRIMARY KEY,
    tournament_id               TEXT NOT NULL,
    match_date                  TEXT NOT NULL,
    stage_name                  TEXT NOT NULL,
    group_name                  TEXT,
    stadium_id                  TEXT NOT NULL,
    home_team_id                TEXT NOT NULL,
    away_team_id                TEXT NOT NULL,
    home_team_score             INTEGER NOT NULL,
    away_team_score             INTEGER NOT NULL,
    home_team_score_penalties   INTEGER,
    away_team_score_penalties   INTEGER,
    penalty_shootout            INTEGER NOT NULL CHECK (penalty_shootout IN (0, 1)),
    extra_time                  INTEGER NOT NULL CHECK (extra_time IN (0, 1)),
    attendance                  INTEGER,
    FOREIGN KEY (tournament_id) REFERENCES Tournaments(tournament_id),
    FOREIGN KEY (stadium_id)    REFERENCES Stadiums(stadium_id),
    FOREIGN KEY (home_team_id)  REFERENCES Teams(team_id),
    FOREIGN KEY (away_team_id)  REFERENCES Teams(team_id)
);

CREATE TABLE Participations (
    tournament_id   TEXT NOT NULL,
    team_id         TEXT NOT NULL,
    PRIMARY KEY (tournament_id, team_id),
    FOREIGN KEY (tournament_id) REFERENCES Tournaments(tournament_id),
    FOREIGN KEY (team_id)       REFERENCES Teams(team_id)
);

CREATE TABLE Squads (
    tournament_id   TEXT NOT NULL,
    team_id         TEXT NOT NULL,
    player_id       TEXT NOT NULL,
    shirt_number    INTEGER,
    position_name   TEXT,
    PRIMARY KEY (tournament_id, team_id, player_id),
    FOREIGN KEY (tournament_id) REFERENCES Tournaments(tournament_id),
    FOREIGN KEY (team_id)       REFERENCES Teams(team_id),
    FOREIGN KEY (player_id)     REFERENCES Players(player_id)
);

CREATE TABLE Team_Matches (
    match_id            TEXT NOT NULL,
    team_id             TEXT NOT NULL,
    opponent_id         TEXT NOT NULL,
    side                TEXT NOT NULL CHECK (side IN ('home', 'away')),
    goals_for           INTEGER NOT NULL,
    goals_against       INTEGER NOT NULL,
    penalties_for       INTEGER,
    penalties_against   INTEGER,
    result              TEXT NOT NULL CHECK (result IN ('Win', 'Draw', 'Loss')),
    shootout_result     TEXT CHECK (shootout_result IN ('Win', 'Loss') OR shootout_result IS NULL),
    PRIMARY KEY (match_id, team_id),
    FOREIGN KEY (match_id)    REFERENCES Matches(match_id),
    FOREIGN KEY (team_id)     REFERENCES Teams(team_id),
    FOREIGN KEY (opponent_id) REFERENCES Teams(team_id)
);

CREATE TABLE Player_Appearances (
    appearance_id   TEXT PRIMARY KEY,
    match_id        TEXT NOT NULL,
    team_id         TEXT NOT NULL,
    player_id       TEXT NOT NULL,
    shirt_number    INTEGER,
    position_name   TEXT,
    starter         INTEGER NOT NULL CHECK (starter IN (0, 1)),
    substitute      INTEGER NOT NULL CHECK (substitute IN (0, 1)),
    FOREIGN KEY (match_id)  REFERENCES Matches(match_id),
    FOREIGN KEY (team_id)   REFERENCES Teams(team_id),
    FOREIGN KEY (player_id) REFERENCES Players(player_id)
);

CREATE TABLE Goals (
    goal_id         TEXT PRIMARY KEY,
    match_id        TEXT NOT NULL,
    team_id         TEXT NOT NULL,
    player_id       TEXT NOT NULL,
    player_team_id  TEXT NOT NULL,
    minute_label    TEXT NOT NULL,
    own_goal        INTEGER NOT NULL CHECK (own_goal IN (0, 1)),
    penalty         INTEGER CHECK (penalty IN (0, 1) OR penalty IS NULL),
    FOREIGN KEY (match_id)       REFERENCES Matches(match_id),
    FOREIGN KEY (team_id)        REFERENCES Teams(team_id),
    FOREIGN KEY (player_id)      REFERENCES Players(player_id),
    FOREIGN KEY (player_team_id) REFERENCES Teams(team_id)
);
