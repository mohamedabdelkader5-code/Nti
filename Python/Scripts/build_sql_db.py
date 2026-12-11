"""
Build SQLite database SQL/Database/fifa_world_cup.db from Data/Cleaned/*.csv,
execute all DDL, validation, view, and analytical SQL scripts, and export
validation & query results to SQL/Queries/query_results_summary.txt.
"""

import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CLEAN_DIR = os.path.join(BASE_DIR, "Data", "Cleaned")
DB_PATH = os.path.join(BASE_DIR, "SQL", "Database", "fifa_world_cup.db")
SQL_DB_DIR = os.path.join(BASE_DIR, "SQL", "Database")
SQL_Q_DIR = os.path.join(BASE_DIR, "SQL", "Queries")
SQL_V_DIR = os.path.join(BASE_DIR, "SQL", "Views")
OUT_SUMMARY = os.path.join(SQL_Q_DIR, "query_results_summary.txt")

LOAD_ORDER = [
    ("Tournaments", "Tournaments.csv"),
    ("Teams", "Teams.csv"),
    ("Stadiums", "Stadiums.csv"),
    ("Players", "Players.csv"),
    ("Matches", "Matches.csv"),
    ("Participations", "Participations.csv"),
    ("Squads", "Squads.csv"),
    ("Team_Matches", "Team_Matches.csv"),
    ("Player_Appearances", "Player_Appearances.csv"),
    ("Goals", "Goals.csv"),
]


def exec_sql_file(conn: sqlite3.Connection, path: str, capture: bool = False):
    with open(path, "r", encoding="utf-8") as f:
        sql = f.read()
    if not capture:
        conn.executescript(sql)
        return []
    # Split statements for SELECT capture
    results = []
    stmts = [s.strip() for s in sql.split(";") if s.strip()]
    cur = conn.cursor()
    for stmt in stmts:
        # skip pure comments
        lines = [ln for ln in stmt.splitlines() if not ln.strip().startswith("--") and ln.strip()]
        if not lines:
            continue
        cur.execute(stmt)
        if cur.description:
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            results.append((stmt[:120].replace("\n", " "), pd.DataFrame(rows, columns=cols)))
    return results


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")

    # 1. Run DDL scripts
    for script in ["01_Create_Database.sql", "02_Create_Tables.sql"]:
        exec_sql_file(conn, os.path.join(SQL_DB_DIR, script))

    # 2. Load cleaned CSVs in FK-safe order
    for table, fname in LOAD_ORDER:
        df = pd.read_csv(os.path.join(CLEAN_DIR, fname))
        df.to_sql(table, conn, if_exists="append", index=False)

    # 3. Create indexes & Power BI views
    exec_sql_file(conn, os.path.join(SQL_DB_DIR, "03_Create_Relationships.sql"))
    exec_sql_file(conn, os.path.join(SQL_V_DIR, "11_PowerBI_Views.sql"))

    # 4. Run validation & all analytical query scripts, capturing results
    query_scripts = [
        os.path.join(SQL_DB_DIR, "04_Data_Validation.sql"),
        os.path.join(SQL_Q_DIR, "05_Exploratory_Queries.sql"),
        os.path.join(SQL_Q_DIR, "06_Tournament_Analysis.sql"),
        os.path.join(SQL_Q_DIR, "07_Team_Performance.sql"),
        os.path.join(SQL_Q_DIR, "08_Player_Analysis.sql"),
        os.path.join(SQL_Q_DIR, "09_Match_Analysis.sql"),
        os.path.join(SQL_Q_DIR, "10_Stadium_Analysis.sql"),
    ]

    with open(OUT_SUMMARY, "w", encoding="utf-8") as out:
        for path in query_scripts:
            out.write(f"\n{'='*80}\nFILE: {os.path.basename(path)}\n{'='*80}\n")
            res_list = exec_sql_file(conn, path, capture=True)
            for idx, (preview, df_res) in enumerate(res_list, 1):
                out.write(f"\n--- Result {idx}: {preview} ---\n")
                out.write(df_res.to_string(index=False))
                out.write("\n")

    conn.commit()
    conn.close()
    print(f"SQLite database built at {DB_PATH}")
    print(f"Validation & query results saved to {OUT_SUMMARY}")


if __name__ == "__main__":
    main()
