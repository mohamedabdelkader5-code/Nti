"""
FIFA World Cup Data Analytics (1930-2026)
Premium 6-Slide Executive Presentation Generator (.pptx + .pdf)

Outputs:
  - PowerBI/Dashboard/FIFA_World_Cup_Analytics_Presentation.pptx (fully editable 16:9)
  - PowerBI/Dashboard/FIFA_World_Cup_Analytics_Presentation.pdf  (widescreen 16:9 PDF)

Grounded 100% in verified project artifacts, SQL validation results, and real
technical challenges encountered during development. Zero fabricated numbers.
"""

import glob
import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(BASE_DIR, "PowerBI", "Dashboard")
PPTX_PATH = os.path.join(OUT_DIR, "FIFA_World_Cup_Analytics_Presentation.pptx")
PDF_PATH = os.path.join(OUT_DIR, "FIFA_World_Cup_Analytics_Presentation.pdf")
REG_DIR = os.path.join(OUT_DIR, "FIFA_World_Cup_Dashboard.Report", "StaticResources", "RegisteredResources")
ASSETS_DIR = os.path.join(BASE_DIR, "PowerBI", "Assets")
ERD_PATH = os.path.join(BASE_DIR, "Documentation", "ERD.png")
BRAIN_DIR = r"C:\Users\MSiv\.gemini\antigravity\brain\3aeac2b5-1be7-453e-b45c-39b152129d8e"

# Brand Palette
NAVY = RGBColor(0x0B, 0x16, 0x2C)
SLATE = RGBColor(0x14, 0x23, 0x3D)
CARD_DARK = RGBColor(0x1B, 0x2D, 0x4D)
GOLD = RGBColor(0xD4, 0xAF, 0x37)
TEAL = RGBColor(0x2D, 0xD4, 0xBF)
BLUE = RGBColor(0x60, 0xA5, 0xFA)
CORAL = RGBColor(0xF8, 0x71, 0x71)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0xCB, 0xD5, 0xE1)
BORDER = RGBColor(0x26, 0x3E, 0x63)


def find_image(base_name: str):
    """Locate a local image asset in RegisteredResources, PowerBI/Assets, or artifact dir."""
    candidates = [
        os.path.join(REG_DIR, f"{base_name}.jpg"),
        os.path.join(ASSETS_DIR, f"{base_name}.jpg"),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    matches = glob.glob(os.path.join(BRAIN_DIR, f"{base_name}_*.jpg"))
    return matches[0] if matches else None


def set_slide_bg(slide, color=NAVY):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color=SLATE, border_color=None, border_pt=1.0, rounded=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.06
    return shp


def add_textbox(slide, x, y, w, h, text, size=12, color=WHITE, bold=False, align=PP_ALIGN.LEFT, font="Segoe UI"):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=10.5, color=MUTED, bold_prefix=True, space_after=5):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if bold_prefix and ":" in item:
            prefix, rest = item.split(":", 1)
            r1 = p.add_run()
            r1.text = "• " + prefix + ":"
            r1.font.name = "Segoe UI"
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = TEAL
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = "Segoe UI"
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = "• " + item
            r.font.name = "Segoe UI"
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tb


def add_header(slide, title, subtitle, slide_num):
    add_rect(slide, 0, 0, 13.333, 1.02, fill_color=SLATE, rounded=False)
    add_rect(slide, 0, 1.02, 13.333, 0.04, fill_color=GOLD, rounded=False)
    add_textbox(slide, 0.45, 0.14, 11.2, 0.48, title, size=23, color=WHITE, bold=True)
    add_textbox(slide, 0.45, 0.60, 11.2, 0.32, subtitle, size=11.5, color=GOLD, bold=True)
    add_textbox(slide, 12.1, 0.30, 0.85, 0.36, f"{slide_num} / 6", size=11, color=MUTED, bold=True, align=PP_ALIGN.RIGHT)


def add_notes(slide, text):
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


