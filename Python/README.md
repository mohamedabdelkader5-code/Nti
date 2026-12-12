# Python & Google Colab Analytics Module — FIFA World Cup (1930–2026)

## Folder Structure
```text
Python/
├── README.md
├── requirements_colab.txt
├── notebooks/
│   └── FIFA_World_Cup_Analytics_Colab.ipynb   # Complete 18-section Google Colab notebook
├── source/
│   └── validate_sql_vs_python.py              # 14-KPI SQL vs Python cross-validation & Power BI Excel export
├── Scripts/
│   ├── clean_data.py                          # Phase 3: Cleaning & Excel workbooks
│   ├── build_database.py                      # Phase 4: SQLite DB, SQL exports & ERD
│   ├── run_analysis_and_charts.py             # Phase 5: EDA, SciPy tests & 9 charts
│   ├── generate_report.py                     # Phase 7: 18-section Final_Report.pdf
│   ├── generate_project_status_pdf.py         # Project status summary PDF
│   └── generate_presentation.py               # 6-slide editable PowerPoint & PDF
├── Notebooks/                                 # 9 modular local notebooks (01–09)
├── Visualizations/                            # Exported high-res charts & analytics_summary.json
└── outputs/                                   # SQL vs Python validation CSV & Power BI summary Excel
```

## Running in Google Colab
1. Open [Google Colab](https://colab.research.google.com/) and upload `Python/notebooks/FIFA_World_Cup_Analytics_Colab.ipynb`.
2. Run Cells 1–3: either **Mount Google Drive** (containing the 10 raw CSVs) OR **upload the 10 CSV files / ZIP directly** when prompted.
3. Run **Runtime → Run all** to execute all 18 sections cleanly (cleaning, in-memory SQLite validation, EDA, SciPy statistical tests, Dark Navy & Gold charts, and downloadable cleaned CSV + Power BI Excel exports).

## Running Locally (Windows CMD)
```cmd
cd /d "C:\Users\MSiv\Downloads\Nti project\Nti project"
pip install -r Python\requirements_colab.txt
python run_all.py
python Python\source\validate_sql_vs_python.py
```
