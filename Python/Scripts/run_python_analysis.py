"""
FIFA World Cup Data Analytics (1930-2026)
Phase 5: Python Exploratory, Statistical & Visual Analysis + SQL Cross-Validation

Generates publication-grade visualizations in Python/Visualizations/ and exports
verified analytical findings to Python/Scripts/analysis_findings.json.
"""

import os
import json
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DB_PATH = os.path.join(BASE_DIR, "SQL", "Database", "fifa_world_cup.db")
VIZ_DIR = os.path.join(BASE_DIR, "Python", "Visualizations")
FINDINGS_PATH = os.path.join(BASE_DIR, "Python", "Scripts", "analysis_findings.json")

os.makedirs(VIZ_DIR, exist_ok=True)

# Global visual style (Dark Navy + Gold + Slate accents)
NAVY = "#0B162C"
SLATE = "#1E3A5F"
GOLD = "#D4AF37"
TEAL = "#0D9488"
CORAL = "#E11D48"
GRAY = "#64748B"

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#CBD5E1",
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linestyle": "--",
    "font.family": "sans-serif",
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
})


def save_fig(fig, filename):
    path = os.path.join(VIZ_DIR, filename)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path


def main():
    conn = sqlite3.connect(DB_PATH)
    tournaments = pd.read_sql("SELECT * FROM Tournaments ORDER BY year", conn)
    teams = pd.read_sql("SELECT * FROM Teams", conn)
    stadiums = pd.read_sql("SELECT * FROM Stadiums", conn)
    players = pd.read_sql("SELECT * FROM Players", conn)
    matches = pd.read_sql("SELECT * FROM Matches", conn)
    participations = pd.read_sql("SELECT * FROM Participations", conn)
    team_matches = pd.read_sql("SELECT * FROM Team_Matches", conn)
    appearances = pd.read_sql("SELECT * FROM Player_Appearances", conn)
    goals = pd.read_sql("SELECT * FROM Goals", conn)

    # Cross-validate against SQL views
    vw_t = pd.read_sql("SELECT * FROM vw_Tournament_Summary ORDER BY year", conn)
    vw_team = pd.read_sql("SELECT * FROM vw_Team_Performance", conn)
    vw_player = pd.read_sql("SELECT * FROM vw_Player_Career_Stats", conn)
    conn.close()

    matches["total_goals"] = matches["home_team_score"] + matches["away_team_score"]

    # Validate KPIs: Python vs SQL
    py_total_matches = len(matches)
    py_total_goals = int(matches["total_goals"].sum())
    sql_total_matches = int(vw_t["total_matches"].sum())
    sql_total_goals = int(vw_t["total_goals"].sum())
    assert py_total_matches == sql_total_matches == 1068, "Match count mismatch!"
    assert py_total_goals == sql_total_goals, "Goal count mismatch!"

    findings = {
        "kpis": {
            "total_tournaments": int(len(tournaments)),
            "total_matches": py_total_matches,
            "total_goals": py_total_goals,
            "avg_goals_per_match": round(py_total_goals / py_total_matches, 2),
            "total_teams": int(participations["team_id"].nunique()),
            "total_participations": int(len(participations)),
            "total_players": int(len(players)),
            "total_stadiums": int(len(stadiums)),
        }
    }

    # --- VIZ 1: Participating Teams Over History (Q1) ---
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(tournaments["year"], tournaments["count_teams"], marker="o", color=NAVY, linewidth=2.5, markersize=7)
    ax.fill_between(tournaments["year"], tournaments["count_teams"], color=SLATE, alpha=0.12)
    for _, r in tournaments.iterrows():
        if r["year"] in (1930, 1954, 1982, 1998, 2026):
            ax.annotate(f"{int(r['count_teams'])}", (r["year"], r["count_teams"]),
                        textcoords="offset points", xytext=(0, 8), ha="center", fontweight="bold", color=NAVY)
    ax.set_title("Q1: Evolution of Participating Teams in the FIFA World Cup (1930–2026)")
    ax.set_xlabel("Tournament Year")
    ax.set_ylabel("Number of Participating Teams")
    ax.set_xticks(tournaments["year"])
    plt.xticks(rotation=45)
    save_fig(fig, "01_participating_teams_over_time.png")

    # --- VIZ 2: Top Host Countries (Q2) ---
    host_rows = []
    for _, r in tournaments.iterrows():
        for h in str(r["host_country"]).split(","):
            host_rows.append({"host": h.strip(), "year": r["year"]})
    host_df = pd.DataFrame(host_rows).groupby("host", as_index=False).agg(times_hosted=("year", "count"))
    host_df = host_df.sort_values(["times_hosted", "host"], ascending=[True, False])
    fig, ax = plt.subplots(figsize=(9, 6))
    colors = [GOLD if x >= 2 else SLATE for x in host_df["times_hosted"]]
    ax.barh(host_df["host"], host_df["times_hosted"], color=colors)
    ax.set_title("Q2: Countries Hosting the FIFA World Cup (Including Co-Hosts)")
    ax.set_xlabel("Number of Tournaments Hosted")
    ax.set_ylabel("Host Nation")
    ax.set_xticks([0, 1, 2, 3])
    save_fig(fig, "02_host_countries.png")
    findings["top_hosts"] = host_df.sort_values("times_hosted", ascending=False).head(10).to_dict("records")

    # --- VIZ 3 & 4: Total Goals & Average Goals per Match Across Editions (Q3, Q4, Q11) ---
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    ax1.bar(vw_t["year"].astype(str), vw_t["total_goals"], color=SLATE)
    ax1.set_title("Q3 & Q4: Total Goals Scored per FIFA World Cup Edition (1930–2026)")
    ax1.set_ylabel("Total Goals")
    ax2.plot(vw_t["year"].astype(str), vw_t["avg_goals_per_match"], marker="o", color=GOLD, linewidth=2.5)
    ax2.axhline(findings["kpis"]["avg_goals_per_match"], color=CORAL, linestyle="--", linewidth=1.2,
                label=f"Historical Mean ({findings['kpis']['avg_goals_per_match']})")
    ax2.set_title("Q3 & Q11: Average Goals per Match Across Tournament Editions")
    ax2.set_xlabel("Tournament Year")
    ax2.set_ylabel("Average Goals / Match")
    ax2.legend()
    plt.xticks(rotation=45)
    save_fig(fig, "03_goals_and_avg_by_edition.png")
    findings["highest_total_goals_edition"] = vw_t.sort_values("total_goals", ascending=False).head(3)[["year", "host_country", "total_goals", "matches_played" if "matches_played" in vw_t else "total_matches"]].to_dict("records")
    findings["lowest_total_goals_edition"] = vw_t.sort_values("total_goals", ascending=True).head(3)[["year", "host_country", "total_goals", "total_matches"]].to_dict("records")
    findings["highest_avg_goals_edition"] = vw_t.sort_values("avg_goals_per_match", ascending=False).head(3)[["year", "host_country", "avg_goals_per_match"]].to_dict("records")

    # --- VIZ 5 & 6 & 7 & 9: Top Teams by Wins, Win Rate, Goals, Goal Difference ---
    top_wins = vw_team.sort_values(["wins", "goal_difference"], ascending=[False, False]).head(12)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top_wins["team_name"][::-1], top_wins["wins"][::-1], color=NAVY)
    for i, v in enumerate(top_wins["wins"][::-1]):
        ax.text(v + 0.8, i, str(int(v)), va="center", fontsize=9, fontweight="bold")
    ax.set_title("Q5: Top 12 National Teams by All-Time World Cup Wins (1930–2026)")
    ax.set_xlabel("Total Wins")
    save_fig(fig, "04_top_teams_by_wins.png")

    top_wr = vw_team[vw_team["matches_played"] >= 10].sort_values(["win_rate_pct", "wins"], ascending=[False, False]).head(12)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top_wr["team_name"][::-1], top_wr["win_rate_pct"][::-1], color=TEAL)
    for i, v in enumerate(top_wr["win_rate_pct"][::-1]):
        ax.text(v + 0.6, i, f"{v:.1f}%", va="center", fontsize=9, fontweight="bold")
    ax.set_title("Q6: Top 12 National Teams by Win Rate (Minimum 10 Matches Played)")
    ax.set_xlabel("Win Rate (%)")
    save_fig(fig, "05_top_teams_win_rate.png")

    # Scatter: Goals For vs Goals Against (Q7 & Q9)
    active_teams = vw_team[vw_team["matches_played"] >= 10].copy()
    fig, ax = plt.subplots(figsize=(10, 6))
    sc = ax.scatter(active_teams["goals_for"], active_teams["goals_against"],
                    s=active_teams["matches_played"] * 3, c=active_teams["goal_difference"],
                    cmap="RdYlGn", alpha=0.85, edgecolors=NAVY)
    plt.colorbar(sc, ax=ax, label="Goal Difference")
    for _, r in active_teams.nlargest(8, "goals_for").iterrows():
        ax.annotate(r["team_name"], (r["goals_for"], r["goals_against"]), xytext=(5, 4), textcoords="offset points", fontsize=9)
    ax.set_title("Q7 & Q9: Goals For vs Goals Against (Teams with 10+ Matches, Bubble = Matches)")
    ax.set_xlabel("Total Goals Scored (Goals For)")
    ax.set_ylabel("Total Goals Conceded (Goals Against)")
    save_fig(fig, "06_team_goals_for_vs_against.png")
    findings["top_teams_wins"] = top_wins[["team_name", "matches_played", "wins", "win_rate_pct", "goals_for", "goal_difference", "world_cup_titles"]].head(10).to_dict("records")
    findings["top_teams_win_rate"] = top_wr[["team_name", "matches_played", "wins", "win_rate_pct"]].head(10).to_dict("records")

    # --- VIZ 7: Host vs Non-Host Performance (Q8) ---
    tm_full = (
        team_matches
        .merge(matches[["match_id", "tournament_id"]], on="match_id")
        .merge(tournaments[["tournament_id", "year", "host_country"]], on="tournament_id")
        .merge(teams[["team_id", "team_name"]], on="team_id")
    )
    def is_host(row):
        if str(row["team_name"]) in str(row["host_country"]):
            return "Host"
        if row["year"] == 2002 and row["team_name"] == "South Korea":
            return "Host"
        return "Non-Host"
    tm_full["host_status"] = tm_full.apply(is_host, axis=1)
    host_perf = tm_full.groupby("host_status", as_index=False).agg(
        team_matches=("match_id", "count"),
        wins=("result", lambda s: (s == "Win").sum()),
        avg_goals_for=("goals_for", "mean"),
        avg_goals_against=("goals_against", "mean"),
    )
    host_perf["win_rate_pct"] = (host_perf["wins"] / host_perf["team_matches"] * 100).round(2)
    # Chi-square test on Win vs Non-Win for Host vs Non-Host
    ct = pd.crosstab(tm_full["host_status"], tm_full["result"] == "Win")
    chi2, p_val, _, _ = stats.chi2_contingency(ct)
    findings["host_vs_nonhost"] = host_perf.to_dict("records")
    findings["host_chi2_p_value"] = float(p_val)

    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(host_perf["host_status"], host_perf["win_rate_pct"], color=[GOLD, SLATE], width=0.5)
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width()/2, h + 1, f"{h:.2f}%", ha="center", fontweight="bold")
    ax.set_title(f"Q8: Host vs Non-Host Win Rate (Chi-square p = {p_val:.4f})")
    ax.set_ylabel("Win Rate (%)")
    ax.set_ylim(0, max(host_perf["win_rate_pct"]) + 10)
    save_fig(fig, "07_host_vs_nonhost_win_rate.png")

    # --- VIZ 8: Selected Top Teams Performance Over Time (Q10) ---
    sel_teams = ["Brazil", "Germany", "Argentina", "France"]
    sel_df = tm_full[tm_full["team_name"].isin(sel_teams)].groupby(["year", "team_name"], as_index=False).agg(
        wins=("result", lambda s: (s == "Win").sum()),
        matches=("match_id", "count")
    )
    sel_df["win_rate"] = sel_df["wins"] / sel_df["matches"] * 100
    fig, ax = plt.subplots(figsize=(12, 5.5))
    for tm_name, col in zip(sel_teams, [GOLD, NAVY, TEAL, CORAL]):
        sub = sel_df[sel_df["team_name"] == tm_name]
        ax.plot(sub["year"], sub["win_rate"], marker="o", label=tm_name, linewidth=2, color=col)
    ax.set_title("Q10: Win Rate Trajectory of Selected Top National Teams Across Editions")
    ax.set_xlabel("Tournament Year")
    ax.set_ylabel("Tournament Win Rate (%)")
    ax.legend()
    save_fig(fig, "08_top_teams_trajectory.png")

    # --- VIZ 9: Match Stages Goals & Averages (Q12) ---
    stage_df = matches.groupby("stage_name", as_index=False).agg(
        matches_played=("match_id", "count"),
        total_goals=("total_goals", "sum"),
        avg_goals=("total_goals", "mean"),
    ).sort_values("total_goals", ascending=True)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(stage_df["stage_name"], stage_df["total_goals"], color=SLATE)
    for i, (_, r) in enumerate(stage_df.iterrows()):
        ax.text(r["total_goals"] + 15, i, f"{int(r['total_goals'])} ({r['avg_goals']:.2f}/match)", va="center", fontsize=9)
    ax.set_title("Q12: Total Goals & Average Goals per Match by Tournament Stage")
    ax.set_xlabel("Total Goals Scored")
    save_fig(fig, "09_goals_by_stage.png")
    findings["goals_by_stage"] = stage_df.sort_values("total_goals", ascending=False).to_dict("records")

    # --- VIZ 10: Match Results, Goal Distribution & Extra Time / Shootouts (Q13, Q14) ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    res_counts = team_matches["result"].value_counts()
    ax1.pie(res_counts.values, labels=res_counts.index, autopct="%1.1f%%", colors=[NAVY, CORAL, GOLD], startangle=90)
    ax1.set_title("Q13: Team Match Result Distribution (n = 2,136)")

    et_cnt = int(matches["extra_time"].sum())
    ps_cnt = int(matches["penalty_shootout"].sum())
    reg_cnt = len(matches) - et_cnt
    cats = ["Regular Time\n(90 min)", "Extra Time\n(incl. Shootouts)", "Penalty Shootout\n(Subset of ET)"]
    vals = [reg_cnt, et_cnt, ps_cnt]
    bars = ax2.bar(cats, vals, color=[SLATE, GOLD, CORAL])
    for b in bars:
        h = b.get_height()
        ax2.text(b.get_x() + b.get_width()/2, h + 15, f"{h} ({h/len(matches)*100:.1f}%)", ha="center", fontsize=9, fontweight="bold")
    ax2.set_title("Q14: Extra Time & Penalty Shootout Frequency (n = 1,068)")
    ax2.set_ylabel("Number of Matches")
    save_fig(fig, "10_match_outcomes_and_shootouts.png")
    findings["extra_time_matches"] = et_cnt
    findings["penalty_shootout_matches"] = ps_cnt

    # --- VIZ 11: Match Goals Histogram ---
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(matches["total_goals"], discrete=True, color=NAVY, ax=ax)
    ax.axvline(matches["total_goals"].mean(), color=GOLD, linestyle="--", linewidth=2,
               label=f"Mean = {matches['total_goals'].mean():.2f}")
    ax.set_title("Distribution of Total Goals per Match (1930–2026)")
    ax.set_xlabel("Total Goals in Match")
    ax.set_ylabel("Number of Matches")
    ax.legend()
    save_fig(fig, "11_goals_per_match_distribution.png")

    # --- VIZ 12: Top Goal Scorers & Appearances & Goals/App (Q15, Q16, Q17) ---
    top_scorers = vw_player.sort_values(["total_goals_all_eras", "appearances_1970_2026"], ascending=[False, False]).head(15)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top_scorers["player_name"][::-1], top_scorers["total_goals_all_eras"][::-1], color=GOLD)
    for i, v in enumerate(top_scorers["total_goals_all_eras"][::-1]):
        ax.text(v + 0.2, i, str(int(v)), va="center", fontsize=9, fontweight="bold")
    ax.set_title("Q15: Top 15 All-Time FIFA World Cup Goal Scorers (Excl. Own Goals)")
    ax.set_xlabel("Total Goals")
    save_fig(fig, "12_top_goal_scorers.png")

    top_apps = vw_player.sort_values(["appearances_1970_2026", "starts_1970_2026"], ascending=[False, False]).head(15)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top_apps["player_name"][::-1], top_apps["appearances_1970_2026"][::-1], color=NAVY)
    for i, v in enumerate(top_apps["appearances_1970_2026"][::-1]):
        ax.text(v + 0.2, i, str(int(v)), va="center", fontsize=9, fontweight="bold")
    ax.set_title("Q16: Top 15 Players by World Cup Appearances (1970–2026 Coverage)")
    ax.set_xlabel("Total Appearances")
    save_fig(fig, "13_top_player_appearances.png")

    top_eff = vw_player[(vw_player["appearances_1970_2026"] >= 5) & (vw_player["goals_1970_2026"] > 0)].sort_values(
        ["goals_per_appearance_1970_2026", "goals_1970_2026"], ascending=[False, False]
    ).head(15)
    findings["top_scorers"] = top_scorers[["player_name", "total_goals_all_eras"]].head(10).to_dict("records")
    findings["top_appearances"] = top_apps[["player_name", "appearances_1970_2026"]].head(10).to_dict("records")
    findings["top_efficiency"] = top_eff[["player_name", "appearances_1970_2026", "goals_1970_2026", "goals_per_appearance_1970_2026"]].head(10).to_dict("records")

    # --- VIZ 13: Player Age Distribution (Q18) ---
    pa_age = appearances.merge(matches[["match_id", "match_date"]], on="match_id").merge(players[["player_id", "birth_date"]], on="player_id")
    pa_age = pa_age[pa_age["birth_date"].notna()].copy()
    pa_age["age"] = (pd.to_datetime(pa_age["match_date"]) - pd.to_datetime(pa_age["birth_date"])).dt.days / 365.25
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(pa_age["age"], bins=25, kde=True, color=TEAL, ax=ax)
    ax.axvline(pa_age["age"].mean(), color=NAVY, linestyle="--", linewidth=2, label=f"Mean Age = {pa_age['age'].mean():.2f} yrs")
    ax.set_title("Q18: Distribution of Player Age at Match (1970–2026, Valid Birth Dates)")
    ax.set_xlabel("Player Age (Years)")
    ax.set_ylabel("Number of Appearances")
    ax.legend()
    save_fig(fig, "14_player_age_distribution.png")
    findings["player_age_stats"] = {
        "valid_appearances": int(len(pa_age)),
        "mean_age": round(float(pa_age["age"].mean()), 2),
        "median_age": round(float(pa_age["age"].median()), 2),
        "min_age": round(float(pa_age["age"].min()), 2),
        "max_age": round(float(pa_age["age"].max()), 2),
    }

    # --- VIZ 14: Stadiums & 2026 Attendance (Q19, Q20) ---
    stad_cnt = matches.merge(stadiums, on="stadium_id").groupby(["stadium_id", "stadium_name"], as_index=False).agg(
        matches_hosted=("match_id", "count")
    ).sort_values("matches_hosted", ascending=False).head(15)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(stad_cnt["stadium_name"][::-1], stad_cnt["matches_hosted"][::-1], color=SLATE)
    for i, v in enumerate(stad_cnt["matches_hosted"][::-1]):
        ax.text(v + 0.3, i, str(int(v)), va="center", fontsize=9, fontweight="bold")
    ax.set_title("Q19: Top 15 Stadiums by World Cup Matches Hosted (1930–2026)")
    ax.set_xlabel("Matches Hosted")
    save_fig(fig, "15_top_stadiums.png")

    att_2026 = matches[(matches["tournament_id"] == "WC-2026") & (matches["attendance"].notna())].copy()
    stage_att = att_2026.groupby("stage_name", as_index=False).agg(
        matches=("match_id", "count"),
        avg_attendance=("attendance", "mean")
    ).sort_values("avg_attendance", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(stage_att["stage_name"], stage_att["avg_attendance"], color=GOLD)
    for i, v in enumerate(stage_att["avg_attendance"]):
        ax.text(v + 800, i, f"{int(round(v)):,}", va="center", fontsize=9, fontweight="bold")
    ax.set_title("Q20: Average Match Attendance by Stage (WC-2026 Only, n = 104)")
    ax.set_xlabel("Average Attendance (Spectators)")
    save_fig(fig, "16_attendance_2026_by_stage.png")
    findings["top_stadiums"] = stad_cnt.head(10).to_dict("records")
    findings["attendance_2026_by_stage"] = stage_att.sort_values("avg_attendance", ascending=False).to_dict("records")

    with open(FINDINGS_PATH, "w", encoding="utf-8") as f:
        json.dump(findings, f, indent=2)

    print("Phase 5 Python analysis & visualizations completed!")
    print(f"Generated 16 charts in {VIZ_DIR}")
    print(f"Saved verified findings to {FINDINGS_PATH}")


if __name__ == "__main__":
    main()
