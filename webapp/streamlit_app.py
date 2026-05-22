"""
streamlit_app.py - Streamlit port of the Waves Method Book Toolkit web UI,
rebuilt with an Excel-flavoured but functionally-lean chrome.

Run:
    pip install -r requirements.txt
    streamlit run webapp/streamlit_app.py

Chrome (after the dummy-item cull):
    Title bar (project + model + window controls)
    -> Single toolbar (Save | Refresh | Tell-me search)
    -> Sheet content
    -> Sheet tabs (bottom) -> Status bar (bottom, sticky).
"""

from __future__ import annotations

import html as _html
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Ensure Unicode on Windows consoles.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass

import streamlit as st
import streamlit.components.v1 as components

# Refine-loop modules (pure stdlib, live alongside this file under webapp/).
from refine_common import DIMENSIONS, split_by_headings
from refine_loop import final_text, refine_chunk

# ---------------------------------------------------------------------------
# Paths and constants
# ---------------------------------------------------------------------------
WEB_DIR      = Path(__file__).resolve().parent
ROOT         = WEB_DIR.parent
SCRIPTS_DIR  = ROOT / "scripts"
PROJECTS_DIR = ROOT / "projects"
CONFIG_FILE  = WEB_DIR / ".config.json"

PROJECTS_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_MODEL = "claude-opus-4-7"

HOUSE_SYSTEM_PROMPT = (
    "You are a senior book-writing collaborator using the Waves Method. "
    "Hard rules for any prose you produce:\n"
    "- No em dashes. Use commas, parentheses, or new sentences.\n"
    "- No semicolons in body text.\n"
    "- Avoid AI-tell words: delve, leverage, robust, utilise, holistic, "
    "seamless, vibrant, unlock, unleash, tapestry, landscape, realm, journey, "
    "navigate, empower, foster, cultivate, embark, myriad, plethora, "
    "meticulous, pivotal, intricate, resonate.\n"
    "- Avoid banned phrases: \"at the end of the day\", \"in today's world\", "
    "\"let's dive in\", \"it's important to note\", \"the reality is\", "
    "\"here's the thing\".\n"
    "- Short sentences preferred. Mix with longer explanatory sentences.\n"
    "- Show through story and specific example before naming the lesson.\n"
    "- Warm, direct, first person where natural. Contractions allowed.\n"
)

PLANNING_FILES = [
    "00-planning/thesis.md",
    "00-planning/audience.md",
    "00-planning/style-guide.md",
    "00-planning/outline.md",
    "00-planning/chapter-structures.md",
    "00-planning/author-stories.md",
    "00-planning/author-interview.md",
    "00-planning/why-this-time-is-different.md",
    "CLAUDE.md",
    "progress.md",
    "errata.md",
]

SHEETS = [
    ("setup",     "Setup"),
    ("interview", "Interview"),
    ("planning",  "Planning"),
    ("tasks",     "Tasks"),
    ("draft",     "Draft"),
    ("scan",      "Scan"),
    ("reviews",   "Reviews"),
    ("refine",    "Refine"),
    ("render",    "Render"),
    ("qa",        "QA"),
    ("settings",  "Settings"),
]


# ---------------------------------------------------------------------------
# Page config + CSS
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Waves Method Book Toolkit",
    layout="wide",
    initial_sidebar_state="collapsed",
)

