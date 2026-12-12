"""
FIFA World Cup Data Analytics (1930-2026)
Phase 5: Python Exploratory Data Analysis, Statistical Validation & Visualization Suite

Connects to SQL/Database/fifa_world_cup.db, cross-validates key metrics between
SQL and pandas, runs statistical tests (SciPy), exports all presentation-ready
charts to Python/Visualizations/, and writes verified metrics to
Python/Visualizations/analytics_summary.json for downstream reporting.
"""

import json
import os
import sqlite3
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DB_PATH = os.path.join(BASE_DIR, "SQL", "Database", "fifa_world_cup.db")
VIZ_DIR = os.path.join(BASE_DIR, "Python", "Visualizations")
os.makedirs(VIZ_DIR, exist_ok=True)

# Visual Identity: Dark Navy, White, Gold & Teal
NAVY_BG = "#0B162C"
SLATE_BG = "#132440"
GOLD = "#D4AF37"
TEAL = "#2DD4BF"
CORAL = "#F87171"
BLUE_ACC = "#60A5FA"
WHITE = "#FFFFFF"
MUTED = "#CBD5E1"

plt.rcParams.update({
    "figure.facecolor": NAVY_BG,
    "axes.facecolor": SLATE_BG,
    "axes.edgecolor": "#334155",
    "axes.labelcolor": WHITE,
    "text.color": WHITE,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "grid.color": "#1E293B",
    "grid.alpha": 0.7,
    "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
})


