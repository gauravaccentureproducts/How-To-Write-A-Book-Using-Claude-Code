"""
create_tasklist.py — Build the Excel task tracker for a book project.

Usage:
    python create_tasklist.py <project_name> [--out <path>]

Creates:
    <project_name>_Tasks.xlsx  with columns:
        #, Phase, Wave, Task, Details, Status, Date, Notes
    and pre-seeded tasks covering Waves 1 - 7.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

# Ensure Unicode output works on Windows consoles whose default code page
# cannot encode non-ASCII characters in task or project names.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
except ImportError:
    print("ERROR: openpyxl not installed. Run: pip install openpyxl", file=sys.stderr)
    raise SystemExit(1)


HEADERS = ["#", "Phase", "Wave", "Task", "Details", "Status", "Date", "Notes"]

# (Phase, Wave, Task, Details)
SEED_TASKS: list[tuple[str, str, str, str]] = [
    # Wave 1 — Clarify
    ("Planning", "1 - Clarify", "Run clarifying interview",
     "Use Step 3.5 prompt. Save author-interview.md."),
    ("Planning", "1 - Clarify", "Draft thesis.md", "One page. Four sections."),
    ("Planning", "1 - Clarify", "Draft audience.md", "Specific reader profile."),
    ("Planning", "1 - Clarify", "Draft style-guide.md", "All 11 sections."),

    # Wave 2 — Architect
    ("Planning", "2 - Architect", "Draft outline.md",
     "v1. Expect 3 - 5 iterations."),
    ("Planning", "2 - Architect", "Draft chapter-structures.md",
     "Beat-by-beat per chapter."),
    ("Planning", "2 - Architect", "Draft author-stories.md",
     "Inventory personal stories."),

    # Wave 3 — Draft
    ("Writing",  "3 - Draft", "Draft Chapter 1",
     "Then scan. Then stop. No Chapter 2 until clean."),
    ("Writing",  "3 - Draft", "Draft remaining chapters",
     "One per session. Scan each."),

    # Wave 4 — Review
    ("Review",   "4 - Review", "Generate 19 review checklists",
     "Run scripts/create_review_checklist.py."),
    ("Review",   "4 - Review", "Run all 19 checklists in parallel",
     "Use Claude Code background agents."),
    ("Review",   "4 - Review", "Consolidate findings",
     "Single review-results.md. Sort by severity."),

    # Wave 5 — Fix
    ("Review",   "5 - Fix", "Fix all Critical findings", ""),
    ("Review",   "5 - Fix", "Fix all High findings", ""),
    ("Review",   "5 - Fix", "Re-run affected checklists", "Confirm zero Critical/High."),

    # Wave 6 — Render
    ("Design",   "6 - Render", "Select fonts, install TTFs", ""),
    ("Design",   "6 - Render", "Render preview PDF", "First three chapters."),
    ("Design",   "6 - Render", "Render full PDF", ""),
    ("Design",   "6 - Render", "Visual QA every page", "Export PNGs and inspect."),
    ("Design",   "6 - Render", "Finalise title + propagate",
     "Search globally and update all files."),
    ("KDP",      "6 - Render", "Prepare KDP metadata package",
     "Keywords, categories, description, pricing."),

    # Wave 7 — Launch
    ("Launch",   "7 - Launch", "Submit to KDP", ""),
    ("Launch",   "7 - Launch", "Order physical proof copy", ""),
    ("Launch",   "7 - Launch", "Request first 5 reviews", "Within 72 hours."),
    ("Launch",   "7 - Launch", "Set up platform",
     "Pick one: site, newsletter, or social."),
    ("Launch",   "7 - Launch", "Open project folder for Book 2",
     "Before Book 1 is a month old."),
]


def build_workbook(project_name: str) -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.title = "Tasks"

    # Header row
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="1F4E79")
    for col_idx, h in enumerate(HEADERS, start=1):
        cell = ws.cell(row=1, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    # Seed rows
    for i, (phase, wave, task, details) in enumerate(SEED_TASKS, start=1):
        ws.cell(row=i + 1, column=1, value=i)
        ws.cell(row=i + 1, column=2, value=phase)
        ws.cell(row=i + 1, column=3, value=wave)
        ws.cell(row=i + 1, column=4, value=task)
        ws.cell(row=i + 1, column=5, value=details)
        ws.cell(row=i + 1, column=6, value="Not started")
        ws.cell(row=i + 1, column=7, value="")
        ws.cell(row=i + 1, column=8, value="")

    # Column widths
    widths = [5, 12, 14, 34, 52, 14, 12, 40]
    for idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w

    # Freeze the header row
    ws.freeze_panes = "A2"

    # Metadata sheet
    meta = wb.create_sheet("Meta")
    meta["A1"] = "Project"
    meta["B1"] = project_name
    meta["A2"] = "Created"
    meta["B2"] = dt.date.today().isoformat()
    meta["A3"] = "Method"
    meta["B3"] = "The Waves Method"
    return wb


def main() -> int:
    ap = argparse.ArgumentParser(description="Create the book Tasks.xlsx file.")
    ap.add_argument("project_name", help="Name of the book project.")
    ap.add_argument("--out", default=None,
                    help="Output path. Defaults to <project_name>_Tasks.xlsx in CWD.")
    args = ap.parse_args()

    out_path = Path(args.out) if args.out else Path(f"{args.project_name}_Tasks.xlsx")
    wb = build_workbook(args.project_name)
    wb.save(out_path)
    print(f"Wrote {out_path} with {len(SEED_TASKS)} seeded tasks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
