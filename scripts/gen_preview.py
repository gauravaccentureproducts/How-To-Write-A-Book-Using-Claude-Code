"""
gen_preview.py — Render a small preview PDF (first N chapters) for fast checking.

Delegates all the heavy lifting to gen_full_pdf.py. Just filters the file list.

Usage:
    python gen_preview.py --project "My Book" --author "Your Name" --chapters 3
"""

from __future__ import annotations

import argparse
import sys
import tempfile
import shutil
from pathlib import Path

# Ensure Unicode output works on Windows consoles whose default code page
# cannot encode non-ASCII characters in manuscript file paths.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass

# Import the generator from the sibling script
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_full_pdf import generate, FRONT_MATTER_ORDER, COPYRIGHT_FILE  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Render a short preview PDF.")
    ap.add_argument("--project", required=True)
    ap.add_argument("--author", required=True)
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--manuscript", default="01-manuscript")
    ap.add_argument("--fonts", default="fonts/static")
    ap.add_argument("--chapters", type=int, default=3,
                    help="How many body chapters to include in the preview.")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    ms = Path(args.manuscript)
    if not ms.exists():
        print(f"ERROR: manuscript folder not found: {ms}", file=sys.stderr)
        return 1

    # Copy only the front matter + N chapters into a temp folder, then render.
    all_md = sorted(p for p in ms.glob("*.md") if "_Full_Manuscript" not in p.name)

    include = []
    chapter_count = 0
    for p in all_md:
        if p.name in FRONT_MATTER_ORDER or p.name == COPYRIGHT_FILE:
            include.append(p)
            continue
        if chapter_count < args.chapters:
            include.append(p)
            chapter_count += 1

    with tempfile.TemporaryDirectory(prefix="book_preview_") as tmp:
        tmpdir = Path(tmp)
        for p in include:
            shutil.copy2(p, tmpdir / p.name)

        out_path = Path(args.out) if args.out else ms / f"{args.project.replace(' ', '_')}_Preview.pdf"
        generate(
            project=args.project,
            author=args.author,
            subtitle=args.subtitle,
            manuscript_dir=tmpdir,
            fonts_dir=Path(args.fonts),
            out_path=out_path,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
