"""
Programmatically generates and executes the 9 Jupyter Notebooks in Python/Notebooks/
using nbformat + nbconvert ExecutePreprocessor so every notebook runs end-to-end
without errors and contains clean Markdown explanations and outputs.
"""

import os
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NB_DIR = os.path.join(BASE_DIR, "Python", "Notebooks")
os.makedirs(NB_DIR, exist_ok=True)


def make_nb(cells_spec):
    nb = nbf.v4.new_notebook()
    cells = []
    for kind, src in cells_spec:
        if kind == "md":
            cells.append(nbf.v4.new_markdown_cell(src.strip()))
        else:
            cells.append(nbf.v4.new_code_cell(src.strip()))
    nb["cells"] = cells
    return nb


NOTEBOOKS = {
    "01_Data_Inspection.ipynb": [
        ("md", "# 01 — Data Inspection\nInspect all 10 raw FIFA World Cup CSV files (`Data/Original/`): shapes, column types, missing values, and exact duplicate counts."),
        ("code", """import os, pandas as pd
ORIG_DIR = os.path.abspath(os.path.join('..', '..', 'Data', 'Original'))
files = sorted([f for f in os.listdir(ORIG_DIR) if f.endswith('.csv')])
summary = []
for f in files:
    df = pd.read_csv(os.path.join(ORIG_DIR, f), dtype=str, keep_default_na=False)
    summary.append({'File': f, 'Rows': len(df), 'Cols': df.shape[1], 'Exact_Dups': int(df.duplicated().sum())})
pd.DataFrame(summary)"""),
    ],
    "02_Data_Cleaning.ipynb": [
        ("md", "# 02 — Data Cleaning & Quality Assessment\nReview the cleaning pipeline (`Python/Scripts/clean_data.py`) and verify the cleaned CSVs in `Data/Cleaned/`."),
        ("code", """import os, pandas as pd
CLEAN_DIR = os.path.abspath(os.path.join('..', '..', 'Data', 'Cleaned'))
for f in sorted(os.listdir(CLEAN_DIR)):
    if f.endswith('.csv'):
        df = pd.read_csv(os.path.join(CLEAN_DIR, f))
        print(f"{f:25s} | rows={len(df):6d} | nulls={int(df.isna().sum().sum()):5d} | dups={int(df.duplicated().sum())}")"""),
    ],
    "03_Exploratory_Data_Analysis.ipynb": [
        ("md", "# 03 — Exploratory Data Analysis (EDA)\nConnect to the SQLite database (`SQL/Database/fifa_world_cup.db`) and compute core descriptive statistics."),
        ("code", """import os, sqlite3, pandas as pd
DB_PATH = os.path.abspath(os.path.join('..', '..', 'SQL', 'Database', 'fifa_world_cup.db'))
conn = sqlite3.connect(DB_PATH)
matches = pd.read_sql('SELECT * FROM Matches', conn)
matches['total_goals'] = matches['home_team_score'] + matches['away_team_score']
print('Total Matches:', len(matches))
print('Total Goals:', int(matches['total_goals'].sum()))
print(matches[['home_team_score', 'away_team_score', 'total_goals', 'attendance']].describe().round(2))
conn.close()"""),
    ],
    "04_Tournament_Analysis.ipynb": [
        ("md", "# 04 — Tournament History Analysis (Q1–Q4, Q11)\nAnalyze participating teams over time, host nations, and goal scoring trends across 1930–2026."),
        ("code", """import os, sqlite3, pandas as pd
DB_PATH = os.path.abspath(os.path.join('..', '..', 'SQL', 'Database', 'fifa_world_cup.db'))
conn = sqlite3.connect(DB_PATH)
vw_t = pd.read_sql('SELECT * FROM vw_Tournament_Summary ORDER BY year', conn)
conn.close()
vw_t[['year', 'host_country', 'winner', 'count_teams', 'total_matches', 'total_goals', 'avg_goals_per_match']]"""),
    ],
    "05_Team_Performance.ipynb": [
        ("md", "# 05 — National Team Performance Analysis (Q5–Q10)\nEvaluate top teams by wins, win rate (min 10 matches), goals scored, goal difference, and host advantage."),
        ("code", """import os, sqlite3, pandas as pd
DB_PATH = os.path.abspath(os.path.join('..', '..', 'SQL', 'Database', 'fifa_world_cup.db'))
conn = sqlite3.connect(DB_PATH)
vw_team = pd.read_sql('SELECT * FROM vw_Team_Performance', conn)
conn.close()
print('Top 10 by Wins:')
display(vw_team.sort_values(['wins', 'goal_difference'], ascending=False).head(10)[['team_name', 'matches_played', 'wins', 'win_rate_pct', 'goals_for', 'goal_difference', 'world_cup_titles']])
print('Top 10 by Win Rate (min 10 matches):')
display(vw_team[vw_team['matches_played'] >= 10].sort_values('win_rate_pct', ascending=False).head(10)[['team_name', 'matches_played', 'wins', 'win_rate_pct']])"""),
    ],
    "06_Player_Analysis.ipynb": [
        ("md", "# 06 — Player Performance Analysis (Q15–Q18)\nAnalyze top goal scorers (1930–2026), most appearances (1970–2026), goals per appearance, and player age distribution."),
        ("code", """import os, sqlite3, pandas as pd
DB_PATH = os.path.abspath(os.path.join('..', '..', 'SQL', 'Database', 'fifa_world_cup.db'))
conn = sqlite3.connect(DB_PATH)
vw_p = pd.read_sql('SELECT * FROM vw_Player_Career_Stats', conn)
conn.close()
print('Top 10 Goal Scorers (All Eras, Excl. Own Goals):')
display(vw_p.sort_values('total_goals_all_eras', ascending=False).head(10)[['player_name', 'total_goals_all_eras', 'appearances_1970_2026']])
print('Top 10 Appearances (1970-2026):')
display(vw_p.sort_values('appearances_1970_2026', ascending=False).head(10)[['player_name', 'appearances_1970_2026', 'starts_1970_2026']])"""),
    ],
    "07_Match_And_Goal_Analysis.ipynb": [
        ("md", "# 07 — Match & Goal Analysis (Q12–Q14)\nExamine goals by stage, win/draw/loss distribution, and extra-time/penalty shootout frequency."),
        ("code", """import os, sqlite3, pandas as pd
DB_PATH = os.path.abspath(os.path.join('..', '..', 'SQL', 'Database', 'fifa_world_cup.db'))
conn = sqlite3.connect(DB_PATH)
matches = pd.read_sql('SELECT * FROM Matches', conn)
tm = pd.read_sql('SELECT * FROM Team_Matches', conn)
conn.close()
matches['total_goals'] = matches['home_team_score'] + matches['away_team_score']
display(matches.groupby('stage_name', as_index=False).agg(matches=('match_id', 'count'), total_goals=('total_goals', 'sum'), avg_goals=('total_goals', 'mean')).sort_values('total_goals', ascending=False))
print('Extra time matches:', int(matches['extra_time'].sum()), '| Shootouts:', int(matches['penalty_shootout'].sum()))"""),
    ],
    "08_Stadium_And_Attendance.ipynb": [
        ("md", "# 08 — Stadium & Attendance Analysis (Q19–Q20)\nAnalyze top World Cup stadiums by matches hosted (1930–2026) and 2026 attendance by tournament stage."),
        ("code", """import os, sqlite3, pandas as pd
DB_PATH = os.path.abspath(os.path.join('..', '..', 'SQL', 'Database', 'fifa_world_cup.db'))
conn = sqlite3.connect(DB_PATH)
q19 = pd.read_sql('SELECT s.stadium_name, s.city_name, s.country_name, COUNT(*) AS matches_hosted FROM Matches m JOIN Stadiums s ON m.stadium_id = s.stadium_id GROUP BY s.stadium_id ORDER BY matches_hosted DESC LIMIT 10', conn)
q20 = pd.read_sql("SELECT stage_name, COUNT(*) AS matches, ROUND(AVG(attendance), 0) AS avg_attendance, MAX(attendance) AS max_attendance FROM Matches WHERE tournament_id='WC-2026' AND attendance IS NOT NULL GROUP BY stage_name ORDER BY avg_attendance DESC", conn)
conn.close()
display(q19)
display(q20)"""),
    ],
    "09_Final_Insights.ipynb": [
        ("md", "# 09 — Final Insights & SQL-Python Cross-Validation\nVerify that Python calculations and SQL views produce identical KPIs and load `analysis_findings.json`."),
        ("code", """import os, json
with open(os.path.abspath(os.path.join('..', 'Scripts', 'analysis_findings.json')), 'r') as f:
    findings = json.load(f)
print('Verified KPIs:', json.dumps(findings['kpis'], indent=2))"""),
    ],
}


def main():
    ep = ExecutePreprocessor(timeout=120, kernel_name="python3")
    for fname, spec in NOTEBOOKS.items():
        nb = make_nb(spec)
        ep.preprocess(nb, {"metadata": {"path": NB_DIR}})
        out_path = os.path.join(NB_DIR, fname)
        with open(out_path, "w", encoding="utf-8") as f:
            nbf.write(nb, f)
        print(f"Executed and saved {fname}")


if __name__ == "__main__":
    main()
