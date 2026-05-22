"""
create_review_checklist.py — Generate the 19 review checklist files for a project.

Usage:
    python create_review_checklist.py <project_name> [--dest <folder>]
                                      [--source "<path to master checklists>"]

What it does:
  1. Creates 19 review checklist files in <dest>.
  2. If --source points to the master "Review Checklists" folder shipped with
     this manual, copies each file and substitutes:
        {{BOOK_TITLE}}   -> <project_name>
        {{DATE}}         -> today's ISO date
  3. If no source is provided, falls back to generating minimal stub files
     with role, scope, and severity rubric so they can be filled in by Claude.

The 19 checklists (by number and title):
  01 Design Review
  02 Content Editorial Review
  03 Copy Edit / Proofreading
  04 Style Guide Compliance
  05 Plagiarism / Originality
  06 Legal / Compliance
  07 KDP Metadata Submission
  08 Cover Design
  09 Sensitivity / Beta Reader
  10 Market Readiness
  11 Line Edit Review
  12 Reader Engagement and Pacing
  13 Target Reader Review
  14 Ebook / Digital Format
  15 Author Intent Review
  16 Accessibility Review
  17 Fact-Check / Source Verification
  18 Physical Proof Copy Review
  19 Outline Review
"""

from __future__ import annotations

import argparse
import datetime as dt
import shutil
import sys
from pathlib import Path

# Ensure Unicode output works on Windows consoles whose default code page
# cannot encode non-ASCII characters in project names or checklist content.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass

CHECKLISTS: list[tuple[int, str]] = [
    (1,  "Design Review"),
    (2,  "Content Editorial Review"),
    (3,  "Copy Edit Proofreading"),
    (4,  "Style Guide Compliance"),
    (5,  "Plagiarism Originality"),
    (6,  "Legal Compliance"),
    (7,  "KDP Metadata Submission"),
    (8,  "Cover Design"),
    (9,  "Sensitivity Beta Reader"),
    (10, "Market Readiness"),
    (11, "Line Edit Review"),
    (12, "Reader Engagement Pacing"),
    (13, "Target Reader Review"),
    (14, "Ebook Digital Format"),
    (15, "Author Intent Review"),
    (16, "Accessibility Review"),
    (17, "Fact Check Source Verification"),
    (18, "Physical Proof Copy Review"),
    (19, "Outline Review"),
]


def stub_text(num: int, title: str, book_title: str) -> str:
    return f"""{title.upper()} — CHECKLIST {num:02d}

Book: {book_title}
Generated: {dt.date.today().isoformat()}

ROLE
You are a senior specialist conducting the "{title}" review pass of the
manuscript for "{book_title}". Be rigorous. Flag every issue.

SCOPE
- In scope: {title.lower()} considerations across the full manuscript.
- Out of scope: items belonging to other numbered checklists.

SEVERITY RUBRIC
- CRITICAL: blocks publication. Must be fixed before release.
- HIGH:     material quality issue. Fix before release if at all possible.
- MEDIUM:   polish. Fix if time permits.
- LOW:      nice-to-have.

OUTPUT FORMAT
For every issue found, report:
  - Location (file + section or page)
  - Issue (one sentence)
  - Severity (CRITICAL / HIGH / MEDIUM / LOW)
  - Suggested fix (one sentence)

SECTIONS TO CHECK
_Expand this section with the specific sub-checks for "{title}"._
1. ...
2. ...
3. ...

FINAL SUMMARY
- Total Critical: ___
- Total High:     ___
- Total Medium:   ___
- Total Low:      ___
- Recommendation: PASS / FAIL / CONDITIONAL PASS
"""


def filename_for(num: int, title: str) -> str:
    return f"{num:02d} - {title}.txt"


def copy_with_substitutions(src: Path, dest: Path, book_title: str) -> None:
    text = src.read_text(encoding="utf-8", errors="replace")
    text = text.replace("{{BOOK_TITLE}}", book_title)
    text = text.replace("{{DATE}}", dt.date.today().isoformat())
    dest.write_text(text, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate 19 review checklist files.")
    ap.add_argument("project_name", help="Used in {{BOOK_TITLE}} substitution.")
    ap.add_argument("--dest", default="00-planning/Review Checklists",
                    help="Destination folder (default: 00-planning/Review Checklists).")
    ap.add_argument("--source", default=None,
                    help="Optional source folder containing master checklist .txt files.")
    ap.add_argument("--overwrite", action="store_true",
                    help="Overwrite existing files in destination.")
    args = ap.parse_args()

    dest = Path(args.dest)
    dest.mkdir(parents=True, exist_ok=True)
    src = Path(args.source) if args.source else None

    written = 0
    for num, title in CHECKLISTS:
        fname = filename_for(num, title)
        out = dest / fname
        if out.exists() and not args.overwrite:
            print(f"  skip (exists): {out}")
            continue

        if src and src.exists():
            src_file = src / fname
            if src_file.exists():
                copy_with_substitutions(src_file, out, args.project_name)
                print(f"  copied+substituted: {out}")
                written += 1
                continue
            print(f"  (source missing, stubbing) {fname}")

        out.write_text(stub_text(num, title, args.project_name), encoding="utf-8")
        print(f"  stubbed: {out}")
        written += 1

    print(f"\nDone. {written} checklist files written to {dest}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