def save_fig(fig, filename: str):
    path = os.path.join(VIZ_DIR, filename)
    fig.tight_layout()
    fig.savefig(path, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  Saved chart: {filename}")


def main():
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(
            f"SQLite database not found at {DB_PATH}. Run Python/Scripts/build_database.py first."
        )

    conn = sqlite3.connect(DB_PATH)

    # Load tables
    tournaments = pd.read_sql_query("SELECT * FROM Tournaments ORDER BY year", conn)
    teams = pd.read_sql_query("SELECT * FROM Teams", conn)
    stadiums = pd.read_sql_query("SELECT * FROM Stadiums", conn)
    players = pd.read_sql_query("SELECT * FROM Players", conn)
    matches = pd.read_sql_query("SELECT * FROM Matches", conn)
    participations = pd.read_sql_query("SELECT * FROM Participations", conn)
    team_matches = pd.read_sql_query("SELECT * FROM Team_Matches", conn)
    appearances = pd.read_sql_query("SELECT * FROM Player_Appearances", conn)
    goals = pd.read_sql_query("SELECT * FROM Goals", conn)

    # -------------------------------------------------------------------------
    # Cross-Validation: SQL Views vs Python Pandas Calculations
    # -------------------------------------------------------------------------
    matches["total_goals"] = matches["home_team_score"] + matches["away_team_score"]
    py_total_matches = int(len(matches))
    py_total_goals = int(matches["total_goals"].sum())
    py_avg_goals = round(float(matches["total_goals"].mean()), 2)

    sql_kpis = pd.read_sql_query("""
        SELECT COUNT(*) AS m_cnt,
               SUM(home_team_score + away_team_score) AS g_sum,
               ROUND(AVG(home_team_score + away_team_score), 2) AS g_avg
        FROM Matches
    """, conn).iloc[0]

    assert py_total_matches == int(sql_kpis["m_cnt"]), "Mismatch in total matches!"
    assert py_total_goals == int(sql_kpis["g_sum"]), "Mismatch in total goals!"
    assert py_avg_goals == float(sql_kpis["g_avg"]), "Mismatch in average goals!"
    print("SQL vs Python KPI Cross-Validation PASSED (100% agreement).")

    summary = {
        "kpis": {
            "total_tournaments": int(len(tournaments)),
            "total_matches": py_total_matches,
            "total_goals": py_total_goals,
            "avg_goals_per_match": py_avg_goals,
            "total_teams": int(participations["team_id"].nunique()),
            "total_participations": int(len(participations)),
            "total_players": int(len(players)),
            "total_stadiums": int(len(stadiums)),
            "total_appearances_1970_2026": int(len(appearances)),
            "extra_time_matches": int(matches["extra_time"].sum()),
            "extra_time_pct": round(float(matches["extra_time"].mean() * 100), 2),
            "shootout_matches": int(matches["penalty_shootout"].sum()),
            "shootout_pct": round(float(matches["penalty_shootout"].mean() * 100), 2),
        }
    }

    # -------------------------------------------------------------------------
    # CHART 1 (Q1): Participating Teams Over World Cup History (1930-2026)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(tournaments["year"], tournaments["count_teams"], marker="o", color=GOLD, lw=2.5, markersize=7)
    ax.fill_between(tournaments["year"], tournaments["count_teams"], color=GOLD, alpha=0.15)
    for _, r in tournaments.iterrows():
        if r["year"] in [1930, 1934, 1982, 1998, 2026]:
            ax.annotate(f"{int(r['count_teams'])}", (r["year"], r["count_teams"]),
                        textcoords="offset points", xytext=(0, 8), ha="center", color=WHITE, fontweight="bold")
    ax.set_title("Q1: Evolution of Participating Teams in the FIFA World Cup (1930–2026)")
    ax.set_xlabel("Tournament Year")
    ax.set_ylabel("Number of Participating Teams")
    ax.grid(True, linestyle="--")
    save_fig(fig, "01_participating_teams_trend.png")

    # -------------------------------------------------------------------------
    # CHART 2 (Q3, Q4, Q11): Total Goals & Average Goals per Match by Edition
    # -------------------------------------------------------------------------
    t_agg = pd.read_sql_query("SELECT * FROM vw_Tournament_Summary ORDER BY year", conn)
    fig, ax1 = plt.subplots(figsize=(12, 6))
    bars = ax1.bar(t_agg["year"].astype(str), t_agg["total_goals"], color=BLUE_ACC, alpha=0.82, label="Total Goals")
    ax1.set_ylabel("Total Goals Scored", color=BLUE_ACC)
    ax1.set_xlabel("Tournament Edition")
    ax1.tick_params(axis="x", rotation=45)
    ax1.grid(axis="y", linestyle="--")

    ax2 = ax1.twinx()
    ax2.plot(t_agg["year"].astype(str), t_agg["avg_goals_per_match"], color=GOLD, marker="o", lw=2.5, label="Avg Goals / Match")
    ax2.set_ylabel("Average Goals per Match", color=GOLD)
    ax2.spines["right"].set_color(GOLD)

    ax1.set_title("Q3/Q4/Q11: Total Goals & Scoring Rate per Match Across World Cup Editions (1930–2026)")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", facecolor=NAVY_BG, edgecolor=GOLD)
    save_fig(fig, "02_goals_and_avg_by_edition.png")

    summary["highest_total_goals_edition"] = t_agg.sort_values("total_goals", ascending=False).iloc[0][["year", "host_country", "total_goals", "total_matches"]].to_dict()
    summary["lowest_total_goals_edition"] = t_agg.sort_values("total_goals", ascending=True).iloc[0][["year", "host_country", "total_goals", "total_matches"]].to_dict()
    summary["highest_avg_goals_edition"] = t_agg.sort_values("avg_goals_per_match", ascending=False).iloc[0][["year", "host_country", "avg_goals_per_match"]].to_dict()
    summary["lowest_avg_goals_edition"] = t_agg.sort_values("avg_goals_per_match", ascending=True).iloc[0][["year", "host_country", "avg_goals_per_match"]].to_dict()

    # -------------------------------------------------------------------------
    # CHART 3 (Q5, Q7, Q9): Top 15 National Teams by Wins & Goals For
    # -------------------------------------------------------------------------
    team_perf = pd.read_sql_query("SELECT * FROM vw_Team_Performance ORDER BY wins DESC, goal_difference DESC", conn)
    top15_wins = team_perf.head(15).iloc[::-1]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6.5))
    ax1.barh(top15_wins["team_name"], top15_wins["wins"], color=GOLD)
    for i, v in enumerate(top15_wins["wins"]):
        ax1.text(v + 0.8, i, str(int(v)), va="center", color=WHITE, fontsize=9)
    ax1.set_title("Q5: Top 15 National Teams by All-Time Wins")
    ax1.set_xlabel("Total Wins")
    ax1.grid(axis="x", linestyle="--")

    top15_goals = team_perf.sort_values("goals_for", ascending=False).head(15).iloc[::-1]
    ax2.barh(top15_goals["team_name"], top15_goals["goals_for"], color=TEAL)
    for i, v in enumerate(top15_goals["goals_for"]):
        ax2.text(v + 2, i, str(int(v)), va="center", color=WHITE, fontsize=9)
    ax2.set_title("Q7: Top 15 National Teams by All-Time Goals Scored")
    ax2.set_xlabel("Total Goals For")
    ax2.grid(axis="x", linestyle="--")
    save_fig(fig, "03_top_teams_wins_and_goals.png")

    summary["top_teams_by_wins"] = team_perf.head(5)[["team_name", "matches_played", "wins", "win_rate_pct", "goals_for", "goal_difference", "world_cup_titles"]].to_dict(orient="records")

    # -------------------------------------------------------------------------
    # CHART 4 (Q6 & Q9): Win Rate (min 10 matches) & Goal Difference Scatter
    # -------------------------------------------------------------------------
    min10 = team_perf[team_perf["matches_played"] >= 10].sort_values("win_rate_pct", ascending=False)
    top15_wr = min10.head(15).iloc[::-1]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6.5))
    ax1.barh(top15_wr["team_name"], top15_wr["win_rate_pct"], color=BLUE_ACC)
    for i, v in enumerate(top15_wr["win_rate_pct"]):
        ax1.text(v + 0.8, i, f"{v:.1f}%", va="center", color=WHITE, fontsize=9)
    ax1.set_title("Q6: Highest Win Rate % (Min. 10 Matches Played)")
    ax1.set_xlabel("Win Rate (%)")
    ax1.set_xlim(0, max(top15_wr["win_rate_pct"]) + 10)
    ax1.grid(axis="x", linestyle="--")

    sc = ax2.scatter(
        min10["goals_for"], min10["goals_against"],
        s=min10["matches_played"] * 4, c=min10["goal_difference"],
        cmap="YlGnBu", alpha=0.85, edgecolors=WHITE, linewidths=0.6
    )
    max_g = max(min10["goals_for"].max(), min10["goals_against"].max()) + 10
    ax2.plot([0, max_g], [0, max_g], ls="--", color=CORAL, alpha=0.8, label="Break-even (GF = GA)")
    for _, r in min10.head(6).iterrows():
        ax2.annotate(r["team_name"], (r["goals_for"], r["goals_against"]), xytext=(5, 4), textcoords="offset points", fontsize=8.5, color=GOLD)
    ax2.set_title("Q9: Goals For vs. Goals Against (Size = Matches Played)")
    ax2.set_xlabel("Goals For")
    ax2.set_ylabel("Goals Against")
    ax2.legend(facecolor=NAVY_BG, edgecolor=GOLD)
    ax2.grid(True, linestyle="--")
    save_fig(fig, "04_win_rate_and_goal_diff.png")

    # -------------------------------------------------------------------------
    # CHART 5 (Q8): Host vs Non-Host Performance + Chi-Square Significance Test
    # -------------------------------------------------------------------------
    host_df = pd.read_sql_query("""
        WITH host_flags AS (
            SELECT tm.result, tm.goals_for, tm.goals_against,
                   CASE
                       WHEN tr.host_country LIKE '%' || t.team_name || '%' THEN 'Host'
                       WHEN tr.year = 2002 AND t.team_name = 'South Korea' THEN 'Host'
                       ELSE 'Non-Host'
                   END AS host_status
            FROM Team_Matches tm
            JOIN Matches m ON tm.match_id = m.match_id
            JOIN Tournaments tr ON m.tournament_id = tr.tournament_id
            JOIN Teams t ON tm.team_id = t.team_id
        )
        SELECT host_status,
               COUNT(*) AS matches,
               SUM(CASE WHEN result='Win' THEN 1 ELSE 0 END) AS wins,
               SUM(CASE WHEN result='Draw' THEN 1 ELSE 0 END) AS draws,
               SUM(CASE WHEN result='Loss' THEN 1 ELSE 0 END) AS losses,
               ROUND(SUM(CASE WHEN result='Win' THEN 1.0 ELSE 0.0 END)*100.0/COUNT(*), 2) AS win_rate_pct,
               ROUND(AVG(goals_for), 2) AS avg_goals_for,
               ROUND(AVG(goals_against), 2) AS avg_goals_against
        FROM host_flags
        GROUP BY host_status
    """, conn)

    # Statistical significance: Chi-square test on Win vs Non-Win
    contingency = [
        [int(host_df.loc[host_df["host_status"] == "Host", "wins"].iloc[0]),
         int(host_df.loc[host_df["host_status"] == "Host", "matches"].iloc[0] - host_df.loc[host_df["host_status"] == "Host", "wins"].iloc[0])],
        [int(host_df.loc[host_df["host_status"] == "Non-Host", "wins"].iloc[0]),
         int(host_df.loc[host_df["host_status"] == "Non-Host", "matches"].iloc[0] - host_df.loc[host_df["host_status"] == "Non-Host", "wins"].iloc[0])],
    ]
    chi2, p_val, _, _ = stats.chi2_contingency(contingency)
    summary["host_advantage"] = {
        "table": host_df.to_dict(orient="records"),
        "chi2_stat": round(float(chi2), 3),
        "p_value": float(p_val),
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5))
    ax1.bar(host_df["host_status"], host_df["win_rate_pct"], color=[GOLD, BLUE_ACC], width=0.5)
    for i, v in enumerate(host_df["win_rate_pct"]):
        ax1.text(i, v + 1.5, f"{v:.1f}%", ha="center", fontweight="bold", color=WHITE)
    ax1.set_title(f"Q8: Host vs Non-Host Win Rate (p = {p_val:.2e})")
    ax1.set_ylabel("Win Rate (%)")
    ax1.set_ylim(0, max(host_df["win_rate_pct"]) + 12)
    ax1.grid(axis="y", linestyle="--")

    x = np.arange(len(host_df))
    w = 0.35
    ax2.bar(x - w/2, host_df["avg_goals_for"], w, label="Avg Goals For", color=TEAL)
    ax2.bar(x + w/2, host_df["avg_goals_against"], w, label="Avg Goals Against", color=CORAL)
    ax2.set_xticks(x)
    ax2.set_xticklabels(host_df["host_status"])
    ax2.set_title("Q8: Avg Goals For vs Against (Host vs Non-Host)")
    ax2.set_ylabel("Goals per Match")
    ax2.legend(facecolor=NAVY_BG, edgecolor=GOLD)
    ax2.grid(axis="y", linestyle="--")
    save_fig(fig, "05_host_vs_nonhost.png")

    # -------------------------------------------------------------------------
    # CHART 6 (Q12, Q13, Q14): Match Stages, Results Distribution & Extra Time
    # -------------------------------------------------------------------------
    stage_df = pd.read_sql_query("""
        SELECT stage_name, COUNT(*) AS matches_played,
               SUM(home_team_score + away_team_score) AS total_goals,
               ROUND(AVG(home_team_score + away_team_score), 2) AS avg_goals
        FROM Matches
        GROUP BY stage_name
        ORDER BY avg_goals DESC
    """, conn)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.8))
    st_plot = stage_df.iloc[::-1]
    ax1.barh(st_plot["stage_name"], st_plot["avg_goals"], color=TEAL)
    for i, v in enumerate(st_plot["avg_goals"]):
        ax1.text(v + 0.05, i, f"{v:.2f}", va="center", color=WHITE, fontsize=9)
    ax1.set_title("Q12: Average Goals per Match by Tournament Stage")
    ax1.set_xlabel("Average Goals per Match")
    ax1.grid(axis="x", linestyle="--")

    # Histogram of goals per match
    goal_dist = matches["total_goals"].value_counts().sort_index()
    ax2.bar(goal_dist.index.astype(str), goal_dist.values, color=GOLD, alpha=0.9)
    ax2.set_title("Q12/Q13: Distribution of Total Goals per Match (1930–2026)")
    ax2.set_xlabel("Total Goals in Match")
    ax2.set_ylabel("Number of Matches")
    ax2.grid(axis="y", linestyle="--")
    save_fig(fig, "06_stage_scoring_and_goal_distribution.png")

    # -------------------------------------------------------------------------
    # CHART 7 (Q15 & Q16): Top Goal Scorers & Most Appearances
    # -------------------------------------------------------------------------
    top_scorers = pd.read_sql_query("""
        SELECT p.player_name, t.team_name, COUNT(g.goal_id) AS total_goals
        FROM Goals g
        JOIN Players p ON g.player_id = p.player_id
        JOIN Teams t ON g.player_team_id = t.team_id
        WHERE g.own_goal = 0
        GROUP BY p.player_id, p.player_name, t.team_name
        ORDER BY total_goals DESC, p.player_name ASC
        LIMIT 15
    """, conn)

    top_apps = pd.read_sql_query("""
        SELECT p.player_name, t.team_name, COUNT(pa.appearance_id) AS total_apps
        FROM Player_Appearances pa
        JOIN Players p ON pa.player_id = p.player_id
        JOIN Teams t ON pa.team_id = t.team_id
        GROUP BY p.player_id, p.player_name, t.team_name
        ORDER BY total_apps DESC, p.player_name ASC
        LIMIT 15
    """, conn)

    summary["top_scorers"] = top_scorers.head(5).to_dict(orient="records")
    summary["top_appearances"] = top_apps.head(5).to_dict(orient="records")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.5))
    ts = top_scorers.iloc[::-1]
    ax1.barh(ts["player_name"] + " (" + ts["team_name"] + ")", ts["total_goals"], color=GOLD)
    for i, v in enumerate(ts["total_goals"]):
        ax1.text(v + 0.2, i, str(int(v)), va="center", color=WHITE, fontsize=9)
    ax1.set_title("Q15: Top 15 All-Time World Cup Goal Scorers (Excl. Own Goals)")
    ax1.set_xlabel("Goals Scored (1930–2026)")
    ax1.grid(axis="x", linestyle="--")

    ta = top_apps.iloc[::-1]
    ax2.barh(ta["player_name"] + " (" + ta["team_name"] + ")", ta["total_apps"], color=TEAL)
    for i, v in enumerate(ta["total_apps"]):
        ax2.text(v + 0.3, i, str(int(v)), va="center", color=WHITE, fontsize=9)
    ax2.set_title("Q16: Top 15 Players by World Cup Appearances (1970–2026)")
    ax2.set_xlabel("Appearances")
    ax2.grid(axis="x", linestyle="--")
    save_fig(fig, "07_top_scorers_and_appearances.png")

    # -------------------------------------------------------------------------
    # CHART 8 (Q18): Player Age Distribution (1970-2026, non-null birth_date)
    # -------------------------------------------------------------------------
    age_df = pd.read_sql_query("""
        SELECT (JULIANDAY(m.match_date) - JULIANDAY(p.birth_date)) / 365.25 AS age_years
        FROM Player_Appearances pa
        JOIN Matches m ON pa.match_id = m.match_id
        JOIN Players p ON pa.player_id = p.player_id
        WHERE p.birth_date IS NOT NULL
    """, conn)
    summary["player_age_stats"] = {
        "mean_age": round(float(age_df["age_years"].mean()), 2),
        "median_age": round(float(age_df["age_years"].median()), 2),
        "min_age": round(float(age_df["age_years"].min()), 2),
        "max_age": round(float(age_df["age_years"].max()), 2),
        "std_age": round(float(age_df["age_years"].std()), 2),
    }

    fig, ax = plt.subplots(figsize=(10, 5.2))
    sns.histplot(age_df["age_years"], bins=30, kde=True, color=BLUE_ACC, edgecolor=NAVY_BG, ax=ax)
    ax.axvline(age_df["age_years"].mean(), color=GOLD, ls="--", lw=2, label=f"Mean: {age_df['age_years'].mean():.2f} yrs")
    ax.axvline(age_df["age_years"].median(), color=TEAL, ls=":", lw=2, label=f"Median: {age_df['age_years'].median():.2f} yrs")
    ax.set_title("Q18: Player Age Distribution Across World Cup Appearances (1970–2026)")
    ax.set_xlabel("Player Age at Match Date (Years)")
    ax.set_ylabel("Number of Appearances")
    ax.legend(facecolor=NAVY_BG, edgecolor=GOLD)
    ax.grid(True, linestyle="--")
    save_fig(fig, "08_player_age_distribution.png")

    # -------------------------------------------------------------------------
    # CHART 9 (Q19 & Q20): Top Stadiums & 2026 Attendance by Stage
    # -------------------------------------------------------------------------
    top_stad = pd.read_sql_query("""
        SELECT COALESCE(s.stadium_name, 'Unknown (' || s.stadium_id || ')') AS stadium_name,
               COUNT(m.match_id) AS matches_hosted
        FROM Stadiums s
        JOIN Matches m ON s.stadium_id = m.stadium_id
        GROUP BY s.stadium_id, s.stadium_name
        ORDER BY matches_hosted DESC
        LIMIT 12
    """, conn)

    att_2026 = pd.read_sql_query("""
        SELECT stage_name, COUNT(*) AS matches, ROUND(AVG(attendance), 0) AS avg_attendance
        FROM Matches
        WHERE tournament_id = 'WC-2026' AND attendance IS NOT NULL
        GROUP BY stage_name
        ORDER BY avg_attendance DESC
    """, conn)
    summary["attendance_2026"] = att_2026.to_dict(orient="records")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    st1 = top_stad.iloc[::-1]
    ax1.barh(st1["stadium_name"], st1["matches_hosted"], color=GOLD)
    for i, v in enumerate(st1["matches_hosted"]):
        ax1.text(v + 0.3, i, str(int(v)), va="center", color=WHITE, fontsize=9)
    ax1.set_title("Q19: Top 12 Stadiums by World Cup Matches Hosted (1930–2026)")
    ax1.set_xlabel("Matches Hosted")
    ax1.grid(axis="x", linestyle="--")

    att1 = att_2026.iloc[::-1]
    ax2.barh(att1["stage_name"], att1["avg_attendance"], color=TEAL)
    for i, v in enumerate(att1["avg_attendance"]):
        ax2.text(v + 800, i, f"{int(v):,}", va="center", color=WHITE, fontsize=9)
    ax2.set_title("Q20: Average Match Attendance by Stage (WC-2026 Only)")
    ax2.set_xlabel("Average Attendance")
    ax2.set_xlim(0, max(att1["avg_attendance"]) * 1.18)
    ax2.grid(axis="x", linestyle="--")
    save_fig(fig, "09_stadiums_and_2026_attendance.png")

    # Save verified JSON summary
    summary_path = os.path.join(VIZ_DIR, "analytics_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    print(f"Verified analytics summary written to: {summary_path}")

    conn.close()


if __name__ == "__main__":
    main()
