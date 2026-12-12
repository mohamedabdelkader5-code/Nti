"""
FIFA World Cup Data Analytics (1930-2026)
SQL vs Python KPI Cross-Validation & Power BI Output Exporter

Compares SQLite database metrics (SQL/Database/fifa_world_cup.db) against
independent pandas calculations on Data/Cleaned/*.csv, writes:
  - Python/outputs/sql_vs_python_validation.csv
  - Python/outputs/powerbi_ready_summary.xlsx
"""

import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CLEAN_DIR = os.path.join(BASE_DIR, "Data", "Cleaned")
DB_PATH = os.path.join(BASE_DIR, "SQL", "Database", "fifa_world_cup.db")
OUT_DIR = os.path.join(BASE_DIR, "Python", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)


def main():
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"SQLite DB not found: {DB_PATH}. Run python run_all.py first.")

    conn = sqlite3.connect(DB_PATH)

    # Load cleaned CSVs directly in pandas
    tournaments = pd.read_csv(os.path.join(CLEAN_DIR, "Tournaments.csv"))
    teams = pd.read_csv(os.path.join(CLEAN_DIR, "Teams.csv"))
    stadiums = pd.read_csv(os.path.join(CLEAN_DIR, "Stadiums.csv"))
    players = pd.read_csv(os.path.join(CLEAN_DIR, "Players.csv"))
    matches = pd.read_csv(os.path.join(CLEAN_DIR, "Matches.csv"))
    participations = pd.read_csv(os.path.join(CLEAN_DIR, "Participations.csv"))
    team_matches = pd.read_csv(os.path.join(CLEAN_DIR, "Team_Matches.csv"))
    appearances = pd.read_csv(os.path.join(CLEAN_DIR, "Player_Appearances.csv"))
    goals = pd.read_csv(os.path.join(CLEAN_DIR, "Goals.csv"))

    matches["total_goals"] = matches["home_team_score"] + matches["away_team_score"]

    # SQL KPIs
    sql_row = pd.read_sql_query("""
        SELECT
            (SELECT COUNT(*) FROM Tournaments) AS total_tournaments,
            (SELECT COUNT(*) FROM Matches) AS total_matches,
            (SELECT SUM(home_team_score + away_team_score) FROM Matches) AS total_goals,
            (SELECT ROUND(AVG(home_team_score + away_team_score), 2) FROM Matches) AS avg_goals_per_match,
            (SELECT COUNT(DISTINCT team_id) FROM Participations) AS total_teams,
            (SELECT COUNT(*) FROM Participations) AS total_participations,
            (SELECT COUNT(*) FROM Players) AS total_players,
            (SELECT COUNT(*) FROM Stadiums) AS total_stadiums,
            (SELECT COUNT(*) FROM Team_Matches) AS total_team_matches,
            (SELECT COUNT(*) FROM Player_Appearances) AS total_appearances_1970_2026,
            (SELECT SUM(extra_time) FROM Matches) AS extra_time_matches,
            (SELECT SUM(penalty_shootout) FROM Matches) AS shootout_matches,
            (SELECT COUNT(*) FROM Matches WHERE attendance IS NOT NULL) AS matches_with_attendance_2026,
            (SELECT ROUND(AVG(attendance), 2) FROM Matches WHERE attendance IS NOT NULL) AS avg_attendance_2026
    """, conn).iloc[0]

    py_kpis = {
        "total_tournaments": int(len(tournaments)),
        "total_matches": int(len(matches)),
        "total_goals": int(matches["total_goals"].sum()),
        "avg_goals_per_match": round(float(matches["total_goals"].mean()), 2),
        "total_teams": int(participations["team_id"].nunique()),
        "total_participations": int(len(participations)),
        "total_players": int(len(players)),
        "total_stadiums": int(len(stadiums)),
        "total_team_matches": int(len(team_matches)),
        "total_appearances_1970_2026": int(len(appearances)),
        "extra_time_matches": int(matches["extra_time"].sum()),
        "shootout_matches": int(matches["penalty_shootout"].sum()),
        "matches_with_attendance_2026": int(matches["attendance"].notna().sum()),
        "avg_attendance_2026": round(float(matches["attendance"].dropna().mean()), 2),
    }

    rows = []
    mismatches = 0
    for metric, py_val in py_kpis.items():
        sql_val = sql_row[metric]
        sql_val = int(sql_val) if isinstance(py_val, int) else round(float(sql_val), 2)
        match = (py_val == sql_val)
        if not match:
            mismatches += 1
        rows.append({
            "KPI_Metric": metric,
            "SQL_Value": sql_val,
            "Python_Value": py_val,
            "Difference": round(float(py_val) - float(sql_val), 4),
            "Status": "MATCH" if match else "MISMATCH",
        })

    val_df = pd.DataFrame(rows)
    out_csv = os.path.join(OUT_DIR, "sql_vs_python_validation.csv")
    val_df.to_csv(out_csv, index=False, encoding="utf-8")

    # Export Power BI-ready summary workbook
    t_view = pd.read_sql_query("SELECT * FROM vw_Tournament_Summary ORDER BY year", conn)
    team_view = pd.read_sql_query("SELECT * FROM vw_Team_Performance ORDER BY wins DESC", conn)
    player_view = pd.read_sql_query("SELECT * FROM vw_Player_Career_Stats ORDER BY total_goals_all_eras DESC", conn)

    out_xlsx = os.path.join(OUT_DIR, "powerbi_ready_summary.xlsx")
    with pd.ExcelWriter(out_xlsx, engine="openpyxl") as writer:
        val_df.to_excel(writer, sheet_name="SQL_vs_Python_KPIs", index=False)
        t_view.to_excel(writer, sheet_name="Tournament_Summary", index=False)
        team_view.to_excel(writer, sheet_name="Team_Performance", index=False)
        player_view.head(500).to_excel(writer, sheet_name="Top_500_Players", index=False)

    conn.close()
    print(val_df.to_string(index=False))
    print(f"\nValidation complete: {len(val_df) - mismatches}/{len(val_df)} KPIs matched (100% agreement={mismatches == 0}).")
    print(f"Saved: {out_csv}")
    print(f"Saved: {out_xlsx}")


if __name__ == "__main__":
    main()
