"""
Master End-to-End Pipeline Runner — FIFA World Cup Data Analytics (1930-2026)

Executes all reproducible phases in order:
  1. Phase 3: Data Cleaning, Excel Workbook & Data Quality / Dictionary Export
  2. Phase 4: SQLite Database Build, FK Verification, SQL Query Exports & ERD
  3. Phase 5: Python EDA, SQL-vs-Python Cross-Validation, SciPy Tests & Charts
  4. Phase 7: Automated 18-Section Final PDF Report Generation
"""

import os
import sys

SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Python", "Scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import clean_data
import build_database
import run_analysis_and_charts
import generate_report
import generate_project_status_pdf


def main():
    print("=" * 72)
    print("PHASE 3: Data Cleaning, Excel Preparation & Data Quality Reports")
    print("=" * 72)
    clean_data.main()

    print("\n" + "=" * 72)
    print("PHASE 4: SQLite Database Build, Validation, SQL Exports & ERD")
    print("=" * 72)
    build_database.build_database()
    build_database.generate_erd()

    print("\n" + "=" * 72)
    print("PHASE 5: Python EDA, Statistical Tests & Visualization Suite")
    print("=" * 72)
    run_analysis_and_charts.main()

    print("\n" + "=" * 72)
    print("PHASE 7: Final 18-Section PDF Report & Status Summary Generation")
    print("=" * 72)
    generate_report.main()
    generate_project_status_pdf.main()

    print("\n" + "=" * 72)
    print("ALL AUTOMATED PIPELINE PHASES COMPLETED SUCCESSFULLY!")
    print("Next manual step (optional): Open Power BI Desktop and follow")
    print("PowerBI/Documentation/PowerBI_Step_By_Step_Guide.md to save the .pbix.")
    print("=" * 72)


if __name__ == "__main__":
    main()
