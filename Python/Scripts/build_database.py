"""
FIFA World Cup Data Analytics (1930-2026)
Phase 4: SQLite Database Build, Data Import, Validation, Query Execution & ERD Generation

Creates SQL/Database/fifa_world_cup.db, executes DDL scripts (01-03), loads all 10
cleaned CSVs from Data/Cleaned/, creates Power BI views (11_PowerBI_Views.sql),
runs validation (04_Data_Validation.sql) and analytical SQL scripts (05-10),
exports query results to SQL/Results/, and generates Documentation/ERD.png.
"""

import os
import re
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CLEAN_DIR = os.path.join(BASE_DIR, "Data", "Cleaned")
SQL_DB_DIR = os.path.join(BASE_DIR, "SQL", "Database")
SQL_Q_DIR = os.path.join(BASE_DIR, "SQL", "Queries")
SQL_V_DIR = os.path.join(BASE_DIR, "SQL", "Views")
SQL_RES_DIR = os.path.join(BASE_DIR, "SQL", "Results")
DB_PATH = os.path.join(SQL_DB_DIR, "fifa_world_cup.db")
ERD_PATH = os.path.join(BASE_DIR, "Documentation", "ERD.png")

os.makedirs(SQL_RES_DIR, exist_ok=True)
os.makedirs(os.path.dirname(ERD_PATH), exist_ok=True)

# Load order respects Foreign Key dependencies (dimensions before facts)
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


def read_sql_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def split_sql_statements(sql_text: str):
    """Split a SQL script into individual executable statements."""
    lines = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("--") or not stripped:
            continue
        lines.append(line)
    cleaned = "\n".join(lines)
    stmts = [s.strip() for s in cleaned.split(";") if s.strip()]
    return stmts


def build_database():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")

    # 1. Execute DDL scripts
    for script in ["01_Create_Database.sql", "02_Create_Tables.sql"]:
        conn.executescript(read_sql_file(os.path.join(SQL_DB_DIR, script)))

    # 2. Import cleaned CSVs in FK-safe order
    print("Importing cleaned CSVs into SQLite...")
    for table_name, csv_name in LOAD_ORDER:
        csv_path = os.path.join(CLEAN_DIR, csv_name)
        if not os.path.exists(csv_path):
            raise FileNotFoundError(
                f"Missing cleaned CSV: {csv_path}. Run Python/Scripts/clean_data.py first."
            )
        df = pd.read_csv(csv_path, keep_default_na=True)
        # Convert pandas nullable integers / floats properly while preserving NULLs
        df.to_sql(table_name, conn, if_exists="append", index=False)
        cnt = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        print(f"  Loaded {table_name:<20} -> {cnt:>6,} rows")

    # 3. Create Indexes & Power BI Views
    conn.executescript(read_sql_file(os.path.join(SQL_DB_DIR, "03_Create_Relationships.sql")))
    conn.executescript(read_sql_file(os.path.join(SQL_V_DIR, "11_PowerBI_Views.sql")))
    conn.commit()

    # 4. Run Foreign Key integrity check
    fk_violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
    if fk_violations:
        raise RuntimeError(f"Foreign key violations detected: {fk_violations[:5]}")
    print("PRAGMA foreign_key_check passed with 0 violations.")

    # 5. Execute Validation & Analytical SQL Scripts and export results
    query_scripts = [
        ("04_Data_Validation", os.path.join(SQL_DB_DIR, "04_Data_Validation.sql")),
        ("05_Exploratory_Queries", os.path.join(SQL_Q_DIR, "05_Exploratory_Queries.sql")),
        ("06_Tournament_Analysis", os.path.join(SQL_Q_DIR, "06_Tournament_Analysis.sql")),
        ("07_Team_Performance", os.path.join(SQL_Q_DIR, "07_Team_Performance.sql")),
        ("08_Player_Analysis", os.path.join(SQL_Q_DIR, "08_Player_Analysis.sql")),
        ("09_Match_Analysis", os.path.join(SQL_Q_DIR, "09_Match_Analysis.sql")),
        ("10_Stadium_Analysis", os.path.join(SQL_Q_DIR, "10_Stadium_Analysis.sql")),
    ]

    print("\nExecuting SQL validation and analytical queries...")
    for prefix, path in query_scripts:
        stmts = split_sql_statements(read_sql_file(path))
        for idx, stmt in enumerate(stmts, start=1):
            df_res = pd.read_sql_query(stmt, conn)
            out_csv = os.path.join(SQL_RES_DIR, f"{prefix}_q{idx}.csv")
            df_res.to_csv(out_csv, index=False, encoding="utf-8")
            print(f"  Exported {os.path.basename(out_csv):<35} ({len(df_res)} rows)")

    # Export Power BI Views to CSV as well for direct inspection / validation
    for view_name in [
        "vw_Tournament_Summary",
        "vw_Team_Performance",
        "vw_Player_Career_Stats",
        "vw_Match_Details",
    ]:
        df_v = pd.read_sql_query(f"SELECT * FROM {view_name}", conn)
        df_v.to_csv(os.path.join(SQL_RES_DIR, f"{view_name}.csv"), index=False, encoding="utf-8")
        print(f"  Exported {view_name + '.csv':<35} ({len(df_v)} rows)")

    conn.close()
    print(f"\nSQLite database successfully built at: {DB_PATH}")


