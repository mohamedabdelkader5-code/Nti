# Methodology & Project Design — FIFA World Cup Data Analytics (1930–2026)

## 1. Analytical Scope
This project analyzes the complete historical FIFA Men's World Cup dataset from **1930 to 2026** (23 tournament editions, 90 national teams, 209 stadiums, 9,406 players, 1,068 matches, 3,028 goals, 23,906 player appearances).

### Historical Coverage Constraints
- **Tournaments, Teams, Matches, Team_Matches, Participations, Squads, Goals**: 1930–2026 (all 23 editions).
- **Player_Appearances**: 1970–2026 only (15 editions; 1930–1966 have no appearance records).
- **Attendance**: 2026 only (104 matches; 1930–2022 have `NULL` attendance).
- **Stadium Metadata (City, Country, Capacity)**: Missing for all 16 `S26-*` 2026 stadiums (plus missing city for `S-096` and missing name for `S-190`).
- **Goals Penalty Flag**: Missing (`NULL`) for all 308 goals in `WC-2026`.
- **2026 Player Identities**: Report-derived; exact normalized names within the same national team are linked to historical IDs, while remaining 2026 IDs may require identity reconciliation for career totals.

---

## 2. Derived Metric Definitions & Formulas

| Metric | Formula | Inclusion / Exclusion Rules |
|---|---|---|
| **Win Rate (%)** | `(Wins / Matches Played) × 100` | Evaluated in `Team_Matches` where `result = 'Win'`. Penalty shootout outcomes are counted as `Draw` in `result`. Minimum threshold of **10 matches played** applied for rankings to avoid small-sample bias. |
| **Goals per Match** | `Total Goals / Total Matches` | Uses normal/extra-time match goals (`home_team_score + away_team_score`). Penalty shootout goals are excluded. |
| **Goal Difference (GD)** | `Goals For − Goals Against` | Calculated from `Team_Matches` (`SUM(goals_for) - SUM(goals_against)`). |
| **Goals per Appearance** | `Goals Scored / Appearances` | Evaluated over **1970–2026** only (where `Player_Appearances` exists). Excludes own goals (`own_goal = 0`). Minimum threshold of **5 appearances** applied for efficiency rankings. |
| **Host vs Non-Host Performance** | `Win Rate (%)` and `Avg Goals For` | A team is classified as a **Host** in a tournament if its `team_name` appears in `Tournaments.host_country` for that `tournament_id` (including co-hosts: Korea/Japan 2002; Canada/Mexico/USA 2026). |
| **Player Age at Match** | `(match_date − birth_date) / 365.25` | Calculated only where `Players.birth_date IS NOT NULL` (79 players have missing birth dates). |

---

## 3. Data Cleaning Strategy (Zero Fabrication Policy)

1. **Exact Duplicate Removal**: Remove exact duplicate rows across all 10 tables (417 total duplicates removed: `Stadiums` 1, `Players` 75, `Matches` 8, `Participations` 4, `Squads` 97, `Team_Matches` 17, `Player_Appearances` 191, `Goals` 24).
2. **Whitespace Trimming**: Strip leading and trailing spaces from all string columns across all 10 tables.
3. **Text Standardization**:
   - `Tournaments.host_country`: Fix `"mexico"` → `"Mexico"`; populate missing `WC-1966` host as `"England"` (verified historical fact).
   - `Teams.confederation_code`: Uppercase (`"uefa"` → `"UEFA"`); populate missing `T-07` (Bolivia) as `"CONMEBOL"`.
   - `Teams.region_name`: Title-case (`"europe"` → `"Europe"`); leave 6 missing regions as `NULL`/empty or explicitly documented rather than guessing arbitrary sub-regions.
   - `Matches.stage_name`: Standardize 20 casing/spacing variants into canonical stage names (`Group Stage`, `First Stage`, `Second Group Stage`, `Round of 32`, `Round of 16`, `Quarter-Finals`, `Semi-Finals`, `Third-Place Match`, `Final`, `Final Round`). Infer the 8 missing `stage_name` values from `group_name` (`Group *` → `Group Stage`; `not applicable` → lookup by match context/knockout stage or mark `"Unknown"` if ambiguous).
   - `Team_Matches.side`: Standardize to lowercase `"home"` / `"away"`; derive the 17 missing `side` values directly from `Matches.home_team_id` and `Matches.away_team_id`.
   - `Squads.position_name` & `Player_Appearances.position_name`: Standardize abbreviations (`GK` → `Goalkeeper`, `goal keeper` → `Goalkeeper`, `DF` → `Defender`, `MF` → `Midfielder`, `FW` → `Forward`, etc.) while preserving granular roles in `Player_Appearances` with Title Case.
