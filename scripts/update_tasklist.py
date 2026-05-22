"""
update_tasklist.py — Update status, date, or notes on a task in the tracker.

Usage examples:
    python update_tasklist.py MyBook_Tasks.xlsx --task 3 --status "Done"
    python update_tasklist.py MyBook_Tasks.xlsx --task 3 --status "In progress" --notes "Style guide v2"
    python update_tasklist.py MyBook_Tasks.xlsx --list
    python update_tasklist.py MyBook_Tasks.xlsx --summary

Notes:
  - Task is matched on the "#" column (row number after the header).
  - When --status is supplied, --date defaults to today's ISO date unless --no-date is passed.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

# Ensure Unicode output works on Windows consoles whose default code page
# cannot encode non-ASCII characters in task text.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass

try:
    from openpyxl import load_workbook
except ImportError:
    print("ERROR: openpyxl not installed. Run: pip install openpyxl", file=sys.stderr)
    raise SystemExit(1)


HEADERS = ["#", "Phase", "Wave", "Task", "Details", "Status", "Date", "Notes"]
STATUS_VALUES = {"Not started", "In progress", "Blocked", "Done"}


def load_sheet(path: Path):
    wb = load_workbook(path)
    if "Tasks" not in wb.sheetnames:
        raise SystemExit(f"ERROR: {path} has no 'Tasks' sheet.")
    return wb, wb["Tasks"]


def list_tasks(ws) -> None:
    print(f"{'#':>3}  {'Wave':<14}  {'Status':<12}  Task")
    print("-" * 88)
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        num, _phase, wave, task, _details, status, _date, _notes = row[:8]
        print(f"{num:>3}  {str(wave or ''):<14}  {str(status or ''):<12}  {task or ''}")


def summary(ws) -> None:
    counts: dict[str, int] = {}
    wave_counts: dict[str, dict[str, int]] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        wave   = (row[2] or "").strip()
        status = (row[5] or "Not started").strip()
        counts[status] = counts.get(status, 0) + 1
        wave_counts.setdefault(wave, {})[status] = wave_counts.setdefault(wave, {}).get(status, 0) + 1

    total = sum(counts.values())
    print(f"Total tasks: {total}")
    for s in ["Done", "In progress", "Blocked", "Not started"]:
        print(f"  {s:<12}: {counts.get(s, 0)}")
    print()
    print("By wave:")
    for wave in sorted(wave_counts):
        row = wave_counts[wave]
        done = row.get("Done", 0)
        tot  = sum(row.values())
        pct  = (100 * done / tot) if tot else 0
        print(f"  {wave:<14}  {done}/{tot}  ({pct:.0f}% done)")


def update_task(ws, task_num: int, *,
                status: str | None,
                date: str | None,
                notes: str | None) -> None:
    target_row = None
    for r, row in enumerate(ws.iter_rows(min_row=2, values_only=False), start=2):
        if row[0].value == task_num:
            target_row = r
            break
    if target_row is None:
        raise SystemExit(f"ERROR: task #{task_num} not found.")

    if status is not None:
        if status not in STATUS_VALUES:
            print(f"WARNING: status '{status}' is not one of {sorted(STATUS_VALUES)}")
        ws.cell(row=target_row, column=6, value=status)
    if date is not None:
        ws.cell(row=target_row, column=7, value=date)
    if notes is not None:
        ws.cell(row=target_row, column=8, value=notes)


def main() -> int:
    ap = argparse.ArgumentParser(description="Update the book Tasks.xlsx file.")
    ap.add_argument("path", help="Path to the Tasks.xlsx file.")
    ap.add_argument("--task", type=int, help="Task # to update.")
    ap.add_argument("--status", help=f"New status. One of: {sorted(STATUS_VALUES)}")
    ap.add_argument("--date", help="Date string (defaults to today when --status is set).")
    ap.add_argument("--no-date", action="store_true",
                    help="Do not auto-fill today's date.")
    ap.add_argument("--notes", help="Notes field.")
    ap.add_argument("--list", action="store_true", help="List all tasks.")
    ap.add_argument("--summary", action="store_true", help="Show wave-level progress summary.")
    args = ap.parse_args()

    path = Path(args.path)
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 1

    wb, ws = load_sheet(path)

    if args.list:
        list_tasks(ws)
        return 0
    if args.summary:
        summary(ws)
        return 0

    if args.task is None:
        ap.error("--task is required unless --list or --summary is used.")

    date_val: str | None = args.date
    if args.status and date_val is None and not args.no_date:
        date_val = dt.date.today().isoformat()

    update_task(ws, args.task, status=args.status, date=date_val, notes=args.notes)
    wb.save(path)
    print(f"Updated task #{args.task} in {path}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