def build_pptx():
    prs = Presentation()
    prs.slide_width = Inches(13.333)   # 16:9 Widescreen
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1 — PROJECT INTRODUCTION
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, NAVY)

    # Top hero image band (right-aligned stadium photography)
    hero_img = find_image("hero_overview_stadium")
    if hero_img:
        s1.shapes.add_picture(hero_img, Inches(0), Inches(0), width=Inches(13.333), height=Inches(2.85))
    # Dark translucent-feel banner card over hero left
    add_rect(s1, 0, 2.85, 13.333, 0.05, fill_color=GOLD, rounded=False)
    add_rect(s1, 0.45, 0.35, 8.9, 2.15, fill_color=NAVY, border_color=GOLD, border_pt=1.5, rounded=True)

    add_textbox(s1, 0.70, 0.48, 8.4, 0.30, "GRADUATION PROJECT  |  DATA ANALYSIS TRACK", size=10.5, color=GOLD, bold=True)
    add_textbox(s1, 0.70, 0.80, 8.4, 0.60, "FIFA WORLD CUP DATA ANALYTICS (1930–2026)", size=25, color=WHITE, bold=True)
    add_textbox(s1, 0.70, 1.44, 8.4, 0.36, "From Historical Football Data to Intelligent Business Insights", size=13.5, color=TEAL, bold=True)
    add_textbox(s1, 0.70, 1.88, 8.4, 0.50,
                "End-to-end analytics pipeline transforming 96 years of FIFA Men's World Cup records "
                "into a validated SQLite database, statistical Python insights, and a 5-page Power BI dashboard.",
                size=10.5, color=MUTED)

    trophy_img = find_image("accent_gold_trophy")
    if trophy_img:
        add_rect(s1, 10.95, 0.35, 1.95, 2.15, fill_color=NAVY, border_color=GOLD, border_pt=1.5, rounded=True)
        s1.shapes.add_picture(trophy_img, Inches(11.08), Inches(0.45), width=Inches(1.69), height=Inches(1.95))

    # Left column: Objectives & Why It Matters + Tech Stack
    add_rect(s1, 0.45, 3.15, 6.0, 2.20, fill_color=SLATE, border_color=BORDER, rounded=True)
    add_textbox(s1, 0.65, 3.25, 5.6, 0.34, "PROJECT OBJECTIVE & VALUE", size=12.5, color=GOLD, bold=True)
    add_bullets(s1, 0.65, 3.62, 5.6, 1.65, [
        "Objective: Answer 20 structured analytical questions across tournament evolution, national teams, match dynamics, players, and stadiums.",
        "Why It Matters: Demonstrates real-world BI engineering—enforcing a strict Zero-Fabrication Policy, FK integrity, and SQL-vs-Python cross-validation.",
        "Core Stack: Excel (prep) • Python (pandas, NumPy, SciPy, Matplotlib, Seaborn) • SQL (SQLite 3) • Power BI (PBIP/PBIR, Power Query M, DAX, TMDL).",
    ], size=10.5, space_after=6)

    # Right column: Architecture Flow Diagram (6 connected nodes)
    add_rect(s1, 6.70, 3.15, 6.18, 3.95, fill_color=SLATE, border_color=GOLD, border_pt=1.2, rounded=True)
    add_textbox(s1, 6.90, 3.25, 5.8, 0.34, "END-TO-END ANALYTICS ARCHITECTURE", size=12.5, color=GOLD, bold=True)

    steps = [
        ("1. Raw Data (10 CSVs)", "Data/Original/ preserved read-only (1930–2026)"),
        ("2. Python Data Cleaning & EDA", "clean_data.py, 9 Notebooks, SciPy tests & 9 charts"),
        ("3. SQL Database & Queries", "10-table SQLite DB, 11 SQL scripts, 4 fan-out-safe views"),
        ("4. Power BI Data Model", "PBIP/TMDL, Power Query M types, 31 DAX measures"),
        ("5. Interactive 5-Page Dashboard", "Overview, Teams, Players, Matches & Stadiums"),
        ("6. Business Insights & Report", "Verified KPIs & 18-section automated PDF report"),
    ]
    for i, (st_title, st_desc) in enumerate(steps):
        y_box = 3.68 + i * 0.54
        add_rect(s1, 6.95, y_box, 5.68, 0.44, fill_color=CARD_DARK, border_color=TEAL if i % 2 == 0 else GOLD, border_pt=1.0, rounded=True)
        add_textbox(s1, 7.08, y_box + 0.04, 2.35, 0.34, st_title, size=9.8, color=WHITE, bold=True)
        add_textbox(s1, 9.45, y_box + 0.06, 3.10, 0.32, st_desc, size=8.8, color=MUTED)

    # Bottom left tech pills
    pills = [("PYTHON", "pandas • SciPy • Matplotlib"), ("SQL / SQLITE", "10 Tables • 11 Scripts"), ("POWER BI", "5 Pages • 31 DAX")]
    for idx, (pt, pd_txt) in enumerate(pills):
        px = 0.45 + idx * 2.04
        add_rect(s1, px, 5.55, 1.92, 1.55, fill_color=CARD_DARK, border_color=GOLD, border_pt=1.0, rounded=True)
        add_textbox(s1, px + 0.08, 5.75, 1.76, 0.36, pt, size=12, color=GOLD, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(s1, px + 0.08, 6.18, 1.76, 0.70, pd_txt, size=9.5, color=WHITE, align=PP_ALIGN.CENTER)

    add_notes(s1, (
        "Speaker Notes (Slide 1): Introduce the FIFA World Cup Data Analytics (1930–2026) graduation project. "
        "Emphasize that this is not just a chart deck—it is a full end-to-end analytics pipeline from 10 raw CSVs "
        "through Python cleaning/EDA, a normalized SQLite relational database with 11 SQL scripts, to a 5-page Power BI "
        "PBIP dashboard with 31 DAX measures, built under a strict Zero-Fabrication Policy."
    ))

    # =========================================================================
    # SLIDE 2 — DATA UNDERSTANDING & DATA QUALITY CHALLENGES
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2, NAVY)
    add_header(s2, "DATA UNDERSTANDING & QUALITY CHALLENGES",
               "10-Table Relational Dataset (1930–2026)  |  Strict Zero-Fabrication Policy", 2)

    # Top 6 Verified KPI Cards
    kpis_s2 = [
        ("23", "Tournaments"), ("90", "National Teams"), ("209", "Stadiums"),
        ("9,406", "Players"), ("1,068", "Matches"), ("3,028", "Goals")
    ]
    for i, (val, lbl) in enumerate(kpis_s2):
        kx = 0.45 + i * 2.09
        add_rect(s2, kx, 1.25, 1.97, 1.05, fill_color=SLATE, border_color=GOLD, border_pt=1.2, rounded=True)
        add_textbox(s2, kx + 0.05, 1.33, 1.87, 0.50, val, size=24, color=GOLD if i % 2 == 0 else TEAL, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(s2, kx + 0.05, 1.88, 1.87, 0.30, lbl, size=10.5, color=MUTED, bold=True, align=PP_ALIGN.CENTER)

    # Left: 10 Entities Schema Overview
    add_rect(s2, 0.45, 2.50, 5.55, 4.60, fill_color=SLATE, border_color=BORDER, rounded=True)
    add_textbox(s2, 0.65, 2.62, 5.15, 0.35, "10 NORMALIZED RELATIONAL ENTITIES", size=12.5, color=GOLD, bold=True)
    entities = [
        "Dimensions (4): Tournaments (23), Teams (90), Stadiums (209), Players (9,406).",
        "Core Match Facts (2): Matches (1,068 rows) & Team_Matches (2,136 rows = 2 per match).",
        "Event & Roster Facts (4): Goals (3,028), Player_Appearances (23,906), Squads (12,224), Participations (537).",
        "Own-Goal Attribution: Goals separates credited team_id from scorer player_team_id.",
        "Shootout Rule: Penalty shootout goals are excluded from match totals; shootouts count as Draws in Team_Matches.result.",
    ]
    add_bullets(s2, 0.65, 3.05, 5.15, 3.90, entities, size=10.5, space_after=8)

    # Right: Data Quality Challenges Infographic
    add_rect(s2, 6.22, 2.50, 6.66, 4.60, fill_color=SLATE, border_color=GOLD, border_pt=1.1, rounded=True)
    add_textbox(s2, 6.42, 2.62, 6.25, 0.35, "VERIFIED DATA QUALITY CHALLENGES & ZERO-FABRICATION", size=12.5, color=GOLD, bold=True)

    dq_cards = [
        ("417 Exact Duplicate Rows", "Removed across 8 tables (Player_Appearances 191, Squads 97, Players 75, Goals 24, Team_Matches 17, Matches 8, Participations 4, Stadiums 1)."),
        ("Text Placeholders & Missing Dates", "Players[birth_date] had 79 NULLs + 76 'not available' strings = 155 missing values; preserved as NULL (never fabricated)."),
        ("Historical Coverage Boundaries", "Player_Appearances covers 1970–2026 ONLY; Matches[attendance] covers WC-2026 ONLY (964 historical NULLs never set to 0)."),
        ("Incomplete 2026 Metadata", "16 S26-* stadiums lack city/country/capacity; Goals[penalty] has 308 NULLs in 2026; 2026 player IDs are report-derived."),
    ]
    for i, (ct, cd) in enumerate(dq_cards):
        cy = 3.06 + i * 0.96
        add_rect(s2, 6.42, cy, 6.26, 0.85, fill_color=CARD_DARK, border_color=CORAL if i >= 2 else TEAL, border_pt=1.0, rounded=True)
        add_textbox(s2, 6.56, cy + 0.06, 6.0, 0.28, ct, size=10.5, color=WHITE, bold=True)
        add_textbox(s2, 6.56, cy + 0.34, 6.0, 0.48, cd, size=9.2, color=MUTED)

    add_notes(s2, (
        "Speaker Notes (Slide 2): Walk the TA through the 10-table schema and verified row counts. Highlight our "
        "Zero-Fabrication Policy: instead of replacing 964 missing historical attendance records with 0 (which would "
        "corrupt averages) or inventing 155 missing birth dates, all true historical gaps are preserved as NULL and "
        "documented transparently across SQL, Python, and Power BI."
    ))

    # =========================================================================
    # SLIDE 3 — PYTHON: DATA CLEANING & EXPLORATORY ANALYSIS
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3, NAVY)
    add_header(s3, "PYTHON — DATA PROCESSING & EXPLORATORY ANALYSIS",
               "Pandas • NumPy • SciPy • Matplotlib • Seaborn • OpenPyXL  |  9 Jupyter Notebooks", 3)

    # Left: Pipeline & Verified Script Architecture
    add_rect(s3, 0.45, 1.25, 4.45, 5.85, fill_color=SLATE, border_color=BORDER, rounded=True)
    add_textbox(s3, 0.65, 1.38, 4.05, 0.34, "AUTOMATED PYTHON PIPELINE", size=12.5, color=GOLD, bold=True)
    py_steps = [
        "1. Read-Only Ingestion: Load 10 raw CSVs from Data/Original/ as strings to prevent silent type corruption.",
        "2. Profiling & Dedup: Profile nulls/PKs and drop 417 exact duplicates.",
        "3. Standardization: Trim whitespace, fix host_country ('mexico'→'Mexico', WC-1966='England'), confederations, 20 stage_name variants, and GK/DF/MF/FW positions.",
        "4. Excel Exports: Generate FIFA_Data_Preparation.xlsx, Data_Quality_Report.xlsx, Data_Dictionary.xlsx.",
        "5. EDA & SciPy Stats: 9 Jupyter Notebooks + Chi-square host-advantage test + 9 publication charts.",
        "6. Master Runner: Single-command run_all.py executes Phases 3, 4, 5 & 7 end-to-end.",
    ]
    add_bullets(s3, 0.65, 1.80, 4.05, 5.15, py_steps, size=10.0, space_after=7)

    # Right: 3 Real Technical Challenges (PROBLEM -> SOLUTION -> RESULT)
    add_textbox(s3, 5.15, 1.25, 7.75, 0.34, "REAL TECHNICAL CHALLENGES & SOLUTIONS (EVIDENCE-BASED)", size=12.5, color=GOLD, bold=True)

    py_challenges = [
        (
            "CHALLENGE 1 — Cross-Table Penalty Shootout Mismatch (2026-M088-AUS-EGY)",
            "Problem: Shootout scores (2–4) and Team_Matches.shootout_result existed, but Matches.penalty_shootout was 0.",
            "Solution: Added deterministic rule in clean_data.py: set penalty_shootout = 1 where shootout scores are non-null.",
            "Result: Matches (39) and Team_Matches (39) reconciled with 0 discrepancies."
        ),
        (
            "CHALLENGE 2 — Missing Team_Matches.side (17 Rows) & 20 Stage Name Variants",
            "Problem: 17 Team_Matches rows lacked 'home'/'away'; Matches.stage_name had 20 casing/naming variants + 8 blanks.",
            "Solution: Derived missing side directly from Matches.home_team_id/away_team_id; mapped canonical stages + group_name inference.",
            "Result: 100% populated side values (2,136 rows) and clean stage groupings across all 1,068 matches."
        ),
        (
            "CHALLENGE 3 — View Column Mismatch & NumPy JSON Serialization",
            "Problem: run_analysis_and_charts.py queried 'matches_played' while vw_Tournament_Summary exposed 'total_matches'; NumPy int64 breaks json.dump.",
            "Solution: Aligned script & Notebook 04 to 'total_matches' and added default=lambda x: x.item() serializer.",
            "Result: Full 9-chart suite and analytics_summary.json execute cleanly with 100% SQL-vs-Python agreement."
        ),
    ]
    for i, (ch_t, pr, so, re_t) in enumerate(py_challenges):
        cy = 1.66 + i * 1.83
        add_rect(s3, 5.15, cy, 7.73, 1.70, fill_color=SLATE, border_color=GOLD if i == 0 else TEAL, border_pt=1.1, rounded=True)
        add_textbox(s3, 5.33, cy + 0.08, 7.38, 0.30, ch_t, size=10.8, color=GOLD, bold=True)
        add_bullets(s3, 5.33, cy + 0.40, 7.38, 1.24, [pr, so, re_t], size=9.6, space_after=4)

    add_notes(s3, (
        "Speaker Notes (Slide 3): Emphasize that every Python challenge shown here was genuinely discovered in this "
        "dataset—like match 2026-M088-AUS-EGY having shootout scores but penalty_shootout=0, deriving 17 missing "
        "home/away flags from Matches rather than guessing, and resolving the vw_Tournament_Summary column mismatch."
    ))

    # =========================================================================
    # SLIDE 4 — SQL: DATABASE DESIGN & ANALYTICAL QUERIES
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4, NAVY)
    add_header(s4, "SQL — RELATIONAL DATABASE DESIGN & ANALYTICS",
               "SQLite 3 (fifa_world_cup.db)  |  10 Tables • 17 Indexes • 11 SQL Scripts • 4 Power BI Views", 4)

    # Left: Embedded Real ERD Image + Validation KPI Badge
    add_rect(s4, 0.45, 1.25, 6.25, 4.15, fill_color=SLATE, border_color=GOLD, border_pt=1.2, rounded=True)
    add_textbox(s4, 0.62, 1.32, 5.9, 0.30, "NORMALIZED 10-TABLE SCHEMA (ACTUAL PROJECT ERD)", size=11, color=GOLD, bold=True)
    if os.path.exists(ERD_PATH):
        s4.shapes.add_picture(ERD_PATH, Inches(0.55), Inches(1.66), width=Inches(6.05), height=Inches(3.62))

    # Validation strip under ERD
    add_rect(s4, 0.45, 5.55, 6.25, 1.55, fill_color=CARD_DARK, border_color=TEAL, border_pt=1.2, rounded=True)
    add_textbox(s4, 0.62, 5.63, 5.9, 0.30, "SQL VALIDATION & PYTHON CROSS-VALIDATION (100% PASS)", size=11, color=TEAL, bold=True)
    add_bullets(s4, 0.62, 5.95, 5.9, 1.10, [
        "FK & Score Integrity: PRAGMA foreign_key_check = 0 violations | Matches vs Goals score_mismatch_count = 0.",
        "Grain Reconciliation: Participations 537 = SUM(count_teams) | Team_Matches 2,136 = Matches × 2 | Shootouts 39 = 39.",
        "SQL vs Python Agreement: 1,068 matches, 3,028 goals, 2.84 avg goals/match verified identical.",
    ], size=9.2, space_after=3)

    # Right: SQL Challenges & Solutions
    add_textbox(s4, 6.92, 1.25, 5.95, 0.34, "SQL CHALLENGES & ENGINEERING SOLUTIONS", size=12.5, color=GOLD, bold=True)
    sql_challenges = [
        (
            "1. Preventing Multi-Fact Join Fan-Out",
            "Problem: Joining Matches directly to both Goals and Player_Appearances multiplies rows and inflates aggregates.",
            "Solution: Pre-aggregated each fact table at its exact grain in CTEs inside 11_PowerBI_Views.sql (vw_Tournament_Summary, vw_Team_Performance, vw_Player_Career_Stats).",
            "Result: Zero double-counting across all 20 analytical queries and Power BI views."
        ),
        (
            "2. Co-Hosted Tournaments & Own-Goal Attribution",
            "Problem: Co-hosts stored as comma-separated strings ('Korea, Japan'; 'Canada, Mexico, United States'); own goals differ between team_id and player_team_id.",
            "Solution: Wrote WITH RECURSIVE host-splitting CTE (06_Tournament_Analysis.sql) and filtered own_goal = 0 on player_team_id (08_Player_Analysis.sql).",
            "Result: Accurate individual host counts and clean player scoring leaderboards."
        ),
        (
            "3. Strict FK Load Ordering & Portable Engine",
            "Problem: Enforced foreign keys fail if fact tables load before dimensions; needed zero-server portability.",
            "Solution: Chose SQLite 3 with PRAGMA foreign_keys = ON and deterministic 10-table load order (Dimensions → Matches → Facts) in build_database.py.",
            "Result: Reproducible 5.3 MB relational DB passing all 5 validation queries."
        ),
    ]
    for i, (t, p, s, r) in enumerate(sql_challenges):
        cy = 1.66 + i * 1.83
        add_rect(s4, 6.92, cy, 5.96, 1.70, fill_color=SLATE, border_color=GOLD if i == 0 else BORDER, border_pt=1.1, rounded=True)
        add_textbox(s4, 7.08, cy + 0.06, 5.65, 0.28, t, size=10.5, color=GOLD, bold=True)
        add_bullets(s4, 7.08, cy + 0.36, 5.65, 1.28, [p, s, r], size=9.2, space_after=3)

    add_notes(s4, (
        "Speaker Notes (Slide 4): Point to the actual ERD generated from our SQLite schema. Highlight the fan-out "
        "prevention pattern in 11_PowerBI_Views.sql (aggregating Goals and Player_Appearances separately before joining) "
        "and the recursive CTE for co-hosted World Cups, plus 0 FK violations and 0 score mismatches."
    ))

    # =========================================================================
    # SLIDE 5 — POWER BI: DATA MODEL & INTERACTIVE DASHBOARD
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5, NAVY)
    add_header(s5, "POWER BI — DATA MODELING & VISUAL ANALYTICS",
               "PBIP / PBIR v2.0.0  |  10 Tables • 31 DAX Measures • Custom Theme • 5 Executive Pages", 5)

    # Left: 5 Dashboard Pages + Coverage Rules + Visual Preview
    add_rect(s5, 0.45, 1.25, 5.75, 3.65, fill_color=SLATE, border_color=GOLD, border_pt=1.2, rounded=True)
    add_textbox(s5, 0.65, 1.36, 5.35, 0.34, "5 INTERACTIVE DASHBOARD PAGES (1920 × 1080)", size=12, color=GOLD, bold=True)
    pbi_pages = [
        "1. Overview: Hero stadium banner, 5 KPIs, Matches & Goals Over Time, Top 10 Champions, Historical Insights.",
        "2. Team Performance: Top 10 Wins, Goals, Goal Difference, Wins vs Losses, full Team Comparison table.",
        "3. Player Statistics: Top 10 Scorers, Appearances (1970–2026), Goals/App (min 5 apps), Tournament combo.",
        "4. Match & Goal Analysis: Matches/Goals/Avg by Year, Stage distribution, Extra Time donut, Shootouts.",
        "5. Stadium & Attendance: Top 10 Attendance (2026), Stadiums by Country, Stage comparison, Match table.",
    ]
    add_bullets(s5, 0.65, 1.76, 5.35, 3.05, pbi_pages, size=9.8, space_after=6)

    # Bottom-left: Stadium image + Data Limitations Handling
    arena_img = find_image("hero_modern_arena")
    add_rect(s5, 0.45, 5.08, 5.75, 2.02, fill_color=CARD_DARK, border_color=TEAL, border_pt=1.1, rounded=True)
    if arena_img:
        s5.shapes.add_picture(arena_img, Inches(0.55), Inches(5.18), width=Inches(2.05), height=Inches(1.82))
    add_textbox(s5, 2.72, 5.16, 3.38, 0.30, "COVERAGE LIMITATIONS IN BI", size=10.5, color=GOLD, bold=True)
    add_bullets(s5, 2.72, 5.48, 3.38, 1.55, [
        "Page 3 Banner: Appearances strictly labeled 1970–2026 only.",
        "Page 5 Banner: Attendance scoped to WC-2026 (964 NULLs excluded, never 0).",
        "Non-Blank Filters: Excluded NULL winners & incomplete 2026 stadium countries.",
    ], size=8.8, space_after=4)

    # Right: Real Power BI Challenges & Solutions
    add_textbox(s5, 6.45, 1.25, 6.42, 0.34, "POWER BI CHALLENGES & SOLUTIONS", size=12.5, color=GOLD, bold=True)
    pbi_challenges = [
        (
            "1. CSV Type Inference & Unpromoted Headers",
            "Problem: Participations & Players imported as Column1/Column2; Matches[attendance] defaulted to Text (first 200 rows blank); 76 'not available' strings in birth_date.",
            "Solution: Applied Power Query M header promotion, replaced '' & 'not available' with null, cast attendance → Int64.Type & birth_date → Date (en-US).",
            "Result: 964 attendance NULLs & 155 birth_date NULLs preserved; AVERAGE/SUM attendance DAX works cleanly."
        ),
        (
            "2. Bulk DAX Deployment via TMDL View",
            "Problem: Creating 28+ measures manually is error-prone; initial multi-line VAR...RETURN expressions triggered TMDL parser errors.",
            "Solution: Normalized TMDL measures to clean single-line syntax + added 3 supporting measures directly in _Measures.tmdl (31 total).",
            "Result: Instant, repeatable deployment with 0 DAX syntax errors."
        ),
        (
            "3. Persistent Local Imagery & Unified PBIR Styling",
            "Problem: External image URLs break offline; PBIP requires formal RegisteredResources packaging for persistent visuals.",
            "Solution: Registered FIFA_WorldCup_Theme.json + 6 custom hero/trophy assets in report.json using ResourcePackageItem references.",
            "Result: Consistent Dark Navy & Gold executive UI across all 5 pages."
        ),
    ]
    for i, (t, p, s, r) in enumerate(pbi_challenges):
        cy = 1.66 + i * 1.83
        add_rect(s5, 6.45, cy, 6.43, 1.70, fill_color=SLATE, border_color=GOLD if i == 0 else BORDER, border_pt=1.1, rounded=True)
        add_textbox(s5, 6.62, cy + 0.06, 6.10, 0.28, t, size=10.5, color=GOLD, bold=True)
        add_bullets(s5, 6.62, cy + 0.36, 6.10, 1.28, [p, s, r], size=9.2, space_after=3)

    add_notes(s5, (
        "Speaker Notes (Slide 5): Explain why Matches[attendance] originally imported as Text (Power BI only scans "
        "the first 200 rows where 1930–1966 attendance is blank) and how fixing it in Power Query M unlocked the "
        "2026 Attendance DAX measures without converting any NULL to zero. Highlight TMDL View and PBIR v2.0.0."
    ))

    # =========================================================================
    # SLIDE 6 — FINAL RESULTS, ACHIEVEMENTS & LESSONS LEARNED
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6, NAVY)
    add_header(s6, "PROJECT RESULTS & KEY TAKEAWAYS",
               "Verified Historical Insights, End-to-End Deliverables & Technical Lessons Learned", 6)

    # Top Verified Results Strip
    res_kpis = [
        ("2.84", "Avg Goals / Match"),
        ("5.38", "Peak Avg (1954)"),
        ("Brazil (5)", "Most Titles & 79 Wins"),
        ("39", "Penalty Shootouts"),
        ("100%", "SQL = Python Match"),
    ]
    for i, (rv, rl) in enumerate(res_kpis):
        rx = 0.45 + i * 2.52
        add_rect(s6, rx, 1.24, 2.38, 1.02, fill_color=SLATE, border_color=GOLD, border_pt=1.2, rounded=True)
        add_textbox(s6, rx + 0.05, 1.32, 2.28, 0.46, rv, size=20, color=GOLD if i % 2 == 0 else TEAL, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(s6, rx + 0.05, 1.84, 2.28, 0.30, rl, size=9.8, color=MUTED, bold=True, align=PP_ALIGN.CENTER)

    # Left: Key Achievements & Verified Insights
    add_rect(s6, 0.45, 2.46, 6.10, 3.45, fill_color=SLATE, border_color=BORDER, rounded=True)
    add_textbox(s6, 0.65, 2.58, 5.70, 0.34, "FINAL PROJECT ACHIEVEMENTS", size=12.5, color=GOLD, bold=True)
    achievements = [
        "Python Pipeline: Automated cleaning (417 duplicates removed), 3 Excel workbooks, 9 Jupyter Notebooks, SciPy tests & 9 charts.",
        "SQL Database: 10-table SQLite DB (0 FK violations, 0 score mismatches), 11 modular SQL scripts, 4 fan-out-safe views & ERD.",
        "Power BI Dashboard: 5 executive pages, 31 validated DAX measures, custom Dark Navy & Gold theme, embedded local photography.",
        "Verified Insights: Tournament grew 13 → 48 teams (18 → 104 matches); Brazil leads with 5 titles, 79 wins & +135 GD; statistically significant host-nation advantage.",
        "Documentation: 18-section automated PDF report, full Methodology, Data Dictionary & GitHub-ready repository.",
    ]
    add_bullets(s6, 0.65, 2.98, 5.70, 2.85, achievements, size=9.8, space_after=6)

    # Right: What I Learned
    add_rect(s6, 6.78, 2.46, 6.10, 3.45, fill_color=SLATE, border_color=TEAL, border_pt=1.1, rounded=True)
    add_textbox(s6, 6.98, 2.58, 5.70, 0.34, "WHAT I LEARNED", size=12.5, color=TEAL, bold=True)
    learned = [
        "Data Cleaning & Integrity: Never fabricate missing historical records; preserve NULL semantics.",
        "Relational Modeling: Designing normalized schemas, PK/FK constraints, and preventing multi-fact join fan-out.",
        "SQL Analytical Thinking: Using CTEs, recursive queries, and grain-safe aggregations for 20 business questions.",
        "Python Data Analysis: Reproducible scripting, SciPy statistical testing, and cross-validating SQL results.",
        "Power BI & DAX: Power Query M type hygiene, TMDL semantic modeling, and coverage-aware DAX measures.",
        "Analytical Storytelling: Turning raw historical football data into clear, executive-ready visual narratives.",
    ]
    add_bullets(s6, 6.98, 2.98, 5.70, 2.85, learned, size=9.8, space_after=5)

    # Bottom Closing Banner
    add_rect(s6, 0.45, 6.12, 12.43, 1.05, fill_color=CARD_DARK, border_color=GOLD, border_pt=1.5, rounded=True)
    add_textbox(s6, 0.70, 6.22, 9.8, 0.44, "FROM RAW DATA TO MEANINGFUL INSIGHTS", size=18, color=GOLD, bold=True)
    add_textbox(s6, 0.70, 6.66, 9.8, 0.36, "Thank You  —  Questions & Live Power BI Walkthrough", size=12.5, color=WHITE, bold=True)
    if trophy_img:
        s6.shapes.add_picture(trophy_img, Inches(11.75), Inches(6.20), width=Inches(0.90), height=Inches(0.90))

    add_notes(s6, (
        "Speaker Notes (Slide 6): Conclude by summarizing the verified end-to-end deliverables and key World Cup "
        "findings. Emphasize the core engineering takeaways—Zero-Fabrication data quality, fan-out-safe SQL design, "
        "SQL-vs-Python cross-validation, and PBIP/DAX modeling—then invite questions from the teaching assistant."
    ))

    os.makedirs(OUT_DIR, exist_ok=True)
    prs.save(PPTX_PATH)
    print(f"Editable 6-slide PowerPoint saved to: {PPTX_PATH}")
    return len(prs.slides)


def export_pdf():
    """Export PPTX to PDF using PowerPoint COM on Windows (exact visual fidelity), with matplotlib fallback."""
    try:
        import comtypes.client  # noqa: F401
        powerpoint = comtypes.client.CreateObject("PowerPoint.Application")
        powerpoint.Visible = 1
        deck = powerpoint.Presentations.Open(PPTX_PATH, WithWindow=False)
        deck.SaveAs(PDF_PATH, 32)  # 32 = ppSaveAsPDF
        deck.Close()
        powerpoint.Quit()
        print(f"PDF exported directly from PowerPoint to: {PDF_PATH}")
        return
    except Exception:
        pass

    try:
        import win32com.client  # noqa: F401
        powerpoint = win32com.client.Dispatch("PowerPoint.Application")
        deck = powerpoint.Presentations.Open(PPTX_PATH, WithWindow=False)
        deck.SaveAs(PDF_PATH, 32)
        deck.Close()
        powerpoint.Quit()
        print(f"PDF exported directly via win32com PowerPoint to: {PDF_PATH}")
        return
    except Exception:
        pass

    # Clean fallback: render 6-slide 16:9 widescreen PDF via matplotlib PdfPages
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages

    slides_summary = [
        ("SLIDE 1 — FIFA WORLD CUP DATA ANALYTICS (1930–2026)",
         "From Historical Football Data to Intelligent Business Insights",
         [
             "• End-to-end analytics pipeline: Raw Data (10 CSVs) → Python Cleaning & EDA → SQLite DB & Queries → Power BI Model → 5-Page Dashboard → Insights.",
             "• Technologies: Excel (OpenPyXL), Python (pandas, NumPy, SciPy, Matplotlib, Seaborn), SQL (SQLite 3), Power BI (PBIP/PBIR, Power Query M, DAX, TMDL).",
             "• Strict Zero-Fabrication Policy with 100% SQL-vs-Python KPI cross-validation.",
         ]),
        ("SLIDE 2 — DATA UNDERSTANDING & QUALITY CHALLENGES",
         "23 Tournaments | 90 Teams | 209 Stadiums | 9,406 Players | 1,068 Matches | 3,028 Goals",
         [
             "• 10 Normalized Entities: Tournaments, Teams, Stadiums, Players, Matches, Participations, Squads, Team_Matches, Player_Appearances, Goals.",
             "• 417 exact duplicates removed across 8 tables; 79 NULL + 76 'not available' birth dates = 155 preserved as NULL.",
             "• Coverage Boundaries: Player_Appearances (1970–2026 only); Attendance (WC-2026 only; 964 historical NULLs never set to 0).",
         ]),
        ("SLIDE 3 — PYTHON: DATA PROCESSING & EXPLORATORY ANALYSIS",
         "Pandas • NumPy • SciPy • Matplotlib • Seaborn • 9 Jupyter Notebooks",
         [
             "• Challenge 1: Fixed shootout flag discrepancy on 2026-M088-AUS-EGY → Matches (39) & Team_Matches (39) reconciled.",
             "• Challenge 2: Derived 17 missing Team_Matches.side values from Matches; standardized 20 stage_name variants & positions.",
             "• Challenge 3: Aligned vw_Tournament_Summary 'total_matches' column & added NumPy-safe JSON serializer → 9 charts + summary pass.",
         ]),
        ("SLIDE 4 — SQL: DATABASE DESIGN & ANALYTICS",
         "SQLite 3 (fifa_world_cup.db) | 10 Tables • 17 Indexes • 11 SQL Scripts • 4 Views",
         [
             "• Challenge 1 (Fan-Out): Pre-aggregated fact tables in CTEs inside 11_PowerBI_Views.sql → 0 double-counting.",
             "• Challenge 2 (Co-Hosts & Own Goals): Recursive CTE splits co-hosts; own_goal = 0 on player_team_id ensures accurate scorer stats.",
             "• Validation: PRAGMA foreign_key_check = 0 violations; score_mismatch_count = 0; 100% KPI match with Python.",
         ]),
        ("SLIDE 5 — POWER BI: DATA MODELING & VISUAL ANALYTICS",
         "PBIP / PBIR v2.0.0 | 5 Executive Pages | 31 DAX Measures | Custom Theme",
         [
             "• 5 Pages: Overview, Team Performance, Player Statistics (1970–2026 banner), Match & Goal Analysis, Stadium & Attendance (2026 banner).",
             "• Challenge 1: Fixed unpromoted CSV headers & Text attendance/birth_date in Power Query M → 964 & 155 NULLs preserved.",
             "• Challenge 2: Deployed 31 DAX measures cleanly via single-line TMDL & packaged 6 local images in RegisteredResources.",
         ]),
        ("SLIDE 6 — PROJECT RESULTS & KEY TAKEAWAYS",
         "FROM RAW DATA TO MEANINGFUL INSIGHTS — Thank You",
         [
             "• Verified KPIs: 23 Editions, 1,068 Matches, 3,028 Goals (2.84/match), Peak 5.38 (1954), Brazil leads (5 titles, 79 wins, +135 GD).",
             "• What I Learned: Zero-fabrication cleaning, relational design, fan-out-safe SQL, Python EDA/SciPy, Power BI/DAX & storytelling.",
             "• Note: For exact PowerPoint slide rendering to PDF, open the .pptx in PowerPoint → File → Export → Create PDF.",
         ]),
    ]

    with PdfPages(PDF_PATH) as pdf:
        for idx, (title, sub, bullets) in enumerate(slides_summary, start=1):
            fig = plt.figure(figsize=(13.333, 7.5))
            fig.patch.set_facecolor("#0B162C")
            ax = fig.add_axes([0, 0, 1, 1])
            ax.set_facecolor("#0B162C")
            ax.axis("off")
            ax.add_patch(plt.Rectangle((0, 0.85), 1, 0.15, color="#14233D"))
            ax.add_patch(plt.Rectangle((0, 0.845), 1, 0.006, color="#D4AF37"))
            ax.text(0.04, 0.93, title, color="#FFFFFF", fontsize=20, fontweight="bold", va="center")
            ax.text(0.04, 0.88, sub, color="#D4AF37", fontsize=12, fontweight="bold", va="center")
            ax.text(0.96, 0.92, f"{idx} / 6", color="#CBD5E1", fontsize=12, fontweight="bold", ha="right", va="center")
            y = 0.75
            for b in bullets:
                ax.text(0.05, y, b, color="#E2E8F0", fontsize=12.5, va="top", wrap=True)
                y -= 0.20
            pdf.savefig(fig, facecolor="#0B162C")
            plt.close(fig)
    print(f"PDF summary exported via matplotlib fallback to: {PDF_PATH}")


if __name__ == "__main__":
    n = build_pptx()
    assert n == 6, f"Expected exactly 6 slides, got {n}"
    export_pdf()
