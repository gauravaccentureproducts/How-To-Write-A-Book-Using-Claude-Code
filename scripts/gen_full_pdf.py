"""
gen_full_pdf.py — Render a full book PDF from the manuscript folder.

Uses reportlab for typesetting and (optionally) PyMuPDF for post-processing
(bookmarks and page-image export for visual QA).

Usage:
    python gen_full_pdf.py --project "My Book" --author "Your Name"
    python gen_full_pdf.py --project "My Book" --author "Your Name" \\
        --manuscript 01-manuscript --out "01-manuscript/My_Book_Final.pdf"

Design choices (conservative defaults — override via flags):
    - 6x9 trim
    - EB Garamond for body if TTFs are present in fonts/static/
    - Helvetica as fallback
    - Cream background is NOT applied (KDP handles paper colour)
    - Copyright page placed at END of book per KDP Look-Inside guidance

Inputs:
    <manuscript>/00-preface.md, 00a-dedication.md, 00b-epigraph.md,
                 01-introduction.md, 02-chXX.md ... 15-chNN.md,
                 16-app-*.md, 23-glossary.md, 24-discussion-guide.md,
                 00d-copyright.md

Front matter order: Half-title, Title, Dedication, Epigraph, TOC, Preface, Intro
Body matter:        Chapters, Appendices, Glossary, Discussion Guide
Back matter:        Copyright (at end)

NOTE: Rendering is intentionally simple. For advanced typography (hyphenation,
drop caps, elaborate chapter openers, scene break glyphs) extend the build in
Phase 8 of the main manual.

If you instead prefer to typeset in Microsoft Word and export PDF via Word COM
(win32com.client), the pagination and TOC refresh must be done in a specific
order or page numbers in the TOC will lag the body by one pass:

    doc.Repaginate()
    doc.Fields.Update()
    for toc in doc.TablesOfContents:
        toc.Update()
    doc.Repaginate()          # again after TOC insertion shifts page numbers
    for toc in doc.TablesOfContents:
        toc.Update()          # final TOC refresh with correct numbers
    doc.UpdatePageNumbers()   # header/footer STYLEREF refresh

Skipping any of those steps produces a PDF where the TOC points at wrong pages
or where running headers pick up the previous chapter title. This sequence was
validated during the CALM Investing build; see CALM project memory for context.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Ensure Unicode output works on Windows consoles whose default code page
# cannot encode non-ASCII characters in manuscript file paths or titles.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass

try:
    from reportlab.lib.pagesizes import inch
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch as UNIT_INCH
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (
        BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
        PageBreak, NextPageTemplate, Table as PdfTable, TableStyle
    )
    from reportlab.platypus.flowables import HRFlowable
    from reportlab.lib import colors
except ImportError:
    print("ERROR: reportlab not installed. Run: pip install reportlab", file=sys.stderr)
    raise SystemExit(1)


# ----------------------------------------------------------------------------
# Page / layout constants (6x9 trade paperback)
# ----------------------------------------------------------------------------
TRIM_WIDTH  = 6.0 * UNIT_INCH
TRIM_HEIGHT = 9.0 * UNIT_INCH

MARGIN_GUTTER  = 0.75 * UNIT_INCH   # inside (binding) margin
MARGIN_OUTSIDE = 0.5  * UNIT_INCH
MARGIN_TOP     = 0.75 * UNIT_INCH
MARGIN_BOTTOM  = 0.75 * UNIT_INCH


# ----------------------------------------------------------------------------
# Font registration
# ----------------------------------------------------------------------------
def register_fonts(fonts_dir: Path) -> tuple[str, str, str, str]:
    """Return (body, body_italic, body_bold, heading) font names."""
    body, italic, bold, heading = "Times-Roman", "Times-Italic", "Times-Bold", "Helvetica-Bold"

    if not fonts_dir.exists():
        return body, italic, bold, heading

    candidates = {
        "EBGaramond-Regular.ttf":     "EBGaramond",
        "EBGaramond-Italic.ttf":      "EBGaramond-Italic",
        "EBGaramond-SemiBold.ttf":    "EBGaramond-Bold",
    }
    any_found = False
    for fname, name in candidates.items():
        p = fonts_dir / fname
        if p.exists():
            try:
                pdfmetrics.registerFont(TTFont(name, str(p)))
                any_found = True
            except Exception as exc:
                print(f"  font register failed: {p} ({exc})", file=sys.stderr)

    if any_found:
        body    = "EBGaramond"
        italic  = "EBGaramond-Italic" if (fonts_dir / "EBGaramond-Italic.ttf").exists() else body
        bold    = "EBGaramond-Bold"   if (fonts_dir / "EBGaramond-SemiBold.ttf").exists() else body

    # Optional Calibri heading
    calibri_paths = [
        fonts_dir / "Calibri-Bold.ttf",
        Path("C:/Windows/Fonts/calibrib.ttf"),
    ]
    for cp in calibri_paths:
        if cp.exists():
            try:
                pdfmetrics.registerFont(TTFont("Calibri-Bold", str(cp)))
                heading = "Calibri-Bold"
                break
            except Exception:
                pass

    return body, italic, bold, heading


# ----------------------------------------------------------------------------
# Styles
# ----------------------------------------------------------------------------
def build_styles(body: str, italic: str, bold: str, heading: str) -> dict[str, ParagraphStyle]:
    styles = getSampleStyleSheet()
    return {
        # allowWidows=0, allowOrphans=0 forbid single-line widows/orphans at
        # page breaks — reportlab keeps >=2 lines together rather than
        # stranding one (ported from JOMO 2026-04-20 layout pass).
        "Body": ParagraphStyle(
            "Body", parent=styles["Normal"],
            fontName=body, fontSize=11, leading=15,
            firstLineIndent=14, alignment=TA_JUSTIFY, spaceAfter=0,
            allowWidows=0, allowOrphans=0,
        ),
        "BodyNoIndent": ParagraphStyle(
            "BodyNoIndent", parent=styles["Normal"],
            fontName=body, fontSize=11, leading=15,
            alignment=TA_JUSTIFY, spaceAfter=0,
            allowWidows=0, allowOrphans=0,
        ),
        "ChapterTitle": ParagraphStyle(
            "ChapterTitle", parent=styles["Heading1"],
            fontName=heading, fontSize=26, leading=30,
            alignment=TA_CENTER, spaceBefore=0, spaceAfter=24,
        ),
        # keepWithNext=True prevents the section heading from stranding at
        # page bottom when its body continues on the next page.
        "SectionHeading": ParagraphStyle(
            "SectionHeading", parent=styles["Heading2"],
            fontName=heading, fontSize=14, leading=18,
            alignment=TA_JUSTIFY, spaceBefore=18, spaceAfter=6,
            keepWithNext=True,
        ),
        "TitlePage": ParagraphStyle(
            "TitlePage", parent=styles["Title"],
            fontName=heading, fontSize=36, leading=44,
            alignment=TA_CENTER, spaceAfter=24,
        ),
        "Subtitle": ParagraphStyle(
            "Subtitle", parent=styles["Title"],
            fontName=italic, fontSize=16, leading=20,
            alignment=TA_CENTER, spaceAfter=48,
        ),
        "Author": ParagraphStyle(
            "Author", parent=styles["Normal"],
            fontName=body, fontSize=14, leading=20,
            alignment=TA_CENTER,
        ),
        "Epigraph": ParagraphStyle(
            "Epigraph", parent=styles["Normal"],
            fontName=italic, fontSize=11, leading=16,
            alignment=TA_CENTER,
        ),
        "TOCEntry": ParagraphStyle(
            "TOCEntry", parent=styles["Normal"],
            fontName=body, fontSize=11, leading=18,
        ),
        "Copyright": ParagraphStyle(
            "Copyright", parent=styles["Normal"],
            fontName=body, fontSize=9, leading=13, alignment=TA_JUSTIFY,
        ),
        "TableCell": ParagraphStyle(
            "TableCell", parent=styles["Normal"],
            fontName=body, fontSize=9.5, leading=12.5, alignment=TA_JUSTIFY,
            spaceAfter=0,
        ),
        "TableHeader": ParagraphStyle(
            "TableHeader", parent=styles["Normal"],
            fontName=bold, fontSize=9.5, leading=12.5, alignment=TA_JUSTIFY,
            spaceAfter=0,
        ),
    }


# ----------------------------------------------------------------------------
# Markdown -> Paragraph converter (very lightweight)
# ----------------------------------------------------------------------------
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)")
BULLET_RE  = re.compile(r"^\s*[-*+]\s+(.*)")
BLOCKQUOTE_RE = re.compile(r"^>\s?(.*)")


def md_inline_to_html(text: str) -> str:
    # Escape angle brackets first
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    # Protect inline-code segments from bold/italic processing so identifiers
    # like `run_scan.py` are not chopped up by the underscore-italic rule.
    codes: list[str] = []

    def _protect(m: "re.Match[str]") -> str:
        codes.append(m.group(1))
        return f"\x00C{len(codes) - 1}\x00"

    text = re.sub(r"`([^`]+)`", _protect, text)

    # Bold **x**
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    # Italic *x*
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)\*(?!\*)", r"<i>\1</i>", text)
    # Italic _x_ — require word boundaries on both sides, otherwise
    # file names like run_scan.py would be mis-parsed as italic spans.
    text = re.sub(
        r"(?<![A-Za-z0-9_])_(?!_)([^_]+?)_(?![A-Za-z0-9_])",
        r"<i>\1</i>",
        text,
    )

    # Restore protected inline code
    def _restore(m: "re.Match[str]") -> str:
        return f'<font face="Courier">{codes[int(m.group(1))]}</font>'

    text = re.sub(r"\x00C(\d+)\x00", _restore, text)
    return text


HRULE_RE = re.compile(r"^\s*-{3,}\s*$")
PIPE_DIVIDER_RE = re.compile(r"^\|[\s:\-\|]+\|$")


def _split_pipe_row(row: str) -> list[str]:
    r = row.strip()
    if r.startswith("|"):
        r = r[1:]
    if r.endswith("|"):
        r = r[:-1]
    return [c.strip() for c in r.split("|")]


def markdown_to_flowables(md: str, styles: dict[str, ParagraphStyle]) -> list:
    flow: list = []
    lines = md.splitlines()
    paragraph_buf: list[str] = []
    in_code = False

    def flush_para(style_key: str = "Body") -> None:
        if not paragraph_buf:
            return
        text = " ".join(paragraph_buf).strip()
        if text:
            flow.append(Paragraph(md_inline_to_html(text), styles[style_key]))
            flow.append(Spacer(1, 4))
        paragraph_buf.clear()

    first_paragraph_after_heading = False

    # Available content width for tables (frame width)
    content_width = TRIM_WIDTH - MARGIN_GUTTER - MARGIN_OUTSIDE

    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip("\n")
        if line.startswith("```"):
            flush_para()
            in_code = not in_code
            i += 1
            continue
        if in_code:
            flow.append(Paragraph(
                f"<font face=\"Courier\">{md_inline_to_html(line)}</font>",
                styles["BodyNoIndent"],
            ))
            i += 1
            continue
        if not line.strip():
            flush_para("BodyNoIndent" if first_paragraph_after_heading else "Body")
            first_paragraph_after_heading = False
            i += 1
            continue

        stripped = line.strip()

        # Horizontal rule (scene break)
        if HRULE_RE.match(line):
            flush_para()
            flow.append(Spacer(1, 8))
            flow.append(Paragraph("* * *", styles["Epigraph"]))
            flow.append(Spacer(1, 8))
            first_paragraph_after_heading = False
            i += 1
            continue

        # Pipe table: header row + divider row + body rows
        if (stripped.startswith("|") and stripped.endswith("|")
                and i + 1 < len(lines)
                and PIPE_DIVIDER_RE.match(lines[i + 1].strip())):
            flush_para()
            header_cells = _split_pipe_row(stripped)
            ncols = len(header_cells)
            body_rows: list[list[str]] = []
            j = i + 2
            while j < len(lines):
                nxt = lines[j].strip()
                if not (nxt.startswith("|") and nxt.endswith("|")):
                    break
                row = _split_pipe_row(nxt)
                if len(row) < ncols:
                    row += [""] * (ncols - len(row))
                elif len(row) > ncols:
                    row = row[:ncols]
                body_rows.append(row)
                j += 1

            data: list[list] = [
                [Paragraph(md_inline_to_html(c), styles["TableHeader"]) for c in header_cells]
            ]
            for row in body_rows:
                data.append([Paragraph(md_inline_to_html(c), styles["TableCell"]) for c in row])

            col_w = content_width / ncols if ncols else content_width
            tbl = PdfTable(data, colWidths=[col_w] * ncols, repeatRows=1)
            tbl.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.black),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ]))
            flow.append(tbl)
            flow.append(Spacer(1, 8))
            i = j
            continue

        m = HEADING_RE.match(line)
        if m:
            flush_para()
            level = len(m.group(1))
            text  = m.group(2).strip()
            if level == 1:
                flow.append(PageBreak())
                flow.append(Spacer(1, 2.2 * UNIT_INCH))
                flow.append(Paragraph(md_inline_to_html(text), styles["ChapterTitle"]))
            else:
                flow.append(Paragraph(md_inline_to_html(text), styles["SectionHeading"]))
            first_paragraph_after_heading = True
            i += 1
            continue

        b = BULLET_RE.match(line)
        if b:
            flush_para()
            flow.append(Paragraph("• " + md_inline_to_html(b.group(1)),
                                  styles["BodyNoIndent"]))
            i += 1
            continue

        q = BLOCKQUOTE_RE.match(line)
        if q:
            flush_para()
            flow.append(Paragraph("<i>" + md_inline_to_html(q.group(1)) + "</i>",
                                  styles["BodyNoIndent"]))
            i += 1
            continue

        paragraph_buf.append(line.strip())
        i += 1

    flush_para()
    return flow


# ----------------------------------------------------------------------------
# Page template with headers/footers
# ----------------------------------------------------------------------------
class BookDocTemplate(BaseDocTemplate):
    def __init__(self, filename, book_title: str, author: str, **kwargs):
        super().__init__(
            filename,
            pagesize=(TRIM_WIDTH, TRIM_HEIGHT),
            leftMargin=MARGIN_GUTTER,
            rightMargin=MARGIN_OUTSIDE,
            topMargin=MARGIN_TOP,
            bottomMargin=MARGIN_BOTTOM,
            title=book_title,
            author=author,
            **kwargs,
        )
        self.book_title = book_title
        self.author = author

        frame_body = Frame(
            MARGIN_GUTTER, MARGIN_BOTTOM,
            TRIM_WIDTH - MARGIN_GUTTER - MARGIN_OUTSIDE,
            TRIM_HEIGHT - MARGIN_TOP - MARGIN_BOTTOM,
            id="body",
        )
        frame_plain = Frame(
            MARGIN_GUTTER, MARGIN_BOTTOM,
            TRIM_WIDTH - MARGIN_GUTTER - MARGIN_OUTSIDE,
            TRIM_HEIGHT - MARGIN_TOP - MARGIN_BOTTOM,
            id="plain",
        )
        self.addPageTemplates([
            PageTemplate(id="Body", frames=[frame_body], onPage=self._draw_header_footer),
            PageTemplate(id="Plain", frames=[frame_plain]),
        ])

    def _draw_header_footer(self, canv, doc) -> None:
        canv.saveState()
        canv.setFont("Helvetica", 9)
        # Page numbers aligned to the outer margin, following trade-book
        # convention (ported from JOMO 2026-04-20 layout pass).
        # Verso (even) = outer-left, recto (odd) = outer-right.
        y_pn = 0.4 * UNIT_INCH
        if doc.page % 2 == 0:  # verso: outer-left
            canv.drawString(MARGIN_GUTTER, y_pn, f"{doc.page}")
        else:  # recto: outer-right
            canv.drawRightString(
                TRIM_WIDTH - MARGIN_OUTSIDE, y_pn, f"{doc.page}"
            )
        # Header: book title on verso (even), author on recto (odd)
        if doc.page % 2 == 0:
            canv.drawString(MARGIN_GUTTER, TRIM_HEIGHT - 0.4 * UNIT_INCH, self.book_title)
        else:
            tw = canv.stringWidth(self.author, "Helvetica", 9)
            canv.drawString(
                TRIM_WIDTH - MARGIN_OUTSIDE - tw,
                TRIM_HEIGHT - 0.4 * UNIT_INCH,
                self.author,
            )
        canv.restoreState()


# ----------------------------------------------------------------------------
# Manuscript assembly
# ----------------------------------------------------------------------------
FRONT_MATTER_ORDER = ["00a-dedication.md", "00b-epigraph.md", "00-preface.md", "01-introduction.md"]
BACK_MATTER_ORDER_PREFIXES = ("16-", "17-", "18-", "19-", "20-", "21-", "22-", "23-", "24-")
COPYRIGHT_FILE = "00d-copyright.md"


def collect_files(manuscript_dir: Path) -> tuple[list[Path], list[Path], Path | None]:
    """Return (front_files, body_files, copyright_file_or_none)."""
    all_md = sorted(p for p in manuscript_dir.glob("*.md")
                    if "_Full_Manuscript" not in p.name)

    front: list[Path] = []
    back_and_body: list[Path] = []
    copyright_file: Path | None = None

    for p in all_md:
        if p.name == COPYRIGHT_FILE:
            copyright_file = p
        elif p.name in FRONT_MATTER_ORDER:
            front.append(p)
        else:
            back_and_body.append(p)

    # Sort front matter per FRONT_MATTER_ORDER
    front.sort(key=lambda p: FRONT_MATTER_ORDER.index(p.name))
    # body (numeric prefix ordering already from sorted)
    return front, back_and_body, copyright_file


def build_title_page(styles, title, subtitle, author) -> list:
    items = [
        Spacer(1, 2.2 * UNIT_INCH),
        Paragraph(title, styles["TitlePage"]),
    ]
    if subtitle:
        items.append(Paragraph(subtitle, styles["Subtitle"]))
    items.append(Spacer(1, 1.5 * UNIT_INCH))
    items.append(Paragraph(author, styles["Author"]))
    items.append(PageBreak())
    return items


def build_toc(styles, files: list[Path]) -> list:
    items = [
        Spacer(1, 1.5 * UNIT_INCH),
        Paragraph("Contents", styles["ChapterTitle"]),
    ]
    for p in files:
        # Use the first heading in the file as the TOC label, else filename
        label = _first_heading(p) or p.stem.replace("-", " ").title()
        items.append(Paragraph(label, styles["TOCEntry"]))
    items.append(PageBreak())
    return items


def _first_heading(p: Path) -> str | None:
    try:
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("#"):
                return line.lstrip("#").strip()
    except Exception:
        return None
    return None


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def generate(project: str, author: str, subtitle: str,
             manuscript_dir: Path, fonts_dir: Path, out_path: Path) -> None:
    body, italic, bold, heading = register_fonts(fonts_dir)
    styles = build_styles(body, italic, bold, heading)

    front, body_files, copyright_file = collect_files(manuscript_dir)

    # Assemble flowables
    flow: list = []
    # Title page
    flow.extend(build_title_page(styles, project, subtitle, author))
    # Front matter chunks
    for f in front:
        flow.extend(markdown_to_flowables(f.read_text(encoding="utf-8", errors="replace"), styles))
        flow.append(PageBreak())
    # TOC
    flow.extend(build_toc(styles, body_files))
    # Body / back matter
    for f in body_files:
        flow.extend(markdown_to_flowables(f.read_text(encoding="utf-8", errors="replace"), styles))
    # Copyright at the very end (per KDP Look-Inside guidance)
    if copyright_file:
        flow.append(PageBreak())
        flow.extend(markdown_to_flowables(copyright_file.read_text(encoding="utf-8", errors="replace"), styles))

    doc = BookDocTemplate(str(out_path), book_title=project, author=author)
    print(f"Rendering to {out_path} ...")
    doc.build(flow)
    print(f"Done. {out_path} written.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Render the full book PDF.")
    ap.add_argument("--project", required=True, help="Book title.")
    ap.add_argument("--author",  required=True, help="Author name for page headers + metadata.")
    ap.add_argument("--subtitle", default="", help="Optional subtitle for title page.")
    ap.add_argument("--manuscript", default="01-manuscript",
                    help="Folder with chapter .md files.")
    ap.add_argument("--fonts", default="fonts/static",
                    help="Folder with TTF fonts (default: fonts/static).")
    ap.add_argument("--out", default=None,
                    help="Output PDF path (default: 01-manuscript/<Project>_Final.pdf).")
    args = ap.parse_args()

    manuscript_dir = Path(args.manuscript)
    if not manuscript_dir.exists():
        print(f"ERROR: manuscript folder not found: {manuscript_dir}", file=sys.stderr)
        return 1

    out_path = Path(args.out) if args.out else manuscript_dir / f"{args.project.replace(' ', '_')}_Final.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    generate(
        project=args.project,
        author=args.author,
        subtitle=args.subtitle,
        manuscript_dir=manuscript_dir,
        fonts_dir=Path(args.fonts),
        out_path=out_path,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