def generate_erd():
    """Generate a clean, presentation-ready ERD diagram at Documentation/ERD.png."""
    fig, ax = plt.subplots(figsize=(18, 11), dpi=200)
    fig.patch.set_facecolor("#0B162C")
    ax.set_facecolor("#0B162C")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(
        50, 96.5,
        "FIFA World Cup Data Analytics (1930–2026) — Relational Database Schema (ERD)",
        color="#D4AF37", fontsize=17, fontweight="bold", ha="center", va="center"
    )
    ax.text(
        50, 93.3,
        "10 Normalized Tables | SQLite 3 with Enforced Primary Keys & Foreign Keys",
        color="#CBD5E1", fontsize=11, ha="center", va="center"
    )

    tables = {
        "Tournaments": (5, 66, 20, 21, "#1D3557", [
            "PK tournament_id", "year", "start_date", "end_date",
            "host_country", "winner", "count_teams"
        ]),
        "Stadiums": (5, 36, 20, 19, "#1D3557", [
            "PK stadium_id", "stadium_name", "city_name",
            "country_name", "stadium_capacity"
        ]),
        "Teams": (5, 7, 20, 19, "#1D3557", [
            "PK team_id", "team_name", "team_code",
            "region_name", "confederation_code"
        ]),
        "Matches": (37, 46, 25, 36, "#132440", [
            "PK match_id", "FK tournament_id", "match_date", "stage_name",
            "group_name", "FK stadium_id", "FK home_team_id", "FK away_team_id",
            "home_team_score", "away_team_score", "penalty_shootout",
            "extra_time", "attendance (2026)"
        ]),
        "Participations": (37, 25, 22, 12, "#132440", [
            "PK,FK tournament_id", "PK,FK team_id"
        ]),
        "Team_Matches": (37, 3, 25, 18, "#132440", [
            "PK,FK match_id", "PK,FK team_id", "FK opponent_id",
            "side", "goals_for / goals_against", "result / shootout_result"
        ]),
        "Players": (75, 70, 20, 15, "#1D3557", [
            "PK player_id", "player_name", "birth_date"
        ]),
        "Squads": (74, 46, 22, 18, "#132440", [
            "PK,FK tournament_id", "PK,FK team_id", "PK,FK player_id",
            "shirt_number", "position_name"
        ]),
        "Player_Appearances": (74, 23, 22, 19, "#132440", [
            "PK appearance_id", "FK match_id", "FK team_id",
            "FK player_id", "position_name", "starter / substitute"
        ]),
        "Goals": (74, 2, 22, 18, "#132440", [
            "PK goal_id", "FK match_id", "FK team_id (credited)",
            "FK player_id", "FK player_team_id", "minute_label / own_goal / penalty"
        ]),
    }

    centers = {}
    for name, (x, y, w, h, fill, cols) in tables.items():
        box = FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.0",
            linewidth=1.5, edgecolor="#D4AF37", facecolor=fill
        )
        ax.add_patch(box)
        # Header band
        hdr = FancyBboxPatch(
            (x, y + h - 4.2), w, 4.2, boxstyle="round,pad=0.4,rounding_size=0.8",
            linewidth=1.2, edgecolor="#D4AF37", facecolor="#D4AF37"
        )
        ax.add_patch(hdr)
        ax.text(
            x + w / 2, y + h - 2.1, name,
            color="#0B162C", fontsize=10.5, fontweight="bold", ha="center", va="center"
        )
        step = (h - 5.2) / max(len(cols), 1)
        for i, col in enumerate(cols):
            cy = y + h - 5.8 - i * step
            c_color = "#2DD4BF" if col.startswith("PK") else ("#FDE68A" if col.startswith("FK") else "#E2E8F0")
            ax.text(x + 1.0, cy, col, color=c_color, fontsize=8.0, ha="left", va="center", family="monospace")
        centers[name] = (x, y, w, h)

    def connect(src, dst, color="#94A3B8"):
        sx, sy, sw, sh = centers[src]
        dx, dy, dw, dh = centers[dst]
        # Connect right edge of left box to left edge of right box when horizontally separated
        if sx + sw < dx:
            p1 = (sx + sw + 0.4, sy + sh / 2)
            p2 = (dx - 0.4, dy + dh / 2)
        elif dx + dw < sx:
            p1 = (sx - 0.4, sy + sh / 2)
            p2 = (dx + dw + 0.4, dy + dh / 2)
        else:
            p1 = (sx + sw / 2, sy - 0.4 if sy > dy else sy + sh + 0.4)
            p2 = (dx + dw / 2, dy + dh + 0.4 if sy > dy else dy - 0.4)
        ax.annotate(
            "", xy=p2, xytext=p1,
            arrowprops=dict(arrowstyle="-|>", color=color, lw=1.2, alpha=0.85, connectionstyle="arc3,rad=0.06")
        )

    # Relationships
    connect("Tournaments", "Matches", "#2DD4BF")
    connect("Tournaments", "Participations", "#2DD4BF")
    connect("Stadiums", "Matches", "#2DD4BF")
    connect("Teams", "Matches", "#2DD4BF")
    connect("Teams", "Participations", "#2DD4BF")
    connect("Teams", "Team_Matches", "#2DD4BF")
    connect("Matches", "Team_Matches", "#D4AF37")
    connect("Matches", "Player_Appearances", "#D4AF37")
    connect("Matches", "Goals", "#D4AF37")
    connect("Players", "Squads", "#F59E0B")
    connect("Players", "Player_Appearances", "#F59E0B")
    connect("Players", "Goals", "#F59E0B")

    plt.tight_layout()
    plt.savefig(ERD_PATH, dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"ERD diagram saved to: {ERD_PATH}")


if __name__ == "__main__":
    build_database()
    generate_erd()