4. **Cross-Table Consistency Fix**:
   - Match `2026-M088-AUS-EGY` has `home_team_score_penalties = 2`, `away_team_score_penalties = 4`, and `Team_Matches.shootout_result` populated (`Loss`/`Win`), but `Matches.penalty_shootout` was `0`. Update `penalty_shootout = 1` for this match so `Matches` (39) and `Team_Matches` (39) agree.
5. **Preserving True Nulls**:
   - `Matches.attendance` (1930–2022) remains `NULL` (never 0).
   - `Players.birth_date` (79 missing) remains `NULL`.
   - `Goals.penalty` (308 missing in 2026) remains `NULL`.
   - `Stadiums` missing capacity/city/country (2026 stadiums) remain `NULL`.

---

## 4. Database Design & Fan-Out Prevention
- **Engine**: SQLite (`SQL/Database/fifa_world_cup.db`) for zero-dependency execution + ANSI/SQLite DDL/DML scripts.
- **Fan-Out Prevention**: Never join `Matches` directly to both `Goals` and `Player_Appearances` in the same unaggregated query. All Power BI views (`11_PowerBI_Views.sql`) pre-aggregate fact tables at their exact grain before joining to dimensions.

---

## 5. Finalized 20 Analytical Questions Mapping

| # | Question | Primary Tables | Key Columns |
|---:|---|---|---|
| 1 | Participating teams over history (1930–2026) | `Tournaments`, `Participations` | `year`, `count_teams`, `team_id` |
| 2 | Countries hosting the most World Cups | `Tournaments` | `host_country`, `tournament_id` |
| 3 | Average goals per match across editions | `Tournaments`, `Matches` | `year`, `home_team_score`, `away_team_score` |
| 4 | Editions with highest and lowest total goals | `Tournaments`, `Matches` | `year`, `home_team_score`, `away_team_score` |
| 5 | National teams with most World Cup wins | `Team_Matches`, `Teams` | `team_name`, `result` |
| 6 | National teams with highest win rates (min 10 matches) | `Team_Matches`, `Teams` | `team_name`, `result` |
| 7 | National teams with most total goals scored | `Team_Matches`, `Teams` | `team_name`, `goals_for` |
| 8 | Host vs Non-Host team performance | `Tournaments`, `Matches`, `Team_Matches`, `Teams` | `host_country`, `team_name`, `result`, `goals_for` |
| 9 | Teams with strongest historical goal difference | `Team_Matches`, `Teams` | `team_name`, `goals_for`, `goals_against` |
| 10 | Performance of top national teams over time | `Tournaments`, `Matches`, `Team_Matches`, `Teams` | `year`, `team_name`, `result`, `goals_for` |
| 11 | Editions with highest scoring averages | `Tournaments`, `Matches` | `year`, `home_team_score`, `away_team_score` |
| 12 | Match stages producing highest goals & avg goals | `Matches` | `stage_name`, `home_team_score`, `away_team_score` |
| 13 | Distribution of match results (Win/Draw/Loss) | `Team_Matches`, `Matches` | `result`, `home_team_score`, `away_team_score` |
| 14 | Frequency of extra time and penalty shootouts | `Matches`, `Tournaments` | `extra_time`, `penalty_shootout`, `year` |
| 15 | Top goal scorers in World Cup history (excl. own goals) | `Goals`, `Players`, `Teams` | `player_name`, `own_goal`, `goal_id` |
| 16 | Players with most appearances (1970–2026) | `Player_Appearances`, `Players`, `Teams` | `player_name`, `appearance_id` |
| 17 | Players with highest goals per appearance (min 5 apps, 1970–2026) | `Player_Appearances`, `Goals`, `Players` | `player_name`, `appearance_id`, `goal_id` |
| 18 | Player age vs participation & scoring (where birth_date valid) | `Player_Appearances`, `Goals`, `Matches`, `Players` | `birth_date`, `match_date` |
| 19 | Stadiums hosting the most World Cup matches | `Matches`, `Stadiums` | `stadium_name`, `city_name`, `country_name` |
| 20 | Attendance variation across stages in 2026 | `Matches`, `Stadiums` | `stage_name`, `attendance`, `tournament_id` |
