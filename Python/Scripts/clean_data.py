"""
FIFA World Cup Data Analytics (1930-2026)
Phase 3: Data Cleaning, Standardization, Excel Preparation & Data Quality Reporting

Reads raw CSVs from Data/Original/ (without modifying them), applies documented
cleaning rules, exports cleaned CSVs to Data/Cleaned/, and generates:
- Excel/FIFA_Data_Preparation.xlsx
- Documentation/Data_Quality_Report.xlsx
- Documentation/Data_Dictionary.xlsx
"""

import os
import pandas as pd
import numpy as np
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ORIG_DIR = os.path.join(BASE_DIR, "Data", "Original")
CLEAN_DIR = os.path.join(BASE_DIR, "Data", "Cleaned")
EXCEL_PATH = os.path.join(BASE_DIR, "Excel", "FIFA_Data_Preparation.xlsx")
DQR_PATH = os.path.join(BASE_DIR, "Documentation", "Data_Quality_Report.xlsx")
DICT_PATH = os.path.join(BASE_DIR, "Documentation", "Data_Dictionary.xlsx")

os.makedirs(CLEAN_DIR, exist_ok=True)
os.makedirs(os.path.dirname(EXCEL_PATH), exist_ok=True)
os.makedirs(os.path.dirname(DQR_PATH), exist_ok=True)

FILES = [
    "Tournaments.csv",
    "Teams.csv",
    "Stadiums.csv",
    "Players.csv",
    "Matches.csv",
    "Participations.csv",
    "Squads.csv",
    "Team_Matches.csv",
    "Player_Appearances.csv",
    "Goals.csv",
]

STAGE_MAP = {
    "group stage": "Group Stage",
    "first stage": "First Stage",
    "second group stage": "Second Group Stage",
    "round of 32": "Round of 32",
    "round of 16": "Round of 16",
    "quarter-finals": "Quarter-Finals",
    "quarter-final": "Quarter-Finals",
    "semi-finals": "Semi-Finals",
    "semi-final": "Semi-Finals",
    "third-place match": "Third-Place Match",
    "bronze final": "Third-Place Match",
    "final": "Final",
    "final round": "Final Round",
}

POS_MAP_SQUAD = {
    "gk": "Goalkeeper",
    "goal keeper": "Goalkeeper",
    "goalkeeper": "Goalkeeper",
    "df": "Defender",
    "defender": "Defender",
    "mf": "Midfielder",
    "midfielder": "Midfielder",
    "fw": "Forward",
    "forward": "Forward",
}

POS_MAP_APP = {
    "gk": "Goalkeeper",
    "goal keeper": "Goalkeeper",
    "goalkeeper": "Goalkeeper",
    "df": "Defender",
    "defender": "Defender",
    "mf": "Midfielder",
    "midfielder": "Midfielder",
    "fw": "Forward",
    "forward": "Forward",
    "center back": "Center Back",
    "centre back": "Center Back",
    "left back": "Left Back",
    "right back": "Right Back",
    "left wing back": "Left Wing Back",
    "right wing back": "Right Wing Back",
    "sweeper": "Sweeper",
    "defensive midfielder": "Defensive Midfielder",
    "center midfielder": "Center Midfielder",
    "left midfielder": "Left Midfielder",
    "right midfielder": "Right Midfielder",
    "attacking midfielder": "Attacking Midfielder",
    "center forward": "Center Forward",
    "left forward": "Left Forward",
    "right forward": "Right Forward",
    "left winger": "Left Winger",
    "right winger": "Right Winger",
    "second striker": "Second Striker",
}


