"""
Generate a clean, publication-grade Entity Relationship Diagram (Documentation/ERD.png)
reflecting the 10-table FIFA World Cup relational schema.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_PATH = os.path.join(BASE_DIR, "Documentation", "ERD.png")


def draw_table(ax, x, y, w, h, title, cols, header_color="#0B162C"):
    # Box
    rect = patches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.05",
        linewidth=1.5, edgecolor="#1E3A5F", facecolor="#F8FAFC"
    )
    ax.add_patch(rect)
    # Header
    hdr_h = 0.42
    hdr = patches.FancyBboxPatch(
        (x, y + h - hdr_h), w, hdr_h, boxstyle="round,pad=0.02,rounding_size=0.05",
        linewidth=1.5, edgecolor="#1E3A5F", facecolor=header_color
    )
    ax.add_patch(hdr)
    ax.text(x + w / 2, y + h - hdr_h / 2, title, color="white", fontweight="bold",
            fontsize=10, ha="center", va="center")
    # Columns
    line_y = y + h - hdr_h - 0.22
    for col in cols:
        ax.text(x + 0.12, line_y, col, color="#0F172A", fontsize=8.2, va="center", family="monospace")
        line_y -= 0.24


def connect(ax, p1, p2, label=""):
    ax.annotate(
        "", xy=p2, xytext=p1,
        arrowprops=dict(arrowstyle="-|>", color="#D4AF37", lw=1.6, connectionstyle="arc3,rad=0.05")
    )
    if label:
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ax.text(mx, my + 0.08, label, fontsize=7.5, color="#1E3A5F", ha="center",
                bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.85))


def main():
    fig, ax = plt.subplots(figsize=(16, 10))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10)
    ax.axis("off")

    ax.text(8, 9.65, "FIFA World Cup Relational Database Schema (ERD) — 1930–2026",
            fontsize=15, fontweight="bold", color="#0B162C", ha="center")

    # Top row: Dimensions
    draw_table(ax, 0.5, 6.7, 3.1, 2.3, "Tournaments", [
        "PK tournament_id", "year, start_date, end_date", "host_country, winner", "count_teams"
    ])
    draw_table(ax, 4.4, 6.7, 3.1, 2.3, "Teams", [
        "PK team_id", "team_name, team_code", "region_name", "confederation_code"
    ])
    draw_table(ax, 8.3, 6.7, 3.1, 2.3, "Stadiums", [
        "PK stadium_id", "stadium_name", "city_name, country_name", "stadium_capacity"
    ])
    draw_table(ax, 12.2, 6.7, 3.3, 2.3, "Players", [
        "PK player_id", "player_name", "birth_date"
    ])

    # Middle: Matches & Bridges
    draw_table(ax, 4.4, 3.3, 3.6, 2.7, "Matches", [
        "PK match_id", "FK tournament_id, stadium_id", "FK home_team_id, away_team_id",
        "match_date, stage_name, group_name", "home_team_score, away_team_score",
        "penalty_shootout, extra_time, attendance"
    ], header_color="#1E3A5F")

    draw_table(ax, 0.5, 3.8, 3.1, 1.8, "Participations", [
        "PK/FK tournament_id", "PK/FK team_id"
    ], header_color="#0D9488")

    draw_table(ax, 12.2, 3.6, 3.3, 2.1, "Squads", [
        "PK/FK tournament_id", "PK/FK team_id", "PK/FK player_id", "shirt_number, position_name"
    ], header_color="#0D9488")

    # Bottom: Fact tables
    draw_table(ax, 0.5, 0.5, 4.3, 2.2, "Team_Matches (Grain: Match+Team)", [
        "PK/FK match_id, team_id", "FK opponent_id", "side, goals_for, goals_against",
        "result, shootout_result"
    ], header_color="#1E3A5F")

    draw_table(ax, 5.6, 0.5, 4.6, 2.2, "Player_Appearances (1970-2026)", [
        "PK appearance_id", "FK match_id, team_id, player_id", "shirt_number, position_name",
        "starter, substitute"
    ], header_color="#1E3A5F")

    draw_table(ax, 11.0, 0.5, 4.5, 2.2, "Goals (1930-2026)", [
        "PK goal_id", "FK match_id, player_id", "FK team_id (credited), player_team_id",
        "minute_label, own_goal, penalty"
    ], header_color="#1E3A5F")

    # Relationships
    connect(ax, (2.05, 6.7), (2.05, 5.6), "1:N")
    connect(ax, (3.6, 7.2), (4.4, 5.0), "1:N")
    connect(ax, (5.95, 6.7), (5.95, 6.0), "1:N")
    connect(ax, (9.85, 6.7), (8.0, 5.2), "1:N")
    connect(ax, (13.85, 6.7), (13.85, 5.7), "1:N")

    connect(ax, (4.4, 3.7), (2.6, 2.7), "1:N")
    connect(ax, (6.2, 3.3), (7.9, 2.7), "1:N")
    connect(ax, (8.0, 3.5), (12.5, 2.7), "1:N")

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    fig.savefig(OUT_PATH, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"ERD saved to {OUT_PATH}")


if __name__ == "__main__":
    main()
