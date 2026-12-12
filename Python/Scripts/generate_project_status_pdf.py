"""
Generates Report/Project_Overview_and_Status.pdf — a concise English PDF summary
explaining the FIFA World Cup Data Analytics (1930-2026) project, what has been
completed, and what remains to finalize submission.
"""

import os
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_PDF = os.path.join(BASE_DIR, "Report", "Project_Overview_and_Status.pdf")
os.makedirs(os.path.dirname(OUT_PDF), exist_ok=True)

NAVY = "#0B162C"
GOLD = "#D4AF37"
DARK = "#1E293B"
MUTED = "#475569"


def render_page(pdf, page_num, header, blocks):
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.patch.set_facecolor("#FFFFFF")
    ax = fig.add_axes([0.07, 0.06, 0.86, 0.88])
    ax.axis("off")

    fig.text(0.07, 0.96, header, color=MUTED, fontsize=8.5)
    fig.text(0.93, 0.03, f"Page {page_num}", color=MUTED, fontsize=8.5, ha="right")

    y = 0.98
    for title, body in blocks:
        ax.text(0.0, y, title, color=NAVY, fontsize=13, fontweight="bold", va="top")
        y -= 0.028
        ax.plot([0.0, 1.0], [y + 0.006, y + 0.006], color=GOLD, lw=1.2, transform=ax.transAxes)
        for para in body.split("\n\n"):
            wrapped = textwrap.fill(para.strip(), width=92)
            lines = wrapped.count("\n") + 1
            ax.text(0.0, y, wrapped, color=DARK, fontsize=9.6, va="top", linespacing=1.42)
            y -= (lines * 0.021 + 0.015)
        y -= 0.012

    pdf.savefig(fig, facecolor="#FFFFFF")
    plt.close(fig)


def main():
    with PdfPages(OUT_PDF) as pdf:
        render_page(pdf, 1, "FIFA World Cup Data Analytics (1930-2026) — Project Overview & Status", [
            ("1. Project Overview", (
                "Title: FIFA World Cup Data Analytics — Historical Tournament Analysis, Team Performance, and Player Statistics (1930-2026).\n\n"
                "Scope: 23 tournament editions, 90 national teams, 209 stadiums, 9,406 players, 1,068 matches, 3,028 goals, "
                "2,136 team-match records, and 23,906 player appearances (1970-2026) across 10 normalized relational tables.\n\n"
                "Workflow: Excel (Data Preparation) -> SQL / SQLite (Relational Schema, Queries & Views) -> Python (EDA, SciPy & Charts) -> Power BI (Interactive Dashboard)."
            )),
            ("2. What Has Been Completed (Verified on Disk)", (
                "[DONE] Phase 1 - Data Discovery: All 10 raw CSV files verified unchanged in Data/Original/ with documented coverage boundaries.\n\n"
                "[DONE] Phase 2 - Project Design: Documentation/Methodology.md completed (scope, 6 derived metric formulas, zero-fabrication rules, 20 analytical questions).\n\n"
                "[DONE] Phase 3 - Excel & Cleaning: Python/Scripts/clean_data.py executed; removed 417 exact duplicates, standardized text/stages/positions, "
                "fixed shootout discrepancy, and generated Data/Cleaned/*.csv, Excel/FIFA_Data_Preparation.xlsx, Data_Quality_Report.xlsx, and Data_Dictionary.xlsx.\n\n"
                "[DONE] Phase 4 - SQL Database: All 11 SQL scripts (01-11) written and executed; SQL/Database/fifa_world_cup.db built with 0 FK violations and "
                "0 score mismatches (537 participations, 2,136 team_matches, 39 shootouts); SQL/Results/*.csv and Documentation/ERD.png generated.\n\n"
                "[DONE] Phase 5 (Code) & Phase 7 (Docs): All 9 Jupyter notebooks (01-09), run_analysis_and_charts.py, generate_report.py, run_all.py, requirements.txt, "
                "and full GitHub-ready README.md created. Charts 01 & 02 generated.\n\n"
                "[DONE] Phase 6 (Setup): Power BI custom theme (FIFA_WorldCup_Theme.json), 28 DAX measures (applied via TMDL View), 10 tables loaded with clean headers and relationships."
            )),
        ])

        render_page(pdf, 2, "FIFA World Cup Data Analytics (1930-2026) — Remaining Steps & Limitations", [
            ("3. What Remains to Finish 100%", (
                "[PENDING 1] Re-run `python run_all.py` (takes ~10 seconds): After fixing the `total_matches` column name in run_analysis_and_charts.py, "
                "re-running `python run_all.py` generates Charts 03-09, analytics_summary.json, and the 18-section academic Report/Final_Report.pdf.\n\n"
                "[PENDING 2] Build & Save Power BI Dashboard Pages (~10-15 minutes): Drag visuals onto the 5 pages in Power BI Desktop "
                "(Overview, Team Performance, Player Statistics, Match & Goal Analysis, Stadium & Attendance) following Dashboard_Specification.md and save as "
                "PowerBI/Dashboard/FIFA_World_Cup_Dashboard.pbix.\n\n"
                "[PENDING 3] Publish to GitHub (Optional): Run `git add .`, `git commit`, and `git push` when ready."
            )),
            ("4. Documented Data Limitations (Zero-Fabrication Policy)", (
                "- Player_Appearances covers 1970-2026 only (1930-1966 unavailable).\n\n"
                "- Match attendance is available for WC-2026 only (104 matches); 1930-2022 remain NULL (never replaced with 0).\n\n"
                "- City, country, and capacity metadata are NULL for the 16 S26-* stadiums in 2026.\n\n"
                "- Goals.penalty is NULL for WC-2026 (308 rows), and 79 players have NULL birth_date (excluded from age calculations).\n\n"
                "- 2026 player IDs are report-derived and noted for cross-era career totals."
            )),
        ])
    print(f"Status PDF generated at: {OUT_PDF}")


if __name__ == "__main__":
    main()