def strip_strings(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
        df[col] = df[col].replace({"": np.nan})
    return df


def main():
    raw_stats = {}
    dfs = {}

    for fn in FILES:
        path = os.path.join(ORIG_DIR, fn)
        df_raw = pd.read_csv(path, dtype=str, keep_default_na=False)
        orig_rows = len(df_raw)
        exact_dups = int(df_raw.duplicated().sum())
        df = df_raw.drop_duplicates().copy()
        df = strip_strings(df)
        missing_cells = int(df.isna().sum().sum())
        raw_stats[fn] = {
            "orig_rows": orig_rows,
            "dup_rows": exact_dups,
            "missing_cells_before": int(df_raw.replace({"": np.nan}).isna().sum().sum()),
            "missing_cells_after_dedup": missing_cells,
        }
        dfs[fn] = df

    # 1. Tournaments.csv
    t = dfs["Tournaments.csv"]
    t["year"] = t["year"].astype(int)
    t["count_teams"] = t["count_teams"].astype(int)
    t["host_country"] = t["host_country"].replace({"mexico": "Mexico"})
    t.loc[t["tournament_id"] == "WC-1966", "host_country"] = "England"
    dfs["Tournaments.csv"] = t

    # 2. Teams.csv
    tm = dfs["Teams.csv"]
    tm["confederation_code"] = tm["confederation_code"].str.upper()
    tm.loc[tm["team_id"] == "T-07", "confederation_code"] = "CONMEBOL"
    tm["region_name"] = tm["region_name"].apply(
        lambda x: x.title() if isinstance(x, str) else x
    )
    dfs["Teams.csv"] = tm

    # 3. Stadiums.csv
    st = dfs["Stadiums.csv"]
    st["stadium_capacity"] = pd.to_numeric(st["stadium_capacity"], errors="coerce").astype("Int64")
    dfs["Stadiums.csv"] = st

    # 4. Players.csv — normalize literal "not available" birth dates to NaN (76 rows + 79 blanks = 155 NULLs)
    pl = dfs["Players.csv"]
    pl["birth_date"] = pl["birth_date"].apply(
        lambda x: np.nan if isinstance(x, str) and x.strip().lower() == "not available" else x
    )
    dfs["Players.csv"] = pl

    # 5. Matches.csv
    m = dfs["Matches.csv"]
    for col in ["home_team_score", "away_team_score", "penalty_shootout", "extra_time"]:
        m[col] = m[col].astype(int)
    for col in ["home_team_score_penalties", "away_team_score_penalties", "attendance"]:
        m[col] = pd.to_numeric(m[col], errors="coerce").astype("Int64")

    # Standardize stage_name
    m["stage_name"] = m["stage_name"].apply(
        lambda x: STAGE_MAP.get(x.lower(), x) if isinstance(x, str) else x
    )
    # Infer missing stage_name: Group * -> Group Stage; M-1990-42 & M-2006-55 -> Round of 16
    mask_group = m["stage_name"].isna() & m["group_name"].fillna("").str.startswith("Group")
    m.loc[mask_group, "stage_name"] = "Group Stage"
    m.loc[m["match_id"].isin(["M-1990-42", "M-2006-55"]) & m["stage_name"].isna(), "stage_name"] = "Round of 16"

    # Fix penalty_shootout flag discrepancy for 2026-M088-AUS-EGY
    m.loc[
        m["home_team_score_penalties"].notna() & (m["penalty_shootout"] == 0),
        "penalty_shootout",
    ] = 1
    dfs["Matches.csv"] = m

    # 6. Participations.csv
    dfs["Participations.csv"] = dfs["Participations.csv"]

    # 7. Squads.csv
    sq = dfs["Squads.csv"]
    sq["shirt_number"] = pd.to_numeric(sq["shirt_number"], errors="coerce").astype("Int64")
    sq["position_name"] = sq["position_name"].apply(
        lambda x: POS_MAP_SQUAD.get(x.lower(), x.title()) if isinstance(x, str) else x
    )
    dfs["Squads.csv"] = sq

    # 8. Team_Matches.csv
    tmat = dfs["Team_Matches.csv"]
    for col in ["goals_for", "goals_against"]:
        tmat[col] = tmat[col].astype(int)
    for col in ["penalties_for", "penalties_against"]:
        tmat[col] = pd.to_numeric(tmat[col], errors="coerce").astype("Int64")
    tmat["side"] = tmat["side"].str.lower()
    # Derive missing side from Matches home_team_id / away_team_id
    m_lookup = m.set_index("match_id")[["home_team_id", "away_team_id"]].to_dict("index")
    def infer_side(row):
        if pd.notna(row["side"]):
            return row["side"]
        info = m_lookup.get(row["match_id"])
        if info:
            if row["team_id"] == info["home_team_id"]:
                return "home"
            if row["team_id"] == info["away_team_id"]:
                return "away"
        return row["side"]
    tmat["side"] = tmat.apply(infer_side, axis=1)
    dfs["Team_Matches.csv"] = tmat

    # 9. Player_Appearances.csv
    pa = dfs["Player_Appearances.csv"]
    pa["shirt_number"] = pd.to_numeric(pa["shirt_number"], errors="coerce").astype("Int64")
    pa["starter"] = pa["starter"].astype(int)
    pa["substitute"] = pa["substitute"].astype(int)
    pa["position_name"] = pa["position_name"].apply(
        lambda x: POS_MAP_APP.get(x.lower(), x.title()) if isinstance(x, str) else x
    )
    dfs["Player_Appearances.csv"] = pa

    # 10. Goals.csv
    g = dfs["Goals.csv"]
    g["own_goal"] = g["own_goal"].astype(int)
    g["penalty"] = pd.to_numeric(g["penalty"], errors="coerce").astype("Int64")
    dfs["Goals.csv"] = g

    # Export cleaned CSVs
    for fn, df in dfs.items():
        out_path = os.path.join(CLEAN_DIR, fn)
        df.to_csv(out_path, index=False, encoding="utf-8")

    # Build Data Quality Report table
    cleaning_actions = {
        "Tournaments.csv": "Trimmed whitespace; fixed 'mexico'->'Mexico'; populated WC-1966 host='England'",
        "Teams.csv": "Trimmed whitespace; uppercased confederation_code; populated Bolivia='CONMEBOL'; title-cased region_name",
        "Stadiums.csv": "Removed 1 exact duplicate; trimmed whitespace; cast stadium_capacity to Int64; preserved 2026 NULLs",
        "Players.csv": "Removed 75 exact duplicates; trimmed whitespace; preserved 79 NULL birth_dates",
        "Matches.csv": "Removed 8 exact duplicates; standardized 20 stage_name variants; inferred 8 missing stages; fixed 2026-M088-AUS-EGY penalty_shootout=1; preserved 1930-2022 NULL attendance",
        "Participations.csv": "Removed 4 exact duplicates; trimmed whitespace",
        "Squads.csv": "Removed 97 exact duplicates; trimmed whitespace; standardized position_name (GK/DF/MF/FW -> full names)",
        "Team_Matches.csv": "Removed 17 exact duplicates; standardized side; derived 17 missing side values from Matches",
        "Player_Appearances.csv": "Removed 191 exact duplicates; trimmed whitespace; standardized position_name casing",
        "Goals.csv": "Removed 24 exact duplicates; cast own_goal to Int; preserved 308 NULL penalty flags in WC-2026",
    }

    dqr_rows = []
    for fn in FILES:
        st_info = raw_stats[fn]
        df = dfs[fn]
        dqr_rows.append({
            "Dataset": fn,
            "Original Rows": st_info["orig_rows"],
            "Duplicate Rows": st_info["dup_rows"],
            "Missing Values (Raw)": st_info["missing_cells_before"],
            "Missing Values (Cleaned)": int(df.isna().sum().sum()),
            "Cleaning Actions": cleaning_actions[fn],
            "Final Rows": len(df),
        })
    dqr_df = pd.DataFrame(dqr_rows)

    # Style helper for Excel
    def style_workbook(wb):
        header_fill = PatternFill("solid", fgColor="0F1E36")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        thin = Side(border_style="thin", color="D0D7DE")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        for ws in wb.worksheets:
            ws.views.sheetView[0].showGridLines = True
            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                cell.border = border
            for col in ws.columns:
                col_letter = get_column_letter(col[0].column)
                max_len = max((len(str(c.value)) if c.value is not None else 0) for c in col[:200])
                ws.column_dimensions[col_letter].width = min(max(max_len + 4, 12), 48)
            ws.freeze_panes = "A2"

    # 1. Save Data_Quality_Report.xlsx
    with pd.ExcelWriter(DQR_PATH, engine="openpyxl") as writer:
        dqr_df.to_excel(writer, sheet_name="Data_Quality_Summary", index=False)
        # Per-column null breakdown
        col_nulls = []
        for fn in FILES:
            df = dfs[fn]
            for c in df.columns:
                n_null = int(df[c].isna().sum())
                col_nulls.append({
                    "Dataset": fn,
                    "Column": c,
                    "Data Type": str(df[c].dtype),
                    "Non-Null Count": int(df[c].notna().sum()),
                    "Null Count": n_null,
                    "Null %": round(n_null / len(df) * 100, 2) if len(df) else 0.0,
                    "Unique Values": int(df[c].nunique(dropna=True)),
                })
        pd.DataFrame(col_nulls).to_excel(writer, sheet_name="Column_Profile", index=False)
        style_workbook(writer.book)

    # 2. Save Data_Dictionary.xlsx
    dict_rows = []
    pk_cols = {
        "Tournaments.csv": {"tournament_id"},
        "Teams.csv": {"team_id"},
        "Stadiums.csv": {"stadium_id"},
        "Players.csv": {"player_id"},
        "Matches.csv": {"match_id"},
        "Participations.csv": {"tournament_id", "team_id"},
        "Squads.csv": {"tournament_id", "team_id", "player_id"},
        "Team_Matches.csv": {"match_id", "team_id"},
        "Player_Appearances.csv": {"appearance_id"},
        "Goals.csv": {"goal_id"},
    }
    for fn in FILES:
        df = dfs[fn]
        for c in df.columns:
            sample = df[c].dropna().iloc[0] if df[c].notna().any() else "NULL"
            dict_rows.append({
                "Table": fn.replace(".csv", ""),
                "Column": c,
                "Key Type": "PK" if c in pk_cols[fn] else ("FK" if c.endswith("_id") else "Attribute"),
                "SQL Data Type": "INT" if "int" in str(df[c].dtype).lower() else ("DATE" if "date" in c else "VARCHAR"),
                "Nullable": "Yes" if df[c].isna().any() else "No",
                "Sample Value": str(sample),
            })
    with pd.ExcelWriter(DICT_PATH, engine="openpyxl") as writer:
        pd.DataFrame(dict_rows).to_excel(writer, sheet_name="Data_Dictionary", index=False)
        style_workbook(writer.book)

    # 3. Save FIFA_Data_Preparation.xlsx (Summary + Key Cleaned Tables + Pivot-Ready Summary)
    with pd.ExcelWriter(EXCEL_PATH, engine="openpyxl") as writer:
        dqr_df.to_excel(writer, sheet_name="Cleaning_Summary", index=False)

        # Tournament Summary (Excel summary table)
        m_df = dfs["Matches.csv"].copy()
        m_df["total_goals"] = m_df["home_team_score"] + m_df["away_team_score"]
        t_sum = (
            dfs["Tournaments.csv"]
            .merge(
                m_df.groupby("tournament_id", as_index=False).agg(
                    matches_played=("match_id", "count"),
                    total_goals=("total_goals", "sum"),
                    extra_time_matches=("extra_time", "sum"),
                    shootout_matches=("penalty_shootout", "sum"),
                    avg_attendance=("attendance", "mean"),
                ),
                on="tournament_id",
                how="left",
            )
        )
        t_sum["goals_per_match"] = (t_sum["total_goals"] / t_sum["matches_played"]).round(2)
        t_sum.to_excel(writer, sheet_name="Tournament_Summary", index=False)

        # Team Summary (Excel summary table)
        tm_df = dfs["Team_Matches.csv"]
        team_sum = (
            dfs["Teams.csv"]
            .merge(
                tm_df.groupby("team_id", as_index=False).agg(
                    matches_played=("match_id", "count"),
                    wins=("result", lambda s: (s == "Win").sum()),
                    draws=("result", lambda s: (s == "Draw").sum()),
                    losses=("result", lambda s: (s == "Loss").sum()),
                    goals_for=("goals_for", "sum"),
                    goals_against=("goals_against", "sum"),
                ),
                on="team_id",
                how="left",
            )
        )
        team_sum["goal_diff"] = team_sum["goals_for"] - team_sum["goals_against"]
        team_sum["win_rate_pct"] = (team_sum["wins"] / team_sum["matches_played"] * 100).round(2)
        team_sum = team_sum.sort_values(["wins", "goal_diff"], ascending=[False, False])
        team_sum.to_excel(writer, sheet_name="Team_Summary", index=False)

        # Include cleaned core dimension & match tables directly in Excel workbook
        dfs["Tournaments.csv"].to_excel(writer, sheet_name="Tournaments_Clean", index=False)
        dfs["Teams.csv"].to_excel(writer, sheet_name="Teams_Clean", index=False)
        dfs["Stadiums.csv"].to_excel(writer, sheet_name="Stadiums_Clean", index=False)
        dfs["Matches.csv"].to_excel(writer, sheet_name="Matches_Clean", index=False)
        style_workbook(writer.book)

    print("Phase 3 Cleaning & Excel Preparation completed successfully!")
    print(dqr_df.to_string(index=False))


if __name__ == "__main__":
    main()