EXCEL_CSS = """
<style>
/* =========================================================================
   EXCEL UI STYLESHEET
   Palette: green #217346 ribbon, white canvas, #d0d0d0 grid, #f3f2f1 neutral
   Typography: Aptos / Calibri / Segoe UI, 13px body, 11px ribbon/status
   Zero border-radius, dense padding.
   ========================================================================= */

html, body, [class*="css"] {
    font-family: "Aptos", Calibri, "Segoe UI", Arial, sans-serif !important;
    font-size: 13px;
    color: #1f1f1f;
}
section.main > div.block-container {
    padding-top: 0.2rem !important;
    padding-bottom: 4.5rem !important;
    padding-left: 1.0rem !important;
    padding-right: 1.0rem !important;
    max-width: 100% !important;
}

/* Hide default Streamlit top bar + footer + menu */
header[data-testid="stHeader"] { display: none !important; }
div[data-testid="stToolbar"]   { display: none !important; }
footer                          { display: none !important; }
#MainMenu                       { display: none !important; }

/* ---- Zero rounding, tight controls ---- */
button, input, select, textarea, .stButton button,
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {
    border-radius: 0 !important;
}
input, textarea, select {
    font-size: 12.5px !important;
}

/* Streamlit buttons: neutral by default */
.stButton button[kind="secondary"],
.stDownloadButton > button {
    background: #ffffff;
    border: 1px solid #bfbfbf;
    color: #1f1f1f;
    padding: 2px 10px !important;
    min-height: 24px !important;
    font-size: 12px !important;
    box-shadow: none;
}
.stButton button[kind="secondary"]:hover,
.stDownloadButton > button:hover {
    background: #eef6f0;
    border-color: #217346;
    color: #185a36;
}
.stButton button[kind="primary"],
.stButton button[data-testid="stBaseButton-primary"] {
    background: #217346 !important;
    border: 1px solid #185a36 !important;
    color: #ffffff !important;
    padding: 2px 12px !important;
    min-height: 24px !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    box-shadow: none !important;
}
.stButton button[kind="primary"]:hover,
.stButton button[data-testid="stBaseButton-primary"]:hover {
    background: #2a8a54 !important;
    border-color: #185a36 !important;
}
.stButton button:focus,
.stDownloadButton > button:focus {
    outline: 1px dashed #217346;
    outline-offset: 1px;
}

/* Text area / input tighter */
div[data-testid="stTextInput"]    input,
div[data-testid="stNumberInput"]  input,
div[data-testid="stTextArea"]     textarea,
div[data-testid="stSelectbox"] > div > div {
    padding: 2px 6px !important;
    min-height: 22px !important;
    background: #ffffff;
    border: 1px solid #c8c8c8;
}
div[data-testid="stTextInput"]    input:focus,
div[data-testid="stNumberInput"]  input:focus,
div[data-testid="stTextArea"]     textarea:focus {
    border-color: #217346 !important;
    box-shadow: inset 0 0 0 1px #217346 !important;
}

/* Label tightening and Excel-dialog weight for form rows */
div[data-testid="stTextInput"] label,
div[data-testid="stNumberInput"] label,
div[data-testid="stTextArea"] label,
div[data-testid="stSelectbox"] label,
div[data-testid="stCheckbox"] label {
    font-size: 11.5px !important;
    color: #333 !important;
    font-weight: 600 !important;
    padding-bottom: 1px !important;
    margin-bottom: 0 !important;
}

/* Captions (st.caption) as Excel footer-labels */
div[data-testid="stCaptionContainer"],
.stCaption {
    font-size: 11px !important;
    color: #555 !important;
}

/* Metrics in Excel tone */
div[data-testid="stMetric"] {
    background: #fafafa;
    border: 1px solid #d0d0d0;
    padding: 4px 8px;
}
div[data-testid="stMetricLabel"] { font-size: 11px !important; color: #555 !important; }
div[data-testid="stMetricValue"] {
    font-size: 16px !important;
    font-weight: 700 !important;
    color: #1f1f1f !important;
    font-variant-numeric: tabular-nums;
}

/* Dataframe minor tightening (only Streamlit native dataframes left in app) */
div[data-testid="stDataFrame"] {
    font-size: 12px !important;
}

/* Expanders (used in Reviews) - compact Excel group-box look */
details.streamlit-expanderHeader,
div[data-testid="stExpander"] details {
    border: 1px solid #d0d0d0 !important;
    background: #fafafa !important;
    border-radius: 0 !important;
}
div[data-testid="stExpander"] summary p {
    font-size: 12px !important;
    font-weight: 600 !important;
    color: #333 !important;
}

/* Progress bar tighter */
div[data-testid="stProgress"] > div > div > div {
    background-color: #217346 !important;
}

/* Columns gutter a bit tighter */
div[data-testid="stHorizontalBlock"] { gap: 8px !important; }

/* Headings - override Streamlit's Source Sans defaults */
h1, h2, h3, h4, h5, h6,
[data-testid="stHeadingWithActionElements"] h1,
[data-testid="stHeadingWithActionElements"] h2,
[data-testid="stHeadingWithActionElements"] h3,
[data-testid="stHeadingWithActionElements"] h4,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4 {
    font-family: Aptos, Calibri, "Segoe UI", Arial, sans-serif !important;
    color: #1f1f1f !important;
    letter-spacing: normal !important;
    padding: 0 !important;
}
h1, [data-testid="stMarkdownContainer"] h1 {
    font-size: 17px !important;
    font-weight: 700 !important;
    color: #185a36 !important;
    margin: 4px 0 6px 0 !important;
}
h2, [data-testid="stHeadingWithActionElements"] h2,
[data-testid="stMarkdownContainer"] h2 {
    font-size: 15px !important;
    font-weight: 600 !important;
    color: #185a36 !important;
    border-bottom: 1px solid #c8c8c8 !important;
    padding-bottom: 3px !important;
    margin: 2px 0 8px 0 !important;
    line-height: 1.25 !important;
}
h3, [data-testid="stMarkdownContainer"] h3 {
    font-size: 13px !important;
    font-weight: 600 !important;
    color: #1f1f1f !important;
    margin: 6px 0 4px 0 !important;
}
h4, [data-testid="stMarkdownContainer"] h4 {
    font-size: 12px !important;
    font-weight: 600 !important;
    color: #333 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.3px !important;
    margin: 6px 0 2px 0 !important;
}

/* Main block container: kill Streamlit's huge top padding, keep side gutters sane */
section.main > div.block-container,
.stMainBlockContainer,
[data-testid="stMainBlockContainer"] {
    padding-top: 8px !important;
    padding-bottom: 140px !important;
    max-width: 100% !important;
}

/* Tighter input heights to match Excel cell (~22px) */
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input {
    height: 22px !important;
    min-height: 22px !important;
    padding: 2px 6px !important;
    line-height: 18px !important;
}
div[data-testid="stTextArea"] textarea {
    min-height: 24px !important;
    padding: 3px 6px !important;
    line-height: 1.35 !important;
}
div[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    min-height: 22px !important;
    padding: 0 6px !important;
    font-size: 12.5px !important;
}
/* Selectbox chevron → Excel green */
div[data-testid="stSelectbox"] [data-baseweb="select"] svg {
    color: #217346 !important;
    fill: #217346 !important;
    width: 14px !important;
    height: 14px !important;
}
/* Number input step buttons → tight Excel-style */
div[data-testid="stNumberInput"] button {
    background: #f3f2f1 !important;
    border: 1px solid #c8c8c8 !important;
    color: #333 !important;
    min-height: 22px !important;
    padding: 0 6px !important;
    font-size: 11px !important;
    box-shadow: none !important;
    border-radius: 0 !important;
}
div[data-testid="stNumberInput"] button:hover {
    background: #eef6f0 !important;
    border-color: #217346 !important;
    color: #185a36 !important;
}

/* Alerts (st.success/info/warning/error) — Excel message-bar look */
div[data-testid="stAlert"] {
    border-radius: 0 !important;
    border-left-width: 4px !important;
    padding: 4px 10px !important;
    font-size: 12px !important;
    min-height: auto !important;
}
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {
    font-size: 12px !important;
    margin: 0 !important;
    color: #1f1f1f !important;
}
div[data-testid="stAlertContentSuccess"] {
    background: #eef6f0 !important;
    border-color: #217346 !important;
    color: #185a36 !important;
}
div[data-testid="stAlertContentInfo"] {
    background: #eef3fa !important;
    border-color: #214a8a !important;
}
div[data-testid="stAlertContentWarning"] {
    background: #fff4e0 !important;
    border-color: #8a5a10 !important;
}
div[data-testid="stAlertContentError"] {
    background: #fdecec !important;
    border-color: #8a1f1f !important;
}

/* Checkbox → Excel tone */
div[data-testid="stCheckbox"] label span:first-child {
    border-radius: 0 !important;
}
div[data-testid="stCheckbox"] label [aria-checked="true"] > div:first-child {
    background: #217346 !important;
    border-color: #185a36 !important;
}

/* Slider thumb → Excel green (only the thumb, not the track containers) */
[data-baseweb="slider"] [role="slider"] {
    background: #217346 !important;
    border: 2px solid #185a36 !important;
}

/* Spinner color */
.stSpinner > div > div {
    border-top-color: #217346 !important;
}

/* Dataframe → Excel-like */
[data-testid="stDataFrame"] .glideDataEditor {
    font-family: Aptos, Calibri, "Segoe UI", Arial, sans-serif !important;
    font-size: 12px !important;
}

/* Anchor-link icons beside headings only (don't hide the app chrome toolbar) */
[data-testid="stHeadingWithActionElements"] [data-testid="stHeaderActionElements"] {
    display: none !important;
}

/* Markdown links → Excel green (not Streamlit red) */
[data-testid="stMarkdownContainer"] a,
a {
    color: #185a36 !important;
}
[data-testid="stMarkdownContainer"] a:hover { color: #217346 !important; }

/* Code inline → Excel sheet style */
[data-testid="stMarkdownContainer"] code {
    background: #f2f2f2 !important;
    border: 1px solid #e0e0e0 !important;
    padding: 1px 4px !important;
    border-radius: 2px !important;
    font-size: 11.5px !important;
    color: #1f1f1f !important;
}

/* =========================================================================
   TITLE BAR
   ========================================================================= */
.title-bar {
    background: #185a36;
    color: #e8f3ec;
    font-size: 12px;
    padding: 0 0 0 10px;
    margin: 0 -1rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #0f3c24;
    height: 28px;
}
.title-bar .tb-left  { display: flex; align-items: center; gap: 8px; }
.title-bar .tb-center { flex: 1; text-align: center; font-size: 12px; color: #e8f3ec; }
.title-bar .tb-right { display: flex; align-items: stretch; height: 28px; }
.title-bar .app-icon {
    display: inline-flex; align-items: center; justify-content: center;
    width: 20px; height: 20px; background: #fff; color: #185a36;
    font-weight: 800; font-size: 12px; border-radius: 2px; margin-right: 4px;
}
.title-bar .app-name { font-weight: 600; letter-spacing: 0.2px; }
.title-bar .dirty    { color: #ffd37a; font-weight: 700; margin-left: 4px; }
.title-bar .model    { font-size: 11px; color: #cfe6d7; margin-right: 10px; align-self: center; }
.title-bar .win-btns { display: inline-flex; -webkit-app-region: no-drag; }
.title-bar .win-btn {
    width: 46px; height: 28px; display: inline-flex;
    align-items: center; justify-content: center;
    font-family: "Segoe UI Symbol", "Segoe MDL2 Assets", Consolas, monospace;
    font-size: 12px; color: #e8f3ec; cursor: pointer; user-select: none;
    border: none; background: transparent; padding: 0;
    transition: background 0.08s linear;
}
.title-bar .win-btn:hover { background: #2a8a54; }
.title-bar .win-btn.close:hover { background: #e81123; color: #fff; }
.title-bar .win-btn:focus { outline: none; }
.title-bar .win-btn:active { background: #0f3c24; }

/* Drag region for frameless Pywebview shell; harmless in browsers. */
.title-bar.tb-drag, .title-bar .tb-drag { -webkit-app-region: drag; }
.title-bar .win-btns { -webkit-app-region: no-drag; }

/* =========================================================================
   SINGLE-LAYER TOOLBAR  (container key: qat)
   Save | Refresh | Tell-me search — the only functional top-bar controls.
   ========================================================================= */
.st-key-qat {
    background: #217346;
    border-bottom: 1px solid #185a36;
    padding: 3px 8px;
    margin: 0 -1rem;
}
.st-key-qat .stButton button {
    background: #2a8a54 !important;
    border: 1px solid transparent !important;
    color: #ffffff !important;
    padding: 2px 14px !important;
    min-height: 24px !important;
    font-size: 12px !important;
    font-weight: 500 !important;
    border-radius: 2px !important;
    box-shadow: none !important;
}
.st-key-qat .stButton button:hover {
    background: #34a164 !important;
    border-color: #185a36 !important;
}
/* Tell-me search inside the single toolbar */
.st-key-qat .st-key-tellme_wrap {
    padding: 0 6px;
    display: flex; align-items: center;
}
.st-key-qat .st-key-tellme_wrap div[data-testid="stTextInput"] input {
    background: #f3fbf6 !important;
    border: 1px solid #ffffff33 !important;
    color: #1f1f1f !important;
    height: 24px !important; min-height: 24px !important;
    font-size: 12px !important;
    padding: 0 10px !important;
    border-radius: 2px !important;
}
.st-key-qat .st-key-tellme_wrap div[data-testid="stTextInput"] input::placeholder {
    color: #3c7b54 !important;
    font-style: italic;
}

/* =========================================================================
   CONTENT AREA (container key: sheet_wrap)
   ========================================================================= */
.st-key-sheet_wrap {
    background: #ffffff;
    padding: 8px 12px 130px 12px;
    margin: 0 -1rem;
    border-bottom: 1px solid #d0d0d0;
    position: relative;
}

/* Form grid: right-aligned labels, consistent rows */
.form-grid {
    display: grid;
    grid-template-columns: 200px 1fr;
    border: 1px solid #d0d0d0;
    background: #ffffff;
    margin-bottom: 8px;
}
.form-grid .fg-row {
    display: contents;
}
.form-grid .fg-label {
    background: #f7f7f7;
    border-right: 1px solid #e6e6e6;
    border-bottom: 1px solid #e6e6e6;
    padding: 4px 10px;
    font-size: 12px;
    color: #333;
    font-weight: 600;
    text-align: right;
    display: flex;
    align-items: center;
    justify-content: flex-end;
}
.form-grid .fg-value {
    border-bottom: 1px solid #e6e6e6;
    padding: 2px 8px;
    display: flex;
    align-items: center;
}
.form-grid .fg-row:last-child .fg-label,
.form-grid .fg-row:last-child .fg-value {
    border-bottom: none;
}

/* Excel-style inline form row: right-aligned label + widget */
.xl-form-label {
    background: #f7f7f7;
    border: 1px solid #e6e6e6;
    border-right: none;
    padding: 6px 10px;
    font-size: 12px;
    font-weight: 600;
    color: #333;
    text-align: right;
    min-height: 30px;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    margin-bottom: 4px;
    line-height: 1.2;
}
/* Tighten widget spacing inside form rows */
div[class*="st-key-xl_form_"] div[data-testid="stHorizontalBlock"] {
    gap: 0 !important;
    margin-bottom: 4px;
}
div[class*="st-key-xl_form_"] [data-testid="stWidgetLabel"] {
    display: none;
}
div[class*="st-key-xl_form_"] .stTextInput input,
div[class*="st-key-xl_form_"] .stNumberInput input,
div[class*="st-key-xl_form_"] .stSelectbox [data-baseweb="select"] > div,
div[class*="st-key-xl_form_"] .stTextArea textarea {
    border-radius: 0;
    border-color: #c8c8c8;
    font-size: 12.5px;
}

/* =========================================================================
   EXCEL GRID TABLE (column letters + row numbers)
   ========================================================================= */
.xl-scroll {
    overflow: auto;
    max-height: 52vh;
    border: 1px solid #c8c8c8;
    background: #ffffff;
}
table.xl {
    border-collapse: collapse;
    width: max-content;
    min-width: 100%;
    font-size: 12px;
    background: #ffffff;
}
table.xl thead th {
    position: sticky;
    top: 0;
    background: #eef1ed;
    border-right: 1px solid #d0d0d0;
    border-bottom: 1px solid #bfbfbf;
    padding: 3px 6px;
    text-align: center;
    font-weight: 600;
    color: #333;
    z-index: 3;
    font-size: 11px;
}
table.xl thead tr.xl-colletters th {
    background: #dfe3de;
    color: #555;
    font-weight: 500;
    height: 18px;
    z-index: 4;
}
table.xl tbody td {
    border-right: 1px solid #e6e6e6;
    border-bottom: 1px solid #e6e6e6;
    padding: 2px 6px;
    vertical-align: middle;
    white-space: nowrap;
    max-width: 320px;
    overflow: hidden;
    text-overflow: ellipsis;
}
table.xl tbody td.wrap {
    white-space: normal;
    max-width: 420px;
}
table.xl tbody td.num {
    text-align: right;
    font-variant-numeric: tabular-nums;
}
table.xl tbody td.row-num {
    position: sticky;
    left: 0;
    background: #eef1ed;
    color: #555;
    text-align: center;
    font-weight: 500;
    border-right: 1px solid #bfbfbf;
    font-size: 11px;
    width: 36px;
    z-index: 2;
}
table.xl tbody tr:nth-child(even) td:not(.row-num) { background: #fafafa; }
table.xl tbody tr:hover td:not(.row-num)           { background: #eef6f0; }

/* Conditional formatting cells */
.cf-ok   { background: #e6f4ea !important; color: #185a36; font-weight: 600; }
.cf-warn { background: #fff4e0 !important; color: #8a5a10; font-weight: 600; }
.cf-bad  { background: #fde4e4 !important; color: #8a1f1f; font-weight: 600; }

/* Data bar */
.bar-wrap {
    position: relative;
    background: #f2f2f2;
    height: 14px;
    min-width: 80px;
}
.bar-fill {
    position: absolute;
    top: 0; left: 0; bottom: 0;
    background: #b7d9c4;
}
.bar-fill.warn { background: #f0d28a; }
.bar-fill.bad  { background: #e9a9a9; }
.bar-text {
    position: relative;
    font-size: 11px;
    padding: 0 4px;
    color: #1f1f1f;
    line-height: 14px;
}

/* =========================================================================
   OUTPUT, CHAT, DIALOGS
   ========================================================================= */
.output-box {
    background: #fafafa;
    border: 1px solid #e0e0e0;
    padding: 6px 8px;
    font-family: Consolas, "Courier New", monospace;
    font-size: 11.5px;
    white-space: pre-wrap;
    max-height: 260px;
    overflow: auto;
    color: #333;
}
.msg {
    padding: 6px 10px;
    margin-bottom: 4px;
    border: 1px solid #e0e0e0;
    font-size: 12.5px;
    line-height: 1.5;
    white-space: pre-wrap;
    background: #ffffff;
}
.msg.user { background: #eef6f0; border-color: #cfe6d7; }
.msg .who {
    font-size: 10.5px;
    font-weight: 700;
    text-transform: uppercase;
    color: #555;
    margin-bottom: 2px;
    letter-spacing: 0.4px;
}

/* =========================================================================
   SHEET TABS (container key: sheet_tabs) - fixed to bottom
   ========================================================================= */
.st-key-sheet_tabs {
    position: fixed;
    bottom: 66px;
    left: 0; right: 0;
    background: #f3f2f1;
    border-top: 1px solid #d0d0d0;
    border-bottom: 1px solid #d0d0d0;
    padding: 0 8px;
    z-index: 100;
    overflow-x: auto;
    min-height: 28px;
}
.st-key-sheet_tabs .stButton button {
    border: none !important;
    border-right: 1px solid #d0d0d0 !important;
    padding: 2px 10px !important;
    min-height: 26px !important;
    font-size: 12px !important;
    border-radius: 0 !important;
    font-weight: 500 !important;
    box-shadow: none !important;
    width: 100% !important;
    white-space: nowrap !important;
    overflow: hidden !important;
    text-overflow: ellipsis !important;
}
.st-key-sheet_tabs .stButton button[kind="secondary"] {
    background: transparent !important;
    color: #333 !important;
}
.st-key-sheet_tabs .stButton button[kind="secondary"]:hover,
.st-key-sheet_tabs button[data-testid="stBaseButton-secondary"]:hover {
    background: #ffffff !important;
    color: #185a36 !important;
}
.st-key-sheet_tabs .stButton button[kind="primary"],
.st-key-sheet_tabs button[data-testid="stBaseButton-primary"] {
    background: #ffffff !important;
    color: #185a36 !important;
    font-weight: 700 !important;
    border-top: 2px solid #217346 !important;
    border-right: 1px solid #d0d0d0 !important;
    padding-top: 1px !important;
}
/* Nav arrow buttons (stnav_*) — slim, square, Excel-tab look */
.st-key-sheet_tabs [class*="st-key-stnav_"] .stButton button,
.st-key-sheet_tabs div[data-testid="stHorizontalBlock"] > div:nth-child(-n+4) .stButton button {
    background: transparent !important;
    color: #555 !important;
    padding: 0 6px !important;
    min-height: 24px !important;
    font-size: 13px !important;
    border-right: 1px solid #d0d0d0 !important;
    font-weight: 500 !important;
}
.st-key-sheet_tabs div[data-testid="stHorizontalBlock"] > div:nth-child(-n+4) .stButton button:hover {
    background: #eef6f0 !important;
    color: #185a36 !important;
}
.st-key-sheet_tabs div[data-testid="stHorizontalBlock"] > div:nth-child(-n+4) .stButton button:disabled {
    opacity: 0.4 !important;
}

/* =========================================================================
   STATUS BAR (bottom, sticky)
   ========================================================================= */
.status-bar {
    background: #217346;
    color: #ffffff;
    font-size: 11px;
    padding: 3px 10px;
    display: flex;
    gap: 10px;
    align-items: center;
    border-top: 1px solid #185a36;
    min-height: 22px;
}
.status-bar .sep    { opacity: 0.55; }
.status-bar .mode   {
    background: #185a36;
    padding: 0 8px;
    border-right: 1px solid #0f3c24;
    font-weight: 700;
    letter-spacing: 0.4px;
}
.status-bar .mode.ready { background: #185a36; }
.status-bar .mode.busy  { background: #8a5a10; }
.status-bar .mode.edit  { background: #214a8a; }
.status-bar .readout {
    margin-left: auto;
    padding: 0 10px;
    font-variant-numeric: tabular-nums;
    font-size: 11px;
    color: #e7f3ec;
    border-left: 1px solid rgba(255,255,255,0.25);
}
.status-bar .right {
    padding: 0 10px;
    font-weight: 600;
    border-left: 1px solid rgba(255,255,255,0.25);
}

/* Zoom controls in status bar */
.st-key-status_bar {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    background: #217346;
    color: #fff;
    z-index: 99;
    padding: 0;
    border-top: 1px solid #185a36;
    min-height: 22px;
}
.st-key-status_bar .status-bar-left {
    position: static !important;
    width: 100%;
    padding: 2px 14px 0 14px;
    display: flex;
    gap: 10px;
    align-items: center;
    font-size: 11px;
}
.st-key-status_bar div[data-testid="stHorizontalBlock"] {
    gap: 4px !important;
    padding: 0 12px 2px 12px;
    background: #217346;
    align-items: center;
}
.st-key-status_bar .stSlider {
    margin-top: -4px;
}
.st-key-status_bar .stSlider [data-baseweb="slider"] {
    padding: 0 4px;
}
.st-key-status_bar .stSlider [data-testid="stSliderTickBarMin"],
.st-key-status_bar .stSlider [data-testid="stSliderTickBarMax"] {
    color: #e7f3ec;
    font-size: 10px;
}
.st-key-status_bar .stButton button {
    height: 22px;
    min-width: 28px;
    padding: 0 6px;
    font-size: 12px;
    background: #1b6038;
    color: #fff;
    border: 1px solid #0f3c24;
    border-radius: 0;
    box-shadow: none;
}
.st-key-status_bar .stButton button:hover {
    background: #2a8a54;
}
.zoom-readout {
    color: #fff;
    font-size: 11px;
    text-align: center;
    line-height: 22px;
    font-weight: 600;
    min-width: 40px;
}

/* Hide radio native widgets we're using for sheet tabs behaviour */
.hidden-radio { display: none; }

/* =========================================================================
   EXCEL-STYLE SCROLLBARS (WebKit) + Firefox fallback
   ========================================================================= */
* {
    scrollbar-width: thin;
    scrollbar-color: #bdbdbd #f3f3f3;
}
::-webkit-scrollbar {
    width: 16px;
    height: 16px;
    background: #f3f3f3;
}
::-webkit-scrollbar-track {
    background: #f3f3f3;
    border-left: 1px solid #d8d8d8;
    border-top: 1px solid #d8d8d8;
}
::-webkit-scrollbar-thumb {
    background: #bdbdbd;
    border: 1px solid #a0a0a0;
    border-radius: 0;
    min-height: 28px;
    min-width: 28px;
}
::-webkit-scrollbar-thumb:hover {
    background: #8c8c8c;
    border-color: #6e6e6e;
}
::-webkit-scrollbar-thumb:active {
    background: #185a36;
    border-color: #0f3c24;
}
::-webkit-scrollbar-button:single-button {
    background: #f3f3f3;
    border: 1px solid #c8c8c8;
    height: 16px;
    width: 16px;
    display: block;
}
::-webkit-scrollbar-button:single-button:hover {
    background: #d7ecde;
    border-color: #217346;
}
/* Up arrow */
::-webkit-scrollbar-button:single-button:vertical:decrement {
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='10' height='10' viewBox='0 0 10 10'><polygon points='5,2 9,8 1,8' fill='%23505050'/></svg>");
    background-position: center;
    background-repeat: no-repeat;
}
/* Down arrow */
::-webkit-scrollbar-button:single-button:vertical:increment {
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='10' height='10' viewBox='0 0 10 10'><polygon points='1,2 9,2 5,8' fill='%23505050'/></svg>");
    background-position: center;
    background-repeat: no-repeat;
}
/* Left arrow */
::-webkit-scrollbar-button:single-button:horizontal:decrement {
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='10' height='10' viewBox='0 0 10 10'><polygon points='2,5 8,1 8,9' fill='%23505050'/></svg>");
    background-position: center;
    background-repeat: no-repeat;
}
/* Right arrow */
::-webkit-scrollbar-button:single-button:horizontal:increment {
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='10' height='10' viewBox='0 0 10 10'><polygon points='2,1 2,9 8,5' fill='%23505050'/></svg>");
    background-position: center;
    background-repeat: no-repeat;
}
::-webkit-scrollbar-corner { background: #f3f3f3; }

/* =========================================================================
   EXCEL-STYLE TOOLTIPS (compact title-like boxes)
   ========================================================================= */
[title]:hover { cursor: default; }
[data-baseweb="tooltip"] {
    background: #ffffff !important;
    color: #1f1f1f !important;
    border: 1px solid #bfbfbf !important;
    box-shadow: 2px 2px 0 rgba(0,0,0,0.15) !important;
    font-family: "Segoe UI", Calibri, Arial, sans-serif !important;
    font-size: 11.5px !important;
    padding: 4px 8px !important;
    border-radius: 0 !important;
}
</style>
"""
st.markdown(EXCEL_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Excel-parity client-side behaviours
#
#   (a) Window controls on the custom title bar (min/restore/close) routed
#       through Pywebview's js_api when running under the desktop shell;
#       in a plain browser the buttons degrade gracefully to fullscreen/noop.
#   (b) Alt-key KeyTip overlay: shows keyboard hints on the ribbon when Alt
#       is held, dispatches "Alt+letter" to the matching ribbon button.
#   (c) Right-click context menu with Excel-style commands.
#
# All three are implemented as a single injected <script> so they install
# once per Streamlit rerun without needing a custom component.
# ---------------------------------------------------------------------------
EXCEL_BEHAVIOURS_CSS = """
<style>
/* KeyTip pills (Excel Alt-key hints) */
.waves-keytip {
    position: fixed;
    z-index: 10000;
    min-width: 18px;
    height: 18px;
    padding: 1px 5px;
    background: #f8f8f8;
    color: #1f1f1f;
    border: 1px solid #8c8c8c;
    box-shadow: 1px 1px 0 rgba(0,0,0,0.2);
    font-family: "Segoe UI", Calibri, Arial, sans-serif;
    font-size: 11px;
    font-weight: 600;
    line-height: 16px;
    text-align: center;
    pointer-events: none;
    border-radius: 0;
}
/* Context menu */
.waves-ctx-menu {
    position: fixed;
    z-index: 10000;
    min-width: 240px;
    background: #fafafa;
    border: 1px solid #a0a0a0;
    box-shadow: 2px 2px 0 rgba(0,0,0,0.25);
    font-family: "Segoe UI", Calibri, Arial, sans-serif;
    font-size: 12px;
    padding: 2px 0;
    border-radius: 0;
}
.waves-ctx-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 4px 14px 4px 28px;
    color: #1f1f1f;
    cursor: default;
}
.waves-ctx-item:hover { background: #217346; color: #ffffff; }
.waves-ctx-item:hover .waves-ctx-sc { color: #cfe6d7; }
.waves-ctx-sc {
    color: #666;
    font-size: 11px;
    margin-left: 24px;
}
.waves-ctx-divider {
    height: 1px;
    background: #d0d0d0;
    margin: 4px 8px;
}
/* Browser "focus mode" fallback when minimize is pressed in a browser */
body.waves-focus-mode .st-key-qat,
body.waves-focus-mode .st-key-sheet_tabs { display: none !important; }
</style>
"""

# The <script> has to be loaded via components.html (which runs it in a tiny
# sandboxed iframe) and then manipulate the PARENT document, because
# st.markdown strips <script> tags for safety.
EXCEL_BEHAVIOURS_JS = """
<script>
(function () {
    const doc = (window.parent && window.parent.document) ? window.parent.document : document;
    const win = window.parent || window;
    if (win.__wavesBehavioursInstalled) return;
    win.__wavesBehavioursInstalled = true;

    const isDesktop = () =>
        !!(win.pywebview && win.pywebview.api && win.pywebview.api.is_desktop);

    // ---------- (a) Title-bar window controls -------------------------------
    doc.addEventListener("click", function (ev) {
        const btn = ev.target.closest("[data-win-action]");
        if (!btn) return;
        const action = btn.getAttribute("data-win-action");
        if (isDesktop()) {
            if (action === "minimize")  win.pywebview.api.minimize();
            if (action === "maximize")  win.pywebview.api.toggle_maximize();
            if (action === "close")     win.pywebview.api.close();
        } else {
            if (action === "maximize") {
                if (!doc.fullscreenElement) doc.documentElement.requestFullscreen().catch(()=>{});
                else doc.exitFullscreen().catch(()=>{});
            } else if (action === "close") {
                if (win.confirm("Close the Waves Method Book Toolkit?")) {
                    win.close();
                    setTimeout(() => { doc.body.innerHTML = "<h1 style='font-family:Segoe UI;padding:40px'>You can close this tab now.</h1>"; }, 100);
                }
            } else if (action === "minimize") {
                doc.body.classList.toggle("waves-focus-mode");
            }
        }
    });

    // ---------- (b) Alt-key KeyTips -----------------------------------------
    const KEYTIPS = [
        { key: "S", target: ".st-key-qat_save button",    label: "S" },
        { key: "R", target: ".st-key-qat_refresh button", label: "R" },
        { key: "Q", target: ".st-key-tellme_wrap input",  label: "Q" },
    ];

    function showKeyTips() {
        hideKeyTips();
        KEYTIPS.forEach(tip => {
            const el = doc.querySelector(tip.target);
            if (!el) return;
            const r = el.getBoundingClientRect();
            const pill = doc.createElement("div");
            pill.className = "waves-keytip";
            pill.textContent = tip.label;
            pill.style.left = (r.left + r.width / 2 - 9) + "px";
            pill.style.top  = (r.bottom - 4) + "px";
            doc.body.appendChild(pill);
        });
    }
    function hideKeyTips() {
        doc.querySelectorAll(".waves-keytip").forEach(n => n.remove());
    }

    // Alt on its own: show hints, swallow default focus-shift (Chrome menu).
    doc.addEventListener("keydown", function (e) {
        if (e.key === "Alt" && !e.repeat) {
            showKeyTips();
            e.preventDefault();
            return;
        }
        if (e.altKey && e.key.length === 1) {
            const letter = e.key.toUpperCase();
            const tip = KEYTIPS.find(t => t.key === letter);
            if (tip) {
                const el = doc.querySelector(tip.target);
                if (el) {
                    if (el.tagName === "INPUT") el.focus();
                    else el.click();
                    hideKeyTips();
                    e.preventDefault();
                }
            }
        }
    });
    doc.addEventListener("keyup", function (e) {
        if (e.key === "Alt") hideKeyTips();
    });
    win.addEventListener("blur", hideKeyTips);

    // ---------- (c) Right-click context menu --------------------------------
    const MENU_ITEMS_DEFAULT = [
        { label: "Cut",           shortcut: "Ctrl+X",    action: "cut" },
        { label: "Copy",          shortcut: "Ctrl+C",    action: "copy" },
        { label: "Paste",         shortcut: "Ctrl+V",    action: "paste" },
        { divider: true },
        { label: "Go to Setup",        shortcut: "",     action: "goto:setup" },
        { label: "Go to Planning",     shortcut: "",     action: "goto:planning" },
        { label: "Go to Draft",        shortcut: "",     action: "goto:draft" },
        { label: "Go to QA",           shortcut: "",     action: "goto:qa" },
        { divider: true },
        { label: "Save",              shortcut: "Ctrl+S", action: "save" },
        { label: "Refresh",           shortcut: "F5",     action: "refresh" },
    ];

    function closeMenu() {
        doc.querySelectorAll(".waves-ctx-menu").forEach(n => n.remove());
    }

    function runAction(action) {
        closeMenu();
        if (action === "cut")   doc.execCommand("cut");
        else if (action === "copy")  doc.execCommand("copy");
        else if (action === "paste") doc.execCommand("paste");
        else if (action === "refresh") win.location.reload();
        else if (action === "save") {
            const btn = doc.querySelector(".st-key-qat_save button");
            if (btn) btn.click();
        }
        else if (action && action.startsWith("goto:")) {
            const sheet = action.split(":")[1];
            const btn = doc.querySelector(`.st-key-sheet_tab_${sheet} button`);
            if (btn) btn.click();
        }
    }

    function buildMenu(x, y, items) {
        closeMenu();
        const menu = doc.createElement("div");
        menu.className = "waves-ctx-menu";
        menu.style.left = x + "px";
        menu.style.top  = y + "px";
        items.forEach(it => {
            if (it.divider) {
                const d = doc.createElement("div");
                d.className = "waves-ctx-divider";
                menu.appendChild(d);
            } else {
                const row = doc.createElement("div");
                row.className = "waves-ctx-item";
                row.innerHTML =
                    `<span class="waves-ctx-label">${it.label}</span>` +
                    `<span class="waves-ctx-sc">${it.shortcut || ""}</span>`;
                row.addEventListener("click", () => runAction(it.action));
                menu.appendChild(row);
            }
        });
        doc.body.appendChild(menu);
        const r = menu.getBoundingClientRect();
        if (r.right > win.innerWidth)  menu.style.left = (win.innerWidth  - r.width  - 6) + "px";
        if (r.bottom > win.innerHeight) menu.style.top  = (win.innerHeight - r.height - 6) + "px";
    }

    doc.addEventListener("contextmenu", function (e) {
        const tgt = e.target;
        if (tgt && (tgt.tagName === "TEXTAREA" ||
                    (tgt.tagName === "INPUT" && tgt.type !== "checkbox"))) return;
        e.preventDefault();
        buildMenu(e.clientX, e.clientY, MENU_ITEMS_DEFAULT);
    });
    doc.addEventListener("click", function (e) {
        if (!e.target.closest(".waves-ctx-menu")) closeMenu();
    });
    doc.addEventListener("keydown", function (e) {
        if (e.key === "Escape") closeMenu();
    });
})();
</script>
"""
# CSS goes through st.markdown (supports <style>). JS goes through
# components.html (which runs inside a sandboxed iframe and reaches back
# into the parent document via window.parent).
st.markdown(EXCEL_BEHAVIOURS_CSS, unsafe_allow_html=True)
components.html(EXCEL_BEHAVIOURS_JS, height=0, width=0)


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
def _init_state():
    defaults = {
        "project": "",
        "sheet": "setup",
        "interview": [],
        "draft_output": "",
        "plan_content": "",
        "plan_current": "",
        "plan_loaded_content": "",
        "draft_loaded_output": "",
        "review_results": {},
        "refine_state": {
            "source_path":  "",     # basename loaded from 01-manuscript/, if any
            "source_text":  "",     # raw text fed into the loop
            "voice_sample": "",     # optional author-voice anchor
            "max_passes":   5,
            "target":       9.0,
            "delta_cutoff": 0.3,
            "chunks":       [],     # list[str], produced by split_by_headings
            "passes":       [],     # list[list[RefinePass]], one entry per chunk
            "accepted":     {},     # dict[int, str]: chunk index -> chosen text
        },
        "last_status": "Ready.",
        "mode": "ready",        # ready | busy | edit
        "confirm": None,         # {"kind": "...", "message": "...", "payload": {...}}
        "zoom": 100,             # status-bar zoom percentage
        "tellme": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


_init_state()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def esc(s) -> str:
    return _html.escape("" if s is None else str(s), quote=True)


def load_config() -> dict:
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_config(cfg: dict) -> None:
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def get_api_key() -> str:
    return os.environ.get("ANTHROPIC_API_KEY") or load_config().get("api_key", "")


def get_model() -> str:
    return load_config().get("model") or DEFAULT_MODEL


def status(msg: str):
    st.session_state["last_status"] = f'[{datetime.now().strftime("%H:%M:%S")}] {msg}'


def set_mode(m: str):
    st.session_state["mode"] = m


def list_projects() -> list[str]:
    if not PROJECTS_DIR.exists():
        return []
    return sorted([p.name for p in PROJECTS_DIR.iterdir()
                   if p.is_dir() and (p / "CLAUDE.md").exists()])


def resolve_project(name: str) -> Path:
    if not name:
        raise ValueError("no project selected")
    candidate = (PROJECTS_DIR / name).resolve()
    if PROJECTS_DIR.resolve() not in candidate.parents and candidate != PROJECTS_DIR.resolve():
        raise ValueError("project path escapes projects root")
    return candidate


def run_script(script: str, args: list[str]) -> dict:
    cmd = [sys.executable, str(SCRIPTS_DIR / script)] + list(args)
    p = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return {"rc": p.returncode, "stdout": p.stdout, "stderr": p.stderr}


def read_project_file(project: str, rel: str) -> str:
    root = resolve_project(project)
    target = (root / rel).resolve()
    if root not in target.parents:
        raise ValueError("path escapes project")
    if not target.exists():
        raise FileNotFoundError(rel)
    return target.read_text(encoding="utf-8", errors="replace")


def write_project_file(project: str, rel: str, content: str) -> int:
    root = resolve_project(project)
    target = (root / rel).resolve()
    if root not in target.parents:
        raise ValueError("path escapes project")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return len(content.encode("utf-8"))


def llm_chat(messages: list[dict], *, extend_system: str = "", max_tokens: int = 4096) -> dict:
    try:
        from anthropic import Anthropic
    except ImportError:
        raise RuntimeError("anthropic SDK not installed. Run: pip install anthropic")
    key = get_api_key()
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY not set. Use the Settings sheet.")
    system = HOUSE_SYSTEM_PROMPT + (("\n\n" + extend_system) if extend_system else "")
    client = Anthropic(api_key=key)
    resp = client.messages.create(
        model=get_model(),
        max_tokens=max_tokens,
        system=system,
        messages=messages,
    )
    text = "".join(
        getattr(b, "text", "") for b in resp.content if getattr(b, "type", "") == "text"
    )
    return {
        "content": text,
        "stop_reason": resp.stop_reason,
        "usage": {
            "input_tokens": getattr(resp.usage, "input_tokens", None),
            "output_tokens": getattr(resp.usage, "output_tokens", None),
        },
    }


def show_output(r: dict):
    body = (r.get("stdout") or "") + (("\n" + r["stderr"]) if r.get("stderr") else "")
    st.markdown(f'<div class="output-box">{esc(body) or "(no output)"}</div>',
                unsafe_allow_html=True)


def col_letter(n: int) -> str:
    """1-based column index to Excel letter: 1 -> A, 27 -> AA."""
    s = ""
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(ord("A") + r) + s
    return s


def render_xl_table(columns: list[dict], rows: list[list], *, max_height: str = "52vh"):
    """
    Render a list-of-rows as an Excel-style HTML grid with column letters
    (A/B/C...), row numbers, sticky headers, and right-aligned numerics.

    columns = [{"label": "Words", "type": "num"|"text"|"wrap", "bar": {...}?}]
    rows    = list of row lists (same length as columns)
    Each cell may be a str/int/float OR a dict {"value", "class"} for conditional fmt.
    """
    headers_letters = "".join(
        f'<th>{col_letter(i + 2)}</th>' for i in range(len(columns))
    )
    headers_labels = "".join(
        f'<th>{esc(c["label"])}</th>' for c in columns
    )
    body_rows = []
    for ri, row in enumerate(rows, start=1):
        tds = [f'<td class="row-num">{ri}</td>']
        for ci, cell in enumerate(row):
            col = columns[ci]
            cls = col.get("type", "text")
            val = cell
            extra = ""
            if isinstance(cell, dict):
                val = cell.get("value", "")
                if cell.get("class"):
                    extra = f' {cell["class"]}'
                if cell.get("bar") is not None:
                    frac = max(0.0, min(1.0, float(cell["bar"])))
                    bar_class = cell.get("bar_class", "")
                    tds.append(
                        f'<td class="{cls}{extra}">'
                        f'<div class="bar-wrap"><div class="bar-fill {bar_class}" '
                        f'style="width:{frac * 100:.1f}%"></div>'
                        f'<span class="bar-text">{esc(val)}</span></div></td>'
                    )
                    continue
            tds.append(f'<td class="{cls}{extra}">{esc(val)}</td>')
        body_rows.append(f'<tr>{"".join(tds)}</tr>')

    html = (
        f'<div class="xl-scroll" style="max-height:{max_height}">'
        f'<table class="xl"><thead>'
        f'<tr class="xl-colletters"><th></th>{headers_letters}</tr>'
        f'<tr><th>#</th>{headers_labels}</tr>'
        f'</thead><tbody>'
        f'{"".join(body_rows)}'
        f'</tbody></table></div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def plan_is_dirty() -> bool:
    return (st.session_state.get("plan_current")
            and st.session_state.get("plan_content", "")
                != st.session_state.get("plan_loaded_content", ""))


def draft_is_dirty() -> bool:
    return (st.session_state.get("draft_output", "")
            and st.session_state.get("draft_output", "")
                != st.session_state.get("draft_loaded_output", ""))


def any_dirty() -> bool:
    return plan_is_dirty() or draft_is_dirty()


# ---------------------------------------------------------------------------
# TITLE BAR
# ---------------------------------------------------------------------------
proj = st.session_state["project"] or "(no project)"
dirty_mark = "Modified - " if any_dirty() else ""
save_state = "UNSAVED" if any_dirty() else "Saved"
st.markdown(
    f'<div class="title-bar" id="waves-title-bar">'
    f'<div class="tb-left tb-drag">'
    f'<span class="app-icon">W</span>'
    f'<span class="app-name">Waves Method Book Toolkit</span>'
    f'</div>'
    f'<div class="tb-center tb-drag">{dirty_mark}{esc(proj)} - Waves ({save_state})</div>'
    f'<div class="tb-right">'
    f'<span class="model tb-drag">Model: {esc(get_model())}</span>'
    f'<span class="win-btns">'
    f'<button class="win-btn" data-win-action="minimize" '
    f'title="Minimize">&#x2212;</button>'
    f'<button class="win-btn" data-win-action="maximize" '
    f'title="Maximize / Restore">&#x25A1;</button>'
    f'<button class="win-btn close" data-win-action="close" '
    f'title="Close">&#x2715;</button>'
    f'</span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# QUICK ACCESS TOOLBAR
# ---------------------------------------------------------------------------
def do_save_current_sheet():
    """Context-aware save: saves whichever sheet has an editable buffer."""
    if st.session_state["sheet"] == "planning":
        if not st.session_state["project"]:
            status("Save: no project selected.")
            return
        rel = st.session_state.get("plan_current") or PLANNING_FILES[0]
        try:
            write_project_file(st.session_state["project"], rel,
                               st.session_state.get("plan_content", ""))
            st.session_state["plan_loaded_content"] = st.session_state.get("plan_content", "")
            status(f"Saved {rel}")
        except Exception as e:
            status(f"Save failed: {e}")
    elif st.session_state["sheet"] == "draft":
        if not st.session_state["project"]:
            status("Save: no project selected.")
            return
        fname = (st.session_state.get("draft_fname_val") or "chapter.md").strip()
        content = st.session_state.get("draft_output", "")
        if not content:
            status("Save: draft is empty.")
            return
        try:
            write_project_file(st.session_state["project"],
                               f"01-manuscript/{fname}", content)
            st.session_state["draft_loaded_output"] = content
            status(f"Saved 01-manuscript/{fname}")
        except Exception as e:
            status(f"Save failed: {e}")
    else:
        status("Nothing to save on this sheet.")


# ---------------------------------------------------------------------------
# SINGLE-LAYER TOOLBAR  (Save | Refresh | Tell-me)
# ---------------------------------------------------------------------------
with st.container(key="qat"):
    _qat_cols = st.columns([1, 1, 10])
    with _qat_cols[0]:
        if st.button("Save", key="qat_save",
                     help="Save the current sheet (Planning or Draft)"):
            do_save_current_sheet()
    with _qat_cols[1]:
        if st.button("Refresh", key="qat_refresh",
                     help="Refresh project list and status"):
            status("Refreshed.")
            st.rerun()
    with _qat_cols[2]:
        with st.container(key="tellme_wrap"):
            st.text_input(
                "Tell me",
                key="tellme",
                placeholder="\U0001F4A1  Tell me what you want to do (e.g. 'render', 'qa')",
                label_visibility="collapsed",
                help="Type a command to jump to it (e.g. 'save', 'render', 'qa')",
            )

# Tell-me jump shortcut: if user typed something that matches a sheet name, jump to it.
_tellme_val = (st.session_state.get("tellme") or "").strip().lower()
if _tellme_val:
    _sheet_keys = {k: k for k, _ in SHEETS}
    _sheet_keys.update({lbl.lower(): k for k, lbl in SHEETS})
    _aliases = {
        "save": "draft", "render": "render", "preview": "render",
        "qa": "qa", "scan": "scan", "review": "reviews", "reviews": "reviews",
        "draft": "draft", "plan": "planning", "planning": "planning",
        "setup": "setup", "new": "setup", "settings": "settings",
        "api": "settings", "key": "settings", "interview": "interview",
        "tasks": "tasks",
        "refine": "refine", "polish": "refine", "improve": "refine",
        "revise": "refine", "rewrite": "refine",
    }
    target = _aliases.get(_tellme_val) or _sheet_keys.get(_tellme_val)
    if target and target != st.session_state.get("sheet"):
        st.session_state["sheet"] = target
        st.session_state["tellme"] = ""
        st.rerun()


# ---------------------------------------------------------------------------
# CONFIRM DIALOG (st.dialog, 1.35+)
# ---------------------------------------------------------------------------
def _consume_confirm():
    c = st.session_state.get("confirm")
    if not c:
        return

    @st.dialog(c.get("title", "Confirm"))
    def _dlg():
        st.write(c.get("message", "Are you sure?"))
        col_ok, col_cancel = st.columns(2)
        with col_ok:
            if st.button("Yes", type="primary", key="confirm_yes"):
                c["on_ok"]()
                st.session_state["confirm"] = None
                st.rerun()
        with col_cancel:
            if st.button("Cancel", key="confirm_no"):
                st.session_state["confirm"] = None
                st.rerun()
    _dlg()


def ask_confirm(title: str, message: str, on_ok):
    st.session_state["confirm"] = {"title": title, "message": message, "on_ok": on_ok}


def xl_form_row(label: str, widget_fn, *, container_key: str | None = None, help_text: str = ""):
    """Render a single Excel-style form row: right-aligned label + widget.

    widget_fn is a callable returning the Streamlit widget value. The widget
    it creates should pass ``label_visibility="collapsed"`` so no duplicate
    label is shown.
    """
    wrap = st.container(key=container_key) if container_key else st.container()
    with wrap:
        lcol, vcol = st.columns([1, 3])
        with lcol:
            tip = f' title="{esc(help_text)}"' if help_text else ""
            st.markdown(
                f'<div class="xl-form-label"{tip}>{esc(label)}</div>',
                unsafe_allow_html=True,
            )
        with vcol:
            return widget_fn()


# ---------------------------------------------------------------------------
# SHEETS
# ---------------------------------------------------------------------------


def sheet_setup():
    st.markdown("## Setup - initialise a new book project")
    s_name = xl_form_row(
        "Project name",
        lambda: st.text_input(
            "Project name", placeholder="My_First_Book", key="setup_name",
            help="Folder name under projects/", label_visibility="collapsed"),
        container_key="xl_form_setup_name",
        help_text="Folder name under projects/",
    )
    s_author = xl_form_row(
        "Author name",
        lambda: st.text_input(
            "Author name", placeholder="Jane Doe", key="setup_author",
            help="Used in rendered PDFs", label_visibility="collapsed"),
        container_key="xl_form_setup_author",
    )
    s_genre = xl_form_row(
        "Genre",
        lambda: st.selectbox(
            "Genre", ["self-help", "memoir", "business", "fiction", "how-to"],
            key="setup_genre", help="Sets the default blueprint tone",
            label_visibility="collapsed"),
        container_key="xl_form_setup_genre",
    )
    s_subtitle = xl_form_row(
        "Subtitle (optional)",
        lambda: st.text_input(
            "Subtitle (optional)", key="setup_subtitle",
            label_visibility="collapsed"),
        container_key="xl_form_setup_subtitle",
    )

    def _run_init():
        with st.spinner("Initialising..."):
            set_mode("busy")
            r = run_script("init_book_project.py",
                           [s_name.strip(), "--path", str(PROJECTS_DIR),
                            "--genre", s_genre])
            set_mode("ready")
        if r["rc"] == 0:
            st.session_state["project"] = s_name.strip()
            status(f'Project "{s_name.strip()}" initialised.')
            st.success(f"Project {s_name.strip()} ready.")
        else:
            st.error("Init failed.")
        show_output(r)

    if st.button("Initialise project", type="primary", key="btn_setup_init",
                 help="Create the project folders, blueprint, CLAUDE.md, and manuscript stubs"):
        name = (s_name or "").strip()
        if not name:
            st.error("Project name is required.")
        elif "/" in name or "\\" in name or name.startswith("."):
            st.error("Invalid project name.")
        else:
            existing = PROJECTS_DIR / name
            if existing.exists():
                ask_confirm(
                    "Overwrite project?",
                    f'The folder "{name}" already exists. Re-initialising may overwrite '
                    f"scaffolding files. Continue?",
                    _run_init,
                )
            else:
                _run_init()


def interview_system(m: str) -> str:
    base = "You are conducting a clarifying interview with a book author using the Waves Method. "
    if m == "audience":
        return base + "Focus only on the target audience: who they are, their pains, what they've already tried, what transformation they want. Ask one question at a time."
    if m == "thesis":
        return base + "Pressure-test the author's thesis. Ask sharp questions about what is genuinely new, what evidence supports it, what a critic would say. One question at a time."
    if m == "stories":
        return base + "Elicit concrete stories the author can use. For each story ask: what happened, who was there, what changed, what the reader learns. One story at a time."
    return base + "Cover thesis, audience, voice, and key stories. Ask one or at most two tightly scoped questions per turn. Be warm but probing."


def sheet_interview():
    st.markdown("## Interview - ask Claude to interview the author")
    mode = st.selectbox(
        "Interview focus",
        [("clarify", "Full clarifying interview (thesis, audience, voice, stories)"),
         ("audience", "Audience-only deep dive"),
         ("thesis", "Thesis pressure-test"),
         ("stories", "Story inventory elicitation")],
        format_func=lambda t: t[1],
        key="interview_mode_sel",
        help="Determines the system prompt Claude uses")
    mode_value = mode[0]

    c1, c2, c3 = st.columns([2, 2, 2])
    if c1.button("Start interview", type="primary", key="btn_int_start",
                 help="Send the first turn to Claude"):
        if not st.session_state["interview"]:
            st.session_state["interview"].append({
                "role": "user",
                "content": f"Start a {mode_value} interview. Ask the first question."})
        try:
            with st.spinner("Asking Claude..."):
                set_mode("busy")
                r = llm_chat(st.session_state["interview"],
                             extend_system=interview_system(mode_value),
                             max_tokens=1200)
                set_mode("ready")
            st.session_state["interview"].append(
                {"role": "assistant", "content": r["content"]})
            status("Interview turn complete.")
            st.rerun()
        except Exception as e:
            set_mode("ready")
            st.error(f"Interview error: {e}")

    if c2.button("Save transcript", key="btn_int_save",
                 help="Write the interview to 00-planning/author-interview.md"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        elif not st.session_state["interview"]:
            st.warning("Nothing to save.")
        else:
            lines = ["# Author Interview", ""]
            for m in st.session_state["interview"]:
                lines.append(f'## {"Author" if m["role"] == "user" else "Claude"}')
                lines.append("")
                lines.append(m["content"])
                lines.append("")
            try:
                write_project_file(st.session_state["project"],
                                   "00-planning/author-interview.md",
                                   "\n".join(lines))
                st.success("Saved to 00-planning/author-interview.md")
                status("Interview saved.")
            except Exception as e:
                st.error(f"Save failed: {e}")

    if c3.button("Reset conversation", key="btn_int_reset",
                 help="Clear the transcript buffer"):
        if st.session_state["interview"]:
            ask_confirm(
                "Reset interview?",
                "This clears the current transcript. It does not affect saved files. Continue?",
                lambda: (st.session_state.__setitem__("interview", []),
                         status("Interview reset.")),
            )
        else:
            status("Interview already empty.")

    # Chat history render
    for m in st.session_state["interview"]:
        who = "You" if m["role"] == "user" else "Claude"
        cls = "user" if m["role"] == "user" else "assistant"
        st.markdown(
            f'<div class="msg {cls}"><div class="who">{who}</div>{esc(m["content"])}</div>',
            unsafe_allow_html=True)

    reply = st.text_area("Your answer", key="interview_msg", height=100,
                         placeholder="Type your answer...",
                         help="Submits as the next 'user' turn to Claude")
    if st.button("Send", type="primary", key="btn_int_send",
                 help="Append your message and request the next turn"):
        text = (reply or "").strip()
        if not text:
            st.warning("Message is empty.")
        else:
            st.session_state["interview"].append({"role": "user", "content": text})
            try:
                with st.spinner("Asking Claude..."):
                    set_mode("busy")
                    r = llm_chat(st.session_state["interview"],
                                 extend_system=interview_system(mode_value),
                                 max_tokens=1200)
                    set_mode("ready")
                st.session_state["interview"].append(
                    {"role": "assistant", "content": r["content"]})
                status("Interview turn complete.")
                st.rerun()
            except Exception as e:
                set_mode("ready")
                st.error(f"Interview error: {e}")


def sheet_planning():
    st.markdown("## Planning - edit the planning documents")
    rel = st.selectbox("File", PLANNING_FILES, key="plan_rel",
                       help="Planning files live under 00-planning/")

    c1, c2, c3, c4 = st.columns([1, 1, 2, 2])
    if c1.button("Load", key="btn_plan_load",
                 help="Load file content into the editor (overwrites buffer)"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        else:
            try:
                txt = read_project_file(st.session_state["project"], rel)
                st.session_state["plan_content"] = txt
                st.session_state["plan_loaded_content"] = txt
                st.session_state["plan_current"] = rel
                status(f"Loaded {rel}")
            except FileNotFoundError:
                st.session_state["plan_content"] = ""
                st.session_state["plan_loaded_content"] = ""
                st.session_state["plan_current"] = rel
                st.info(f"{rel} does not exist yet. Saving will create it.")
            except Exception as e:
                st.error(str(e))

    dirty_mark = " *" if plan_is_dirty() else ""
    st.caption(f"Editing: `{rel}`{dirty_mark}")
    content = st.text_area(
        "Content",
        value=st.session_state.get("plan_content", ""),
        height=420,
        key="plan_editor",
        label_visibility="collapsed",
        on_change=lambda: st.session_state.__setitem__(
            "plan_content", st.session_state.get("plan_editor", "")),
        help="Markdown content. Will be written verbatim.",
    )
    # Stream text_area value into plan_content so dirty-check works
    st.session_state["plan_content"] = content

    if c2.button("Save", type="primary", key="btn_plan_save",
                 help="Write the editor buffer to the selected file"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        else:
            try:
                write_project_file(st.session_state["project"], rel, content)
                st.session_state["plan_loaded_content"] = content
                st.session_state["plan_current"] = rel
                st.success(f"Saved {rel}")
                status(f"Saved {rel}")
            except Exception as e:
                st.error(f"Save failed: {e}")

    if c3.button("Draft this file with Claude", key="btn_plan_ai",
                 help="Ask Claude to draft or improve the selected planning file"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        else:
            prompt = (
                f'Draft or improve the file "{rel}" for the book project '
                f'"{st.session_state["project"]}". It must follow the Waves '
                f'Method conventions used in this toolkit. Return Markdown '
                f'only, no preamble. Current content (may be empty):\n\n'
                f'{content or "(empty)"}\n')
            try:
                with st.spinner("Drafting with Claude..."):
                    set_mode("busy")
                    r = llm_chat([{"role": "user", "content": prompt}],
                                 max_tokens=4096)
                    set_mode("ready")
                st.session_state["plan_content"] = r["content"]
                status("Draft ready. Review and Save.")
                st.rerun()
            except Exception as e:
                set_mode("ready")
                st.error(f"Draft failed: {e}")


def sheet_tasks():
    st.markdown("## Tasks - the Excel-backed tracker")

    def tasks_path() -> Path:
        root = resolve_project(st.session_state["project"])
        return root / f'{st.session_state["project"]}_Tasks.xlsx'

    c1, c2, c3 = st.columns([1, 1, 1])
    if c1.button("Create Tasks.xlsx", type="primary", key="btn_tasks_create",
                 help="Scaffold a fresh Tasks workbook"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        else:
            out = tasks_path()
            out.parent.mkdir(parents=True, exist_ok=True)
            with st.spinner("Creating..."):
                r = run_script("create_tasklist.py",
                               [st.session_state["project"], "--out", str(out)])
            show_output(r)
            if r["rc"] == 0:
                st.success("Tasks file ready.")
                status("Tasks.xlsx created.")
            else:
                st.error("Create failed.")

    c2.button("Reload", key="btn_tasks_reload",
              help="Re-read the workbook from disk")

    if c3.button("Summary", key="btn_tasks_summary",
                 help="Run the wave-level progress summary"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        else:
            r = run_script("update_tasklist.py", [str(tasks_path()), "--summary"])
            show_output(r)

    if st.session_state["project"]:
        try:
            p = tasks_path()
            if not p.exists():
                st.info("Tasks file not yet created.")
            else:
                from openpyxl import load_workbook
                wb = load_workbook(p)
                if "Tasks" not in wb.sheetnames:
                    st.error("No Tasks sheet in the workbook.")
                else:
                    ws = wb["Tasks"]
                    rows = []
                    status_counts = {"todo": 0, "in-progress": 0, "done": 0, "blocked": 0}
                    for row in ws.iter_rows(min_row=2, values_only=True):
                        if row[0] is None:
                            continue
                        s = str(row[5] or "").lower()
                        if s in status_counts:
                            status_counts[s] += 1
                        rows.append([
                            row[0], row[1], row[2], row[3], row[4],
                            {"value": (row[5] or ""),
                             "class": ("cf-ok" if s == "done"
                                       else "cf-warn" if s == "in-progress"
                                       else "cf-bad" if s == "blocked"
                                       else "")},
                            row[6] or "",
                            row[7] or "",
                        ])
                    st.caption(
                        f"Rows: {len(rows)} &nbsp;|&nbsp; "
                        f"Todo {status_counts['todo']} &nbsp;|&nbsp; "
                        f"Doing {status_counts['in-progress']} &nbsp;|&nbsp; "
                        f"Done {status_counts['done']} &nbsp;|&nbsp; "
                        f"Blocked {status_counts['blocked']}"
                    )
                    render_xl_table(
                        columns=[
                            {"label": "#",       "type": "num"},
                            {"label": "Phase",   "type": "text"},
                            {"label": "Wave",    "type": "num"},
                            {"label": "Task",    "type": "wrap"},
                            {"label": "Details", "type": "wrap"},
                            {"label": "Status",  "type": "text"},
                            {"label": "Date",    "type": "text"},
                            {"label": "Notes",   "type": "wrap"},
                        ],
                        rows=rows,
                    )

                    st.markdown("**Update a task row**")
                    u1, u2, u3, u4, u5 = st.columns([1, 2, 3, 1, 1])
                    tnum = u1.number_input("Task #", min_value=1, step=1, key="task_num",
                                           help="Row number from column A")
                    tstatus = u2.selectbox(
                        "Status", ["", "todo", "in-progress", "done", "blocked"],
                        key="task_status", help="New status for the selected row")
                    tnotes = u3.text_input("Notes", key="task_notes",
                                           help="Replaces the note cell")
                    no_date = u4.checkbox("No date", key="task_no_date",
                                          help="Clear the date cell instead of writing today")
                    if u5.button("Apply", type="primary", key="btn_tasks_apply",
                                 help="Write the update back into the workbook"):
                        args = [str(p), "--task", str(int(tnum))]
                        if tstatus: args += ["--status", tstatus]
                        if tnotes:  args += ["--notes", tnotes]
                        if no_date: args += ["--no-date"]
                        r = run_script("update_tasklist.py", args)
                        show_output(r)
                        if r["rc"] == 0:
                            st.success("Updated.")
                            status(f"Task {int(tnum)} updated.")
                            st.rerun()
        except Exception as e:
            st.error(str(e))


def sheet_draft():
    st.markdown("## Draft - ask Claude to draft a chapter")
    d_fname = xl_form_row(
        "Chapter file name",
        lambda: st.text_input(
            "Chapter file name", placeholder="02-ch01.md", key="draft_fname",
            help="Relative to 01-manuscript/", label_visibility="collapsed"),
        container_key="xl_form_draft_fname",
    )
    st.session_state["draft_fname_val"] = d_fname
    d_title = xl_form_row(
        "Chapter number + title",
        lambda: st.text_input(
            "Chapter number + title", placeholder="1 - The First Test",
            key="draft_title", help="Used verbatim as the chapter heading",
            label_visibility="collapsed"),
        container_key="xl_form_draft_title",
    )
    d_words = xl_form_row(
        "Target word count",
        lambda: st.number_input(
            "Target word count", min_value=500, max_value=20000, value=3000,
            step=500, key="draft_words", help="Soft target for Claude",
            label_visibility="collapsed"),
        container_key="xl_form_draft_words",
    )
    d_hook = xl_form_row(
        "Opening hook",
        lambda: st.text_area(
            "Opening hook", height=70, key="draft_hook",
            help="The first scene or vivid specific",
            label_visibility="collapsed"),
        container_key="xl_form_draft_hook",
    )
    d_arg = xl_form_row(
        "Core argument",
        lambda: st.text_area("Core argument", height=70, key="draft_arg",
                             label_visibility="collapsed"),
        container_key="xl_form_draft_arg",
    )
    d_sto = xl_form_row(
        "Key stories / examples",
        lambda: st.text_area("Key stories / examples", height=70, key="draft_sto",
                             label_visibility="collapsed"),
        container_key="xl_form_draft_sto",
    )
    d_take = xl_form_row(
        "Takeaway (one sentence)",
        lambda: st.text_area("Takeaway (one sentence)", height=70, key="draft_take",
                             label_visibility="collapsed"),
        container_key="xl_form_draft_take",
    )
    d_close = xl_form_row(
        "Closing beat",
        lambda: st.text_area("Closing beat", height=70, key="draft_close",
                             label_visibility="collapsed"),
        container_key="xl_form_draft_close",
    )
    d_ctx = xl_form_row(
        "Additional context",
        lambda: st.text_area(
            "Additional context",
            placeholder="Anything Claude should read alongside the blueprint",
            height=90, key="draft_ctx", label_visibility="collapsed"),
        container_key="xl_form_draft_ctx",
    )

    cb1, cb2 = st.columns([2, 1])
    if cb1.button("Draft chapter with Claude", type="primary", key="btn_draft_run",
                  help="Send the brief + planning docs to Claude"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        elif not d_title.strip():
            st.warning("Chapter number + title required.")
        else:
            planning = ""
            for fname in ["thesis.md", "audience.md", "style-guide.md",
                          "outline.md", "chapter-structures.md"]:
                try:
                    c = read_project_file(st.session_state["project"],
                                          f"00-planning/{fname}")
                    planning += f"\n\n### {fname}\n{c}"
                except Exception:
                    pass
            prompt_parts = [
                f'Draft chapter "{d_title}" for project "{st.session_state["project"]}".',
                f'Target ~{int(d_words)} words of finished manuscript prose. Markdown only, no preamble.',
                "Open with the hook, deliver the argument through story first, then name the lesson, end on the closing beat.",
                "",
                f'Hook: {d_hook or "(not provided)"}',
                f'Core argument: {d_arg or "(not provided)"}',
                f'Key stories / examples: {d_sto or "(not provided)"}',
                f'One-sentence takeaway: {d_take or "(not provided)"}',
                f'Closing beat: {d_close or "(not provided)"}',
            ]
            if d_ctx.strip():
                prompt_parts.append(f"Additional context: {d_ctx}")
            if planning:
                prompt_parts.append(f"\nProject planning documents:{planning}")
            try:
                with st.spinner("Drafting with Claude..."):
                    set_mode("busy")
                    r = llm_chat([{"role": "user",
                                   "content": "\n".join(prompt_parts)}],
                                 max_tokens=8192)
                    set_mode("ready")
                st.session_state["draft_output"] = r["content"]
                st.session_state["draft_loaded_output"] = ""  # force dirty
                out_tok = (r.get("usage") or {}).get("output_tokens")
                status(f"Draft ready ({out_tok} output tokens).")
            except Exception as e:
                set_mode("ready")
                st.error(f"Draft failed: {e}")

    draft_val = st.text_area(
        "Generated chapter",
        value=st.session_state.get("draft_output", ""),
        height=400, key="draft_out_area",
        help="Edit before saving if needed",
    )
    st.session_state["draft_output"] = draft_val

    if cb2.button("Save to manuscript", key="btn_draft_save",
                  help="Write the chapter file under 01-manuscript/"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        elif not st.session_state["draft_output"]:
            st.warning("Nothing to save.")
        else:
            fname = (d_fname or "chapter.md").strip()
            try:
                write_project_file(st.session_state["project"],
                                   f"01-manuscript/{fname}",
                                   st.session_state["draft_output"])
                st.session_state["draft_loaded_output"] = st.session_state["draft_output"]
                st.success(f"Saved 01-manuscript/{fname}")
                status(f"Saved 01-manuscript/{fname}")
            except Exception as e:
                st.error(f"Save failed: {e}")


def sheet_scan():
    st.markdown("## Scan - run the style guide scanner")
    if st.button("Run Style Scan", type="primary", key="btn_scan_run",
                 help="Read every .md under 01-manuscript/ and apply banned-word/phrase checks"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        else:
            try:
                root = resolve_project(st.session_state["project"])
                ms = root / "01-manuscript"
                if not ms.exists():
                    st.error("manuscript folder missing.")
                    return
                with st.spinner("Scanning..."):
                    set_mode("busy")
                    r = run_script("run_scan.py",
                                   ["--manuscript", str(ms), "--json"])
                    set_mode("ready")
                if r["stderr"]:
                    show_output({"stdout": "", "stderr": r["stderr"]})
                try:
                    data = json.loads(r["stdout"]) if r["stdout"].strip() else None
                except Exception:
                    data = None
                if data and isinstance(data.get("chapters"), list):
                    chs = data["chapters"]
                    max_words = max((c.get("word_count") or 0 for c in chs), default=1) or 1
                    rows = []
                    for c in chs:
                        em = c.get("em_dashes") or 0
                        semi = c.get("semicolons") or 0
                        frag = c.get("fragment_count") or 0
                        bw = c.get("banned_words_hits") or []
                        bp = c.get("banned_phrases_hits") or []
                        rows.append([
                            c.get("file"),
                            {"value": c.get("word_count"),
                             "bar": (c.get("word_count") or 0) / max_words,
                             "bar_class": ""},
                            c.get("sentence_count"),
                            c.get("std_sentence_length"),
                            {"value": frag,
                             "class": "cf-ok" if frag == 0 else "cf-warn"},
                            c.get("and_but_so_starts"),
                            c.get("single_sentence_paragraphs"),
                            {"value": em,
                             "class": "cf-ok" if em == 0 else "cf-bad"},
                            {"value": semi,
                             "class": "cf-ok" if semi == 0 else "cf-bad"},
                            {"value": ", ".join(f'{h.get("word")}({h.get("count")})' for h in bw) or "-",
                             "class": "cf-ok" if not bw else "cf-bad"},
                            {"value": ", ".join(f'{h.get("phrase")}({h.get("count")})' for h in bp) or "-",
                             "class": "cf-ok" if not bp else "cf-bad"},
                        ])
                    render_xl_table(
                        columns=[
                            {"label": "Chapter",        "type": "text"},
                            {"label": "Words",          "type": "num"},
                            {"label": "Sents",          "type": "num"},
                            {"label": "Std",            "type": "num"},
                            {"label": "Frag",           "type": "num"},
                            {"label": "And/But/So",     "type": "num"},
                            {"label": "1-sent paras",   "type": "num"},
                            {"label": "Em dashes",      "type": "num"},
                            {"label": "Semi",           "type": "num"},
                            {"label": "Banned words",   "type": "wrap"},
                            {"label": "Banned phrases", "type": "wrap"},
                        ],
                        rows=rows,
                    )
                    status(f"Scan complete. {len(rows)} chapter(s).")
                else:
                    st.info("Scan ran but returned no chapter data.")
            except Exception as e:
                set_mode("ready")
                st.error(str(e))


def sheet_reviews():
    st.markdown("## Reviews - 19 parallel review checklists")

    c1, c2 = st.columns([1, 1])
    if c1.button("Generate 19 Checklists", key="btn_reviews_gen",
                 help="Create the checklist files in 00-planning/Review Checklists/"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        else:
            root = resolve_project(st.session_state["project"])
            dest = root / "00-planning" / "Review Checklists"
            source = ROOT / "Review Checklists"
            args = [st.session_state["project"], "--dest", str(dest), "--overwrite"]
            if source.exists():
                args += ["--source", str(source)]
            with st.spinner("Generating..."):
                r = run_script("create_review_checklist.py", args)
            show_output(r)
            if r["rc"] == 0:
                st.success("Checklists generated.")
                status("Checklists generated.")

    run_all = c2.button("Run All 19 Reviews with Claude", type="primary",
                        key="btn_reviews_run_all",
                        help="Send every checklist plus the manuscript to Claude in sequence")

    review_files: list[str] = []
    if st.session_state["project"]:
        try:
            root = resolve_project(st.session_state["project"])
            rdir = root / "00-planning" / "Review Checklists"
            if rdir.exists():
                review_files = sorted(
                    p.name for p in rdir.iterdir()
                    if p.is_file() and p.suffix.lower() in (".md", ".txt"))
        except Exception:
            pass

    if review_files:
        st.caption(f"{len(review_files)} checklist(s) detected.")

        def gather_manuscript() -> str:
            root = resolve_project(st.session_state["project"])
            ms = root / "01-manuscript"
            if not ms.exists():
                return ""
            out = []
            for p in sorted(ms.iterdir()):
                if p.is_file() and p.suffix.lower() in (".md", ".txt"):
                    try:
                        out.append(f"\n\n### {p.name}\n"
                                   f'{p.read_text(encoding="utf-8", errors="replace")}')
                    except Exception:
                        pass
            return "".join(out)

        def run_one(name: str, manuscript: str):
            root = resolve_project(st.session_state["project"])
            check = (root / "00-planning" / "Review Checklists" / name).read_text(
                encoding="utf-8", errors="replace")
            prompt = (
                "You are executing the following review checklist against the manuscript. "
                "Return your findings in the exact OUTPUT FORMAT specified in the checklist. "
                "At the end, include a FINAL SUMMARY with counts per severity.\n\n"
                f"=== CHECKLIST ===\n{check}\n\n=== MANUSCRIPT ==={manuscript}\n"
            )
            r = llm_chat([{"role": "user", "content": prompt}], max_tokens=4096)
            st.session_state["review_results"][name] = r["content"]

        if run_all:
            if not st.session_state["project"]:
                st.warning("Select a project first.")
            else:
                manuscript = gather_manuscript()
                set_mode("busy")
                prog = st.progress(0.0, text="Starting...")
                for i, name in enumerate(review_files):
                    prog.progress(i / len(review_files), text=f"Running {name}")
                    try:
                        run_one(name, manuscript)
                    except Exception as e:
                        st.session_state["review_results"][name] = f"ERROR: {e}"
                prog.progress(1.0, text="All reviews complete.")
                set_mode("ready")
                status("All reviews complete.")

        for name in review_files:
            result = st.session_state["review_results"].get(name, "")
            state_label = ("done" if result and not result.startswith("ERROR:")
                           else "error" if result.startswith("ERROR:") else "pending")
            cf = ("cf-ok" if state_label == "done"
                  else "cf-bad" if state_label == "error" else "cf-warn")
            with st.expander(f"{name}  -  {state_label}", expanded=False):
                rc1, _rc2 = st.columns([1, 5])
                if rc1.button("Run Selected Review", key=f"rev_run_{name}",
                              help="Run only this checklist"):
                    try:
                        with st.spinner(f"Running {name}..."):
                            set_mode("busy")
                            run_one(name, gather_manuscript())
                            set_mode("ready")
                        result = st.session_state["review_results"][name]
                        status(f"Review done: {name}")
                    except Exception as e:
                        set_mode("ready")
                        st.error(str(e))
                st.markdown(
                    f'<div class="output-box" style="border-left:4px solid transparent" '
                    f'class="{cf}">{esc(result) or "(no output yet)"}</div>',
                    unsafe_allow_html=True)
    elif st.session_state["project"]:
        st.info("No checklist files found. Click Generate 19 Checklists first.")


def sheet_refine():
    """Iterative critic/rewriter loop over one manuscript chunk at a time."""
    st.markdown("## Refine - iterative critic/rewriter loop")
    st.caption(
        "Score a chunk of manuscript, rewrite to address issues, re-score. "
        "The loop stops when every dimension hits the target, scores plateau, "
        "or the pass budget runs out. Each pass is inspectable below."
    )
    rs = st.session_state["refine_state"]

    # ---------------- Source ----------------
    st.markdown("**Source**")
    manuscript_files: list[str] = []
    if st.session_state["project"]:
        try:
            root = resolve_project(st.session_state["project"])
            ms = root / "01-manuscript"
            if ms.exists():
                manuscript_files = sorted(
                    p.name for p in ms.iterdir()
                    if p.is_file() and p.suffix.lower() in (".md", ".txt")
                )
        except Exception:
            pass

    src_cols = st.columns([3, 1])
    with src_cols[0]:
        pick = st.selectbox(
            "Manuscript file",
            ["(choose)"] + manuscript_files,
            key="refine_src_file",
            help="Pick a chapter from 01-manuscript/, or paste text below.",
            label_visibility="collapsed",
        )
    with src_cols[1]:
        if st.button("Load file", key="btn_refine_load",
                     help="Load the selected file into the editor below"):
            if not st.session_state["project"]:
                st.warning("Select a project first.")
            elif pick and pick != "(choose)":
                try:
                    content = read_project_file(
                        st.session_state["project"],
                        f"01-manuscript/{pick}",
                    )
                    rs["source_path"] = pick
                    rs["source_text"] = content
                    rs["chunks"] = []
                    rs["passes"] = []
                    rs["accepted"] = {}
                    status(f"Loaded {pick} ({len(content)} chars)")
                    st.rerun()
                except Exception as e:
                    st.error(f"Load failed: {e}")

    text = st.text_area(
        "Manuscript text",
        value=rs.get("source_text", ""),
        height=200,
        key="refine_src_text",
        help=("Paste raw text here, or load a file above. Long text is split "
              "on markdown headings (~12k chars max per chunk)."),
        label_visibility="collapsed",
    )
    rs["source_text"] = text

    # ---------------- Voice anchor (optional) ----------------
    with st.expander("Voice anchor (optional)", expanded=False):
        st.caption(
            "A short sample of the author's existing work. Used to calibrate "
            "the style dimension and anchor rewrites."
        )
        voice = st.text_area(
            "Voice sample",
            value=rs.get("voice_sample", ""),
            height=120,
            key="refine_voice",
            label_visibility="collapsed",
        )
        rs["voice_sample"] = voice

    # ---------------- Settings ----------------
    c1, c2, c3 = st.columns(3)
    mp = c1.number_input(
        "Max passes",
        min_value=1, max_value=10,
        value=int(rs.get("max_passes", 5)),
        key="refine_max_passes",
        help="Critic + rewriter cycles before we stop.",
    )
    tg = c2.slider(
        "Target score",
        min_value=7.0, max_value=10.0,
        value=float(rs.get("target", 9.0)),
        step=0.5,
        key="refine_target",
        help="Every dimension must reach this to declare victory.",
    )
    dc = c3.slider(
        "Plateau cutoff",
        min_value=0.1, max_value=1.0,
        value=float(rs.get("delta_cutoff", 0.3)),
        step=0.1,
        key="refine_delta",
        help="If no dimension improves by more than this in a pass, stop.",
    )
    rs["max_passes"] = int(mp)
    rs["target"] = float(tg)
    rs["delta_cutoff"] = float(dc)

    # ---------------- Run + Reset ----------------
    run_cols = st.columns([2, 1, 4])
    if run_cols[0].button(
        "Run refinement loop", type="primary", key="btn_refine_run",
        help="Chunk the text, score, rewrite, re-score for each chunk.",
    ):
        src = (text or "").strip()
        if not src:
            st.warning("Nothing to refine. Paste text or load a file.")
        else:
            try:
                chunks = split_by_headings(src)
            except Exception as e:
                chunks = []
                st.error(f"Chunking failed: {e}")
            if chunks:
                rs["chunks"] = chunks
                rs["passes"] = []
                rs["accepted"] = {}
                set_mode("busy")
                prog = st.progress(0.0, text=f"0/{len(chunks)} chunks")
                for i, chunk in enumerate(chunks):
                    prog.progress(
                        i / max(len(chunks), 1),
                        text=f"Refining chunk {i + 1}/{len(chunks)}",
                    )
                    try:
                        passes = refine_chunk(
                            chunk,
                            llm_chat_fn=llm_chat,
                            voice_sample=rs.get("voice_sample", ""),
                            max_passes=rs["max_passes"],
                            target=rs["target"],
                            delta_cutoff=rs["delta_cutoff"],
                        )
                        rs["passes"].append(passes)
                        rs["accepted"][i] = final_text(passes) or chunk
                    except Exception as e:
                        rs["passes"].append([])
                        rs["accepted"][i] = chunk
                        st.error(f"Chunk {i + 1} failed: {e}")
                prog.progress(1.0, text=f"Done - {len(chunks)} chunk(s)")
                set_mode("ready")
                status(f"Refined {len(chunks)} chunk(s).")

    if run_cols[1].button(
        "Reset", key="btn_refine_reset",
        help="Clear loaded chunks and accepted rewrites.",
    ):
        rs["chunks"] = []
        rs["passes"] = []
        rs["accepted"] = {}
        status("Refine state cleared.")
        st.rerun()

    # ---------------- Results ----------------
    chunks = rs.get("chunks") or []
    if chunks:
        passes_all = rs.get("passes") or []
        st.markdown("### Results")
        for i, chunk in enumerate(chunks):
            passes = passes_all[i] if i < len(passes_all) else []
            first_line = ""
            for ln in chunk.splitlines():
                if ln.strip():
                    first_line = ln.strip()[:80]
                    break
            if not first_line:
                first_line = f"(chunk {i + 1})"

            header_bits = [f"Chunk {i + 1}"]
            accepted_passes = [p for p in passes if not p.rejected_reason]
            if accepted_passes:
                start_score = passes[0].report_before.overall
                best = max(accepted_passes, key=lambda p: p.report_after.overall)
                header_bits.append(f"{start_score:.1f} -> {best.report_after.overall:.1f}")
            rejects = sum(1 for p in passes if p.rejected_reason)
            if rejects:
                header_bits.append(f"{rejects} rejected")
            header = f"{' | '.join(header_bits)}: {first_line}"

            with st.expander(header, expanded=(len(chunks) == 1)):
                _render_refine_chunk(rs, i, chunk, passes)

    # ---------------- Save ----------------
    if rs.get("accepted") and chunks:
        st.markdown("### Save")
        save_cols = st.columns([3, 1, 3])
        default_name = rs.get("source_path") or "refined.md"
        out_name = save_cols[0].text_input(
            "Write to",
            value=default_name,
            key="refine_save_name",
            help="Filename under 01-manuscript/. Overwrites if the file exists.",
            label_visibility="collapsed",
        )
        if save_cols[1].button(
            "Save", key="btn_refine_save",
            help="Write the accepted version of each chunk back to disk.",
        ):
            if not st.session_state["project"]:
                st.warning("Select a project first.")
            elif not out_name.strip():
                st.warning("Output filename required.")
            else:
                accepted = rs.get("accepted") or {}
                out = "\n\n".join(
                    accepted.get(j, chunks[j]) for j in range(len(chunks))
                )
                try:
                    write_project_file(
                        st.session_state["project"],
                        f"01-manuscript/{out_name.strip()}",
                        out,
                    )
                    st.success(f"Saved 01-manuscript/{out_name.strip()}")
                    status(f"Saved 01-manuscript/{out_name.strip()}")
                except Exception as e:
                    st.error(f"Save failed: {e}")


def _render_refine_chunk(rs: dict, i: int, chunk: str, passes: list):
    """Render one chunk's refinement history inside an expander.

    Side effect: mutates ``rs["accepted"][i]`` based on the radio selection so
    the Save button picks up the chosen version.
    """
    if not passes:
        st.info(
            "No passes recorded for this chunk. Click "
            '"Run refinement loop" above to score and rewrite it.'
        )
        return

    # ---- Version picker ----
    options = ["original"]
    for p in passes:
        if p.rejected_reason:
            options.append(f"pass-{p.pass_num} (rejected)")
        else:
            options.append(f"pass-{p.pass_num} (overall {p.report_after.overall:.2f})")

    current = rs["accepted"].get(i, chunk)
    default_idx = 0
    for j, p in enumerate(passes):
        if not p.rejected_reason and p.after == current:
            default_idx = j + 1
            break

    pick = st.radio(
        "Version to keep",
        options=options,
        index=default_idx,
        key=f"refine_pick_{i}",
        horizontal=True,
    )
    if pick == "original":
        rs["accepted"][i] = chunk
    else:
        try:
            pnum = int(pick.split("-", 1)[1].split(" ", 1)[0])
        except (IndexError, ValueError):
            pnum = -1
        chosen = next(
            (p for p in passes
             if p.pass_num == pnum and not p.rejected_reason),
            None,
        )
        rs["accepted"][i] = chosen.after if chosen is not None else chunk

    # ---- Scorecard (dimension rows x pass columns) ----
    dims = list(DIMENSIONS) + ["overall"]
    starting = [
        f"{passes[0].report_before.scores.get(d, 0.0):.2f}"
        for d in DIMENSIONS
    ]
    starting.append(f"{passes[0].report_before.overall:.2f}")
    score_table: dict[str, list[str]] = {
        "dimension": dims,
        "starting": starting,
    }
    for p in passes:
        if p.rejected_reason:
            continue
        after = p.report_after
        row = [f"{after.scores.get(d, 0.0):.2f}" for d in DIMENSIONS]
        row.append(f"{after.overall:.2f}")
        score_table[f"pass {p.pass_num}"] = row
    st.dataframe(score_table, hide_index=True, use_container_width=True)

    # ---- Per-pass detail ----
    for p in passes:
        if p.rejected_reason:
            st.markdown(
                f"**Pass {p.pass_num}** - rejected: {esc(p.rejected_reason)}"
            )
            continue
        st.markdown(
            f"**Pass {p.pass_num}** - overall {p.report_after.overall:.2f} "
            f"(\u0394 overall {p.overall_delta:+.2f}, "
            f"best dim \u0394 {p.delta:+.2f})"
        )
        if p.report_after.summary:
            st.caption(p.report_after.summary)
        top_issues = p.report_before.issues[:5]
        if top_issues:
            lines = []
            for iss in top_issues:
                lines.append(
                    f"- [{esc(iss.severity)}] {esc(iss.dimension)} "
                    f"(L{iss.line_start}-{iss.line_end}): {esc(iss.problem)}"
                )
            st.markdown("\n".join(lines))
        with st.expander("Diff", expanded=False):
            st.code(p.unified_diff() or "(no textual diff)", language="diff")


def sheet_render():
    st.markdown("## Render - produce the PDF")
    r_author = xl_form_row(
        "Author name",
        lambda: st.text_input(
            "Author name", placeholder="Jane Doe", key="render_author",
            help="Appears on the cover page", label_visibility="collapsed"),
        container_key="xl_form_render_author",
    )
    r_subtitle = xl_form_row(
        "Subtitle",
        lambda: st.text_input(
            "Subtitle", key="render_subtitle", help="Optional subtitle",
            label_visibility="collapsed"),
        container_key="xl_form_render_subtitle",
    )
    r_chapters = xl_form_row(
        "Preview chapters",
        lambda: st.number_input(
            "Preview chapters", min_value=1, max_value=30, value=3,
            key="render_chap",
            help="Number of chapters in the preview PDF",
            label_visibility="collapsed"),
        container_key="xl_form_render_chap",
    )

    b1, b2 = st.columns(2)
    if b1.button("Render Preview PDF", key="btn_render_preview",
                 help="Render the first N chapters for quick review"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        else:
            root = resolve_project(st.session_state["project"])
            out = root / f'{st.session_state["project"]}_Preview.pdf'
            args = [
                "--project", st.session_state["project"],
                "--author", r_author or "Author",
                "--manuscript", str(root / "01-manuscript"),
                "--fonts", str(ROOT / "fonts" / "static"),
                "--chapters", str(int(r_chapters)),
                "--out", str(out),
            ]
            with st.spinner("Rendering preview..."):
                set_mode("busy")
                r = run_script("gen_preview.py", args)
                set_mode("ready")
            show_output(r)
            if r["rc"] == 0 and out.exists():
                with open(out, "rb") as f:
                    st.download_button("Download preview PDF",
                                       data=f.read(), file_name=out.name,
                                       mime="application/pdf",
                                       help="Save the rendered preview to disk")
                st.success("Preview rendered.")
                status("Preview rendered.")

    if b2.button("Render Full PDF", type="primary", key="btn_render_full",
                 help="Render the entire manuscript as a print-ready PDF"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        else:
            root = resolve_project(st.session_state["project"])
            out = root / f'{st.session_state["project"]}_Final.pdf'
            args = [
                "--project", st.session_state["project"],
                "--author", r_author or "Author",
                "--subtitle", r_subtitle,
                "--manuscript", str(root / "01-manuscript"),
                "--fonts", str(ROOT / "fonts" / "static"),
                "--out", str(out),
            ]
            with st.spinner("Rendering full book..."):
                set_mode("busy")
                r = run_script("gen_full_pdf.py", args)
                set_mode("ready")
            show_output(r)
            if r["rc"] == 0 and out.exists():
                with open(out, "rb") as f:
                    st.download_button("Download full PDF",
                                       data=f.read(), file_name=out.name,
                                       mime="application/pdf",
                                       help="Save the final PDF to disk")
                st.success("Full PDF rendered.")
                status("Full PDF rendered.")


def sheet_qa():
    st.markdown("## QA - widows, orphans, word spacing")
    kind = xl_form_row(
        "Which PDF",
        lambda: st.selectbox(
            "Which PDF", ["full", "preview"], key="qa_kind",
            help="Which rendered PDF to inspect",
            label_visibility="collapsed"),
        container_key="xl_form_qa_kind",
    )
    if st.button("Run Final QA", type="primary", key="btn_qa_run",
                 help="Scan the PDF page-by-page for widows, orphans, loose spacing"):
        if not st.session_state["project"]:
            st.warning("Select a project first.")
        else:
            root = resolve_project(st.session_state["project"])
            pdf = root / (f'{st.session_state["project"]}_Final.pdf'
                          if kind == "full"
                          else f'{st.session_state["project"]}_Preview.pdf')
            if not pdf.exists():
                st.error("PDF not found. Render it first.")
                return
            with st.spinner("Running QA..."):
                set_mode("busy")
                r = run_script("final_qa.py", [str(pdf), "--json"])
                set_mode("ready")
            try:
                d = json.loads(r["stdout"]) if r["stdout"].strip() else None
            except Exception:
                d = None
            if d:
                s1, s2, s3, s4 = st.columns(4)
                s1.metric("Pages", d.get("total_pages", 0))
                s2.metric("Widows", d.get("widows_count", 0))
                s3.metric("Orphans", d.get("orphans_count", 0))
                s4.metric("Loose spacing", d.get("loose_spacing_count", 0))

                rows = []
                for k in ("widows", "orphans", "loose_spacing"):
                    for it in d.get(k, []) or []:
                        cls = "cf-bad" if k in ("widows", "orphans") else "cf-warn"
                        rows.append([
                            {"value": k, "class": cls},
                            it.get("page"),
                            it.get("detail") or json.dumps(it, ensure_ascii=False),
                        ])
                if rows:
                    render_xl_table(
                        columns=[
                            {"label": "Kind",   "type": "text"},
                            {"label": "Page",   "type": "num"},
                            {"label": "Detail", "type": "wrap"},
                        ],
                        rows=rows,
                    )
                else:
                    st.success("No QA issues detected.")
                status("QA complete.")
            else:
                show_output(r)


def sheet_settings():
    st.markdown("## Settings")
    cfg = load_config()

    st.markdown("#### Project")
    projects = list_projects()
    options = ["(none)"] + projects
    idx = options.index(st.session_state["project"]) if st.session_state["project"] in options else 0
    pick = xl_form_row(
        "Active project",
        lambda: st.selectbox(
            "Active project", options, index=idx, key="settings_proj_pick",
            help="Change the active project used across all sheets",
            label_visibility="collapsed"),
        container_key="xl_form_settings_project",
    )
    if pick != ("(none)" if not st.session_state["project"] else st.session_state["project"]):
        st.session_state["project"] = "" if pick == "(none)" else pick
        status(f'Active project: {st.session_state["project"] or "(none)"}')

    st.markdown("#### API")
    new_key = xl_form_row(
        "Anthropic API key",
        lambda: st.text_input(
            "Anthropic API key", type="password", placeholder="sk-ant-...",
            key="set_key", help="Stored in webapp/.config.json (gitignored)",
            label_visibility="collapsed"),
        container_key="xl_form_settings_key",
    )
    new_model = xl_form_row(
        "Model",
        lambda: st.text_input(
            "Model", value=cfg.get("model", DEFAULT_MODEL), key="set_model",
            help="Claude model ID, e.g. claude-opus-4-7",
            label_visibility="collapsed"),
        container_key="xl_form_settings_model",
    )

    c3, c4 = st.columns(2)
    c3.text_input("API key status", disabled=True,
                  value=("Key loaded from env" if os.environ.get("ANTHROPIC_API_KEY")
                         else ("Key loaded from file" if cfg.get("api_key")
                               else "No key set")))
    c4.text_input("Projects directory", value=str(PROJECTS_DIR), disabled=True)

    if st.button("Save settings", type="primary", key="btn_set_save",
                 help="Persist model + API key to webapp/.config.json"):
        body = dict(cfg)
        if new_model.strip():
            body["model"] = new_model.strip()
        if new_key:
            body["api_key"] = new_key.strip()
        save_config(body)
        st.success("Settings saved.")
        status("Settings saved.")

    st.caption(
        "For shared machines, prefer setting the environment variable "
        "`ANTHROPIC_API_KEY` instead of storing the key in the config file.")


# Dispatch to the selected sheet
DISPATCH = {
    "setup":     sheet_setup,
    "interview": sheet_interview,
    "planning":  sheet_planning,
    "tasks":     sheet_tasks,
    "draft":     sheet_draft,
    "scan":      sheet_scan,
    "reviews":   sheet_reviews,
    "refine":    sheet_refine,
    "render":    sheet_render,
    "qa":        sheet_qa,
    "settings":  sheet_settings,
}
with st.container(key="sheet_wrap"):
    DISPATCH[st.session_state["sheet"]]()

# Consume any pending confirm dialog
_consume_confirm()


# ---------------------------------------------------------------------------
# SHEET TABS (bottom)
# ---------------------------------------------------------------------------
with st.container(key="sheet_tabs"):
    _nav_cols = [1, 1, 1, 1]          # first, prev, next, last
    _tab_cols = [1] * len(SHEETS)
    _fill_col = [4]
    _st_cols = st.columns(_nav_cols + _tab_cols + _fill_col)
    _sheet_keys = [k for k, _ in SHEETS]
    _cur_idx = _sheet_keys.index(st.session_state["sheet"]) if st.session_state["sheet"] in _sheet_keys else 0

    # Nav arrows
    def _goto(idx):
        idx = max(0, min(len(_sheet_keys) - 1, idx))
        st.session_state["sheet"] = _sheet_keys[idx]
        status(f"Sheet: {_sheet_keys[idx]}")
        st.rerun()

    with _st_cols[0]:
        if st.button("\u23EE", key="stnav_first",
                     help="Go to first sheet (Ctrl+Home)"):
            _goto(0)
    with _st_cols[1]:
        if st.button("\u25C0", key="stnav_prev",
                     help="Previous sheet (Ctrl+PgUp)"):
            _goto(_cur_idx - 1)
    with _st_cols[2]:
        if st.button("\u25B6", key="stnav_next",
                     help="Next sheet (Ctrl+PgDn)"):
            _goto(_cur_idx + 1)
    with _st_cols[3]:
        if st.button("\u23ED", key="stnav_last",
                     help="Go to last sheet (Ctrl+End)"):
            _goto(len(_sheet_keys) - 1)

    # Tab buttons
    for i, (key, lbl) in enumerate(SHEETS):
        is_active = key == st.session_state["sheet"]
        with _st_cols[4 + i]:
            if st.button(lbl, key=f"sheet_tab_{key}",
                         type="primary" if is_active else "secondary",
                         help=f"Switch to the {lbl} sheet"):
                if any_dirty():
                    ask_confirm(
                        "Unsaved changes",
                        "There are unsaved edits on this sheet. Switch anyway? "
                        "Your buffer will remain, but you can lose edits if you reload.",
                        lambda k=key: (st.session_state.__setitem__("sheet", k),
                                       status(f"Sheet: {k}")),
                    )
                else:
                    st.session_state["sheet"] = key
                    status(f"Sheet: {key}")
                    st.rerun()

    with _st_cols[-1]:
        st.markdown("&nbsp;", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# STATUS BAR
# ---------------------------------------------------------------------------
mode = st.session_state["mode"]
key_set = bool(get_api_key())
nproj = len(list_projects())
nchecks = 0
if st.session_state["project"]:
    try:
        rdir = resolve_project(st.session_state["project"]) / "00-planning" / "Review Checklists"
        if rdir.exists():
            nchecks = sum(1 for _ in rdir.iterdir())
    except Exception:
        pass
zoom_pct = int(st.session_state.get("zoom", 100))
# Apply the zoom to the sheet workspace via a scoped font-size on the wrap container.
st.markdown(
    f'<style>.st-key-sheet_wrap {{ font-size: {zoom_pct}%; }}</style>',
    unsafe_allow_html=True,
)

with st.container(key="status_bar"):
    # Total word count across the active draft + planning buffers.
    _draft_words = 0
    try:
        _draft_words = len((st.session_state.get("draft_output") or "").split())
    except Exception:
        pass
    _plan_words = 0
    try:
        _plan_words = len((st.session_state.get("plan_content") or "").split())
    except Exception:
        pass
    readout = f"Words: {_plan_words + _draft_words}"

    st.markdown(
        f'<div class="status-bar status-bar-left">'
        f'<span class="mode {mode}" title="Cell mode">{mode.upper()}</span>'
        f'<span class="sep">|</span>'
        f'<span title="Active project">{"Project: " + esc(st.session_state["project"]) if st.session_state["project"] else "No project"}</span>'
        f'<span class="sep">|</span>'
        f'<span title="Language model">LLM: {esc(get_model()) if key_set else "no key"}</span>'
        f'<span class="sep">|</span>'
        f'<span title="Current sheet">Sheet: {esc(sheet_label)}</span>'
        f'<span class="sep">|</span>'
        f'<span title="Projects on disk">Projects: {nproj}</span>'
        f'<span class="sep">|</span>'
        f'<span title="Review checklists">Checklists: {nchecks}</span>'
        f'<span class="sep">|</span>'
        f'<span title="Last status message">{esc(st.session_state.get("last_status", "Ready."))}</span>'
        f'<span class="readout" title="Word count / aggregate readout">{esc(readout)}</span>'
        f'<span class="right">{"UNSAVED *" if any_dirty() else "Saved"}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Right side: zoom slider (the only functional status-bar control)
    zc1, zc2, zc3, zc4 = st.columns([1, 8, 1, 1])
    with zc1:
        if st.button("-", key="btn_zoom_out", help="Zoom out"):
            st.session_state["zoom"] = max(50, zoom_pct - 10)
            st.rerun()
    with zc2:
        new_zoom = st.slider(
            "Zoom", min_value=50, max_value=200, value=zoom_pct, step=10,
            key="zoom_slider", label_visibility="collapsed",
            help="Scale the workspace font size",
        )
        if new_zoom != zoom_pct:
            st.session_state["zoom"] = new_zoom
            st.rerun()
    with zc3:
        if st.button("+", key="btn_zoom_in", help="Zoom in"):
            st.session_state["zoom"] = min(200, zoom_pct + 10)
            st.rerun()
    with zc4:
        st.markdown(
            f'<div class="zoom-readout">{zoom_pct}%</div>',
            unsafe_allow_html=True,
        )
