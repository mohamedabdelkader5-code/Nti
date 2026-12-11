# Power BI Dashboard Specification — FIFA World Cup Data Analytics (1930–2026)

> **Note:** Power BI Desktop is not installed in the current execution environment, so a `.pbix` file could not be natively generated. All model-ready CSVs (`Data/Cleaned/`), pre-aggregated SQLite views (`SQL/Views/11_PowerBI_Views.sql`), DAX measures (`PowerBI/DAX_Measures/FIFA_DAX_Measures.dax`), and complete page-by-page build specifications are provided below.

---

## 1. Visual Identity & Theme
- **Primary Background**: Dark Navy Blue (`#0B162C`)
- **Card / Visual Background**: Slate Navy (`#132440`)
- **Primary Text**: Crisp White (`#FFFFFF`) & Muted Ice (`#CBD5E1`)
- **Accent Color**: Championship Gold (`#D4AF37`) & Secondary Teal (`#2DD4BF`)
- **Typography**: `Segoe UI` (Headers: Bold 16–20pt; KPIs: Bold 28pt Gold; Labels: 10–11pt)

---

## 2. Data Model & Relationships
Import the cleaned tables from `Data/Cleaned/` (or connect to `SQL/Database/fifa_world_cup.db` via SQLite ODBC):
- **Dimensions**: `Tournaments` (`tournament_id`), `Teams` (`team_id`), `Stadiums` (`stadium_id`), `Players` (`player_id`)
- **Facts / Bridges**: `Participations`, `Matches`, `Team_Matches`, `Goals`, `Player_Appearances`, `Squads`
- **Active Relationships**:
  - `Tournaments[tournament_id]` 1 → * `Matches[tournament_id]`
  - `Tournaments[tournament_id]` 1 → * `Participations[tournament_id]`
  - `Stadiums[stadium_id]` 1 → * `Matches[stadium_id]`
  - `Teams[team_id]` 1 → * `Team_Matches[team_id]`
  - `Matches[match_id]` 1 → * `Team_Matches[match_id]`
  - `Matches[match_id]` 1 → * `Goals[match_id]`
  - `Players[player_id]` 1 → * `Goals[player_id]`
  - `Players[player_id]` 1 → * `Player_Appearances[player_id]`
- **Role-Playing / Inactive**: `Matches[home_team_id]`, `Matches[away_team_id]`, `Goals[player_team_id]` (inactive, activated via `USERELATIONSHIP` when needed).

---

## 3. Dashboard Pages (5 Pages)

### Page 1 — World Cup Overview
- **Top KPI Cards**: `Total Tournaments` (23), `Total Matches` (1,068), `Total Goals`, `Average Goals per Match`, `Total Teams` (90), `Total Players` (9,406)
- **Visuals**:
  1. *Line + Column Chart*: `Total Goals` & `Average Goals per Match` by `Tournaments[year]`
  2. *Area / Line Chart*: `Tournaments[count_teams]` over `Tournaments[year]` (13 → 16 → 24 → 32 → 48)
  3. *Table / Matrix*: Tournament Timeline (`Year`, `Host Country`, `Winner`, `Teams`, `Matches`, `Total Goals`)
- **Slicers**: `Tournaments[year]` range slider, `Teams[confederation_code]`

### Page 2 — Team Performance
- **Top KPI Cards**: `Most Successful Team`, `Highest Scoring Team`, `Team Wins`, `Team Win Rate %`, `Team Goal Difference`
- **Visuals**:
  1. *Horizontal Bar Chart*: Top 15 Teams by `Team Wins`
  2. *Horizontal Bar Chart*: Top 15 Teams by `Team Win Rate %` (visual-level filter: `Team Matches Played >= 10`)
  3. *Scatter Plot*: `Team Goals For` (X) vs `Team Goals Against` (Y), sized by `Team Matches Played`
  4. *Clustered Bar Chart*: Host vs Non-Host `Team Win Rate %` and `Avg Goals For`
  5. *Line Chart*: Selected Team `Win Rate %` / `Goals For` across `Tournaments[year]`
- **Slicers**: `Teams[team_name]`, `Teams[confederation_code]`

### Page 3 — Player Statistics
- **Coverage Banner**: *"Note: Player Appearances cover 1970–2026 only. Goals cover 1930–2026. 2026 player IDs are report-derived."*
- **Top KPI Cards**: `Leading Goal Scorer`, `Player Goals (All Eras)`, `Player Appearances (1970-2026)`, `Goals per Appearance (1970-2026)`
- **Visuals**:
  1. *Horizontal Bar Chart*: Top 15 Goal Scorers (`Player Goals (All Eras)`)
  2. *Horizontal Bar Chart*: Top 15 Players by `Player Appearances (1970-2026)`
  3. *Horizontal Bar Chart*: Top 15 Players by `Goals per Appearance (1970-2026)` (filter: `Appearances >= 5`)
  4. *Column Chart*: Appearances by Player Age Group (`Under 21`, `21-24`, `25-28`, `29-32`, `33+`, excluding NULL `birth_date`)

### Page 4 — Match and Goal Analysis
- **Top KPI Cards**: `Total Matches`, `Total Goals`, `Extra Time Matches` (`Extra Time %`), `Penalty Shootout Matches` (`Penalty Shootout %`)
- **Visuals**:
  1. *Horizontal Bar Chart*: `Total Goals` & `Average Goals per Match` by `Matches[stage_name]`
  2. *Donut Chart*: Match Result Distribution (`Win`, `Draw`, `Loss` / `Home Win`, `Away Win`, `Draw`)
  3. *Stacked Column Chart*: `Extra Time Matches` & `Penalty Shootout Matches` by `Tournaments[year]`
  4. *Histogram / Column Chart*: Distribution of Total Goals per Match (0, 1, 2, 3, 4, 5+)

### Page 5 — Stadium and Attendance
- **Coverage Banner**: *"Note: Attendance data is available ONLY for WC-2026 (104 matches). Historical 1930–2022 attendance is not present in the dataset."*
- **Top KPI Cards**: `Total Stadiums` (209), `Total Attendance (2026)`, `Average Attendance (2026)`
- **Visuals**:
  1. *Horizontal Bar Chart*: Top 15 Stadiums by `Total Matches` hosted
  2. *Column Chart*: `Average Attendance (2026)` by `Matches[stage_name]` (filtered to `WC-2026`)
  3. *Table*: Stadium Directory (`Stadium Name`, `City`, `Country`, `Capacity`, `Matches Hosted`)
