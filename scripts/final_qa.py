"""
final_qa.py — Final-pass QA on a rendered book PDF.

Runs three checks:
  1. Widow / orphan detection — single-line first / last lines per page.
  2. Word-spacing analysis    — flags lines with large inter-word gaps.
  3. Page export              — writes one PNG per page for visual QA.

Usage:
    python final_qa.py path/to/Book_Final.pdf
    python final_qa.py path/to/Book_Final.pdf --export-pages 01-manuscript/pages_final
    python final_qa.py path/to/Book_Final.pdf --json
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

# Ensure Unicode output works on Windows consoles whose default code page
# cannot encode non-ASCII text flagged from PDF pages (smart quotes, em-dashes).
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass

try:
    import fitz  # PyMuPDF
except ImportError:
    print("ERROR: PyMuPDF not installed. Run: pip install pymupdf", file=sys.stderr)
    raise SystemExit(1)


# Thresholds
WORD_GAP_PT = 8.0          # avg gap above this on a <=8-word line is suspicious
SHORT_LINE_WORDS = 8       # below this a line is "short"
WORD_GAP_ABS_PT = 12.0     # any single gap above this is a flag


@dataclass
class WidowOrphan:
    page: int
    kind: str   # "widow" (first line of paragraph at page bottom)
                # or "orphan" (last line of paragraph at page top)
    text: str


@dataclass
class SpaceFlag:
    page: int
    line: str
    avg_gap_pt: float
    max_gap_pt: float
    word_count: int


@dataclass
class QAReport:
    pdf: str
    page_count: int = 0
    widows: list[WidowOrphan] = field(default_factory=list)
    orphans: list[WidowOrphan] = field(default_factory=list)
    spacing_flags: list[SpaceFlag] = field(default_factory=list)
    pages_exported: int = 0


# ----------------------------------------------------------------------------
# Checks
# ----------------------------------------------------------------------------
def check_widows_orphans(doc: "fitz.Document", report: QAReport) -> None:
    """Heuristic: on each page, if the top OR bottom line is a single-word or
    very short line relative to the page width, flag it."""
    for page_num, page in enumerate(doc, start=1):
        rect = page.rect
        blocks = page.get_text("blocks")
        if not blocks:
            continue
        blocks = sorted(blocks, key=lambda b: b[1])  # sort by y0
        first_block = blocks[0]
        last_block  = blocks[-1]

        # Orphan — single short line at page top
        first_text = (first_block[4] or "").strip().split("\n")[0]
        if first_text and len(first_text.split()) <= 4:
            report.orphans.append(WidowOrphan(page_num, "orphan", first_text))

        # Widow — single short line at page bottom
        last_text_lines = (last_block[4] or "").strip().split("\n")
        if last_text_lines:
            last_line = last_text_lines[-1]
            if last_line and len(last_line.split()) <= 4:
                report.widows.append(WidowOrphan(page_num, "widow", last_line))


def check_word_spacing(doc: "fitz.Document", report: QAReport) -> None:
    """For every text line, compute inter-word gaps from bounding boxes."""
    for page_num, page in enumerate(doc, start=1):
        data = page.get_text("dict")
        for block in data.get("blocks", []):
            for line in block.get("lines", []):
                spans = line.get("spans", [])
                # Collect word-like pieces by splitting span bboxes.
                pieces: list[tuple[float, float, str]] = []  # (x0, x1, text)
                for span in spans:
                    text = span.get("text", "")
                    bbox = span.get("bbox", None)
                    if not text.strip() or bbox is None:
                        continue
                    x0, _, x1, _ = bbox
                    pieces.append((x0, x1, text))
                if len(pieces) < 3:
                    continue
                gaps = [pieces[i + 1][0] - pieces[i][1] for i in range(len(pieces) - 1)]
                gaps = [g for g in gaps if g > 0]
                if not gaps:
                    continue
                avg_gap = sum(gaps) / len(gaps)
                max_gap = max(gaps)
                words = sum(len(p[2].split()) for p in pieces)
                full_text = " ".join(p[2] for p in pieces).strip()
                if words <= SHORT_LINE_WORDS and avg_gap > WORD_GAP_PT:
                    report.spacing_flags.append(SpaceFlag(
                        page=page_num, line=full_text,
                        avg_gap_pt=round(avg_gap, 1),
                        max_gap_pt=round(max_gap, 1),
                        word_count=words,
                    ))
                elif max_gap > WORD_GAP_ABS_PT:
                    report.spacing_flags.append(SpaceFlag(
                        page=page_num, line=full_text,
                        avg_gap_pt=round(avg_gap, 1),
                        max_gap_pt=round(max_gap, 1),
                        word_count=words,
                    ))


def export_pages(doc: "fitz.Document", dest: Path, dpi: int, report: QAReport) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)
    for i, page in enumerate(doc, start=1):
        pix = page.get_pixmap(matrix=mat, alpha=False)
        out = dest / f"page_{i:04d}.png"
        pix.save(str(out))
        report.pages_exported += 1


# ----------------------------------------------------------------------------
# Reporting
# ----------------------------------------------------------------------------
def print_report(r: QAReport) -> None:
    print("=" * 70)
    print("FINAL QA REPORT")
    print("=" * 70)
    print(f"PDF:          {r.pdf}")
    print(f"Pages:        {r.page_count}")
    print(f"Widows:       {len(r.widows)}")
    print(f"Orphans:      {len(r.orphans)}")
    print(f"Spacing flags:{len(r.spacing_flags)}")
    print(f"Pages exported: {r.pages_exported}")
    print()

    if r.widows:
        print("Widows (single short last line of page):")
        for w in r.widows[:30]:
            print(f"  p.{w.page:<4} \"{w.text}\"")
        if len(r.widows) > 30:
            print(f"  ... and {len(r.widows) - 30} more")
        print()
    if r.orphans:
        print("Orphans (single short first line of page):")
        for o in r.orphans[:30]:
            print(f"  p.{o.page:<4} \"{o.text}\"")
        if len(r.orphans) > 30:
            print(f"  ... and {len(r.orphans) - 30} more")
        print()
    if r.spacing_flags:
        print("Spacing flags (loose lines):")
        for s in r.spacing_flags[:30]:
            print(f"  p.{s.page:<4} avg={s.avg_gap_pt}pt max={s.max_gap_pt}pt "
                  f"words={s.word_count}  \"{s.line[:60]}\"")
        if len(r.spacing_flags) > 30:
            print(f"  ... and {len(r.spacing_flags) - 30} more")
    print()
    print("=" * 70)


def to_json(r: QAReport) -> str:
    return json.dumps({
        "pdf": r.pdf,
        "page_count": r.page_count,
        "widows": [vars(w) for w in r.widows],
        "orphans": [vars(o) for o in r.orphans],
        "spacing_flags": [vars(s) for s in r.spacing_flags],
        "pages_exported": r.pages_exported,
    }, indent=2, ensure_ascii=False)


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(description="Run final QA on a book PDF.")
    ap.add_argument("pdf", help="Path to the rendered book PDF.")
    ap.add_argument("--export-pages", default=None,
                    help="Optional folder to export one PNG per page into.")
    ap.add_argument("--dpi", type=int, default=200,
                    help="DPI for page export (default 200).")
    ap.add_argument("--json", action="store_true",
                    help="Emit JSON instead of human-readable report.")
    args = ap.parse_args()

    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        print(f"ERROR: PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    doc = fitz.open(pdf_path)
    report = QAReport(pdf=str(pdf_path), page_count=doc.page_count)

    check_widows_orphans(doc, report)
    check_word_spacing(doc, report)
    if args.export_pages:
        export_pages(doc, Path(args.export_pages), args.dpi, report)

    if args.json:
        print(to_json(report))
    else:
        print_report(report)

    # Non-zero exit if there are flags so CI can block on them
    if report.widows or report.orphans or report.spacing_flags:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
