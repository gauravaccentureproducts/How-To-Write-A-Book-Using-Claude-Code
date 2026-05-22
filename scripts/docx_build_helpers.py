"""
docx_build_helpers.py — Reusable utilities for building a Word-based book
interior that will later be exported to PDF for KDP.

These helpers capture lessons learned from real nonfiction productions
(e.g. the CALM Investing project). The bugs they prevent are subtle and
usually only surface in the final printed proof, so the helpers encode
the correct pattern once and let every script reuse it.

Four topics are covered:

1. THREE-STAGE PIPELINE
   Separate build into three discrete stages, each with a single
   responsibility and its own backup file:

     Stage 1 — TYPESET (typeset_kdp.py)
       Load Improved manuscript, copy to KDP working file, apply body
       font, heading font, trim size, mirror margins. NO structural
       front-matter changes yet. NO PDF export.

     Stage 2 — RESTRUCTURE FRONT MATTER (restructure_frontmatter.py)
       Build the front-matter sequence: half-title → title → copyright
       → dedication → epigraph → TOC → Preface. NO typography changes.
       NO PDF export.

     Stage 3 — POLISH & EXPORT (polish_kdp.py)
       Apply verso/recto running heads via STYLEREF, insert odd-page
       section breaks per chapter, update all fields, repaginate,
       export PDF via Word COM.

   Never combine stages. A bug in stage 3 should not force a rerun of
   stage 1. Each stage takes the prior stage's output as its input and
   creates a new backup before writing.

2. DUPLICATE-SECTION-BREAK AVOIDANCE
   A chapter opener gets exactly one odd-page section break before it.
   Running a section-break script twice, or running stage 3 twice on
   an already-processed file, can produce two breaks in a row — which
   Word renders as an unwanted blank recto between chapters.

   The add_odd_page_break_before helper below is idempotent: if a
   section break already precedes the target paragraph, it is left
   alone.

3. STYLE-PRESERVING PARAGRAPH EDIT
   python-docx's obvious way to change paragraph text — assigning to
   paragraph.text — nukes every run in the paragraph, which silently
   erases inline italic, bold, smart quotes, hyperlinks, and field
   codes. The set_paragraph_text_preserving_style helper replaces the
   text of the first run only, clears all other runs, and preserves
   character-level formatting of that first run.

4. BACKUP-BEFORE-DESTRUCTIVE-EDIT
   Every script that writes to a .docx should create a
   <filename>.bak-<reason> copy first. The backup_docx helper makes
   this a one-liner.

Usage:
    from docx_build_helpers import (
        backup_docx,
        set_paragraph_text_preserving_style,
        add_odd_page_break_before,
        has_section_break_before,
        iter_orphan_frontmatter_paragraphs,
    )
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Iterator, Sequence

try:
    from docx import Document
    from docx.document import Document as _DocType
    from docx.oxml.ns import qn
    from docx.text.paragraph import Paragraph
    from lxml import etree  # noqa: F401 — imported for type hints in callers
except ImportError:
    print(
        "ERROR: docx_build_helpers needs python-docx and lxml.\n"
        "       Install via: pip install python-docx lxml",
        file=sys.stderr,
    )
    raise


# ---------------------------------------------------------------------------
# Backup
# ---------------------------------------------------------------------------
def backup_docx(path: Path | str, reason: str) -> Path:
    """Copy path to <path>.bak-<reason> before a destructive edit.

    Returns the backup path. Overwrites any existing backup with the same
    reason (so repeated runs of the same script stay at one backup, not a
    growing chain).
    """
    src = Path(path)
    if not src.exists():
        raise FileNotFoundError(src)
    safe_reason = "".join(c if c.isalnum() or c in "-_" else "-" for c in reason)
    dst = src.with_suffix(src.suffix + f".bak-{safe_reason}")
    shutil.copy2(src, dst)
    return dst


# ---------------------------------------------------------------------------
# Style-preserving paragraph edit
# ---------------------------------------------------------------------------
def set_paragraph_text_preserving_style(paragraph: Paragraph, text: str) -> None:
    """Replace the text content of a paragraph without losing character
    formatting on the first run.

    python-docx's `paragraph.text = "..."` setter wipes every run and
    rebuilds the paragraph from a single bare run, which erases inline
    italic/bold, hyperlinks, smart quotes, and any other character-level
    styling. That is almost never what you want when editing an already
    typeset manuscript.

    This helper keeps the first run (preserving its rPr — run properties)
    and clears the rest. The replacement text is placed in the first run.
    """
    runs = paragraph.runs
    if not runs:
        paragraph.add_run(text)
        return
    # Rewrite only the first run's text; preserve its rPr.
    runs[0].text = text
    # Remove every subsequent run entirely.
    for r in runs[1:]:
        r._element.getparent().remove(r._element)


# ---------------------------------------------------------------------------
# Section break helpers (idempotent)
# ---------------------------------------------------------------------------
def has_section_break_before(paragraph: Paragraph) -> bool:
    """Return True if an immediately-preceding <w:sectPr> (section break)
    already exists before this paragraph.

    Word stores a section break as a <w:sectPr> inside the <w:pPr> of the
    paragraph just before the new section. This helper walks backwards
    from `paragraph` looking for that marker, skipping empty paragraphs.
    """
    p_el = paragraph._element
    prev = p_el.getprevious()
    while prev is not None:
        if prev.tag == qn("w:p"):
            pPr = prev.find(qn("w:pPr"))
            if pPr is not None and pPr.find(qn("w:sectPr")) is not None:
                return True
            # A non-empty paragraph between us and any break means
            # there is no immediately-preceding break.
            if (prev.find(qn("w:r")) is not None
                    and prev.text_content().strip() if hasattr(prev, "text_content")
                    else True):
                return False
        prev = prev.getprevious()
    return False


def add_odd_page_break_before(paragraph: Paragraph) -> bool:
    """Insert a section break of type `oddPage` immediately before the
    given paragraph, so the paragraph starts on a recto (right-hand) page.

    Returns True if a break was added, False if one was already present
    (idempotent — safe to run twice).
    """
    if has_section_break_before(paragraph):
        return False

    p_el = paragraph._element
    # Build a new paragraph that carries the sectPr.
    W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    ns = {"w": W}
    break_p = etree.SubElement(p_el.getparent(), qn("w:p"))
    pPr = etree.SubElement(break_p, qn("w:pPr"))
    sectPr = etree.SubElement(pPr, qn("w:sectPr"))
    typ = etree.SubElement(sectPr, qn("w:type"))
    typ.set(qn("w:val"), "oddPage")

    # Re-insert break_p just before p_el.
    parent = p_el.getparent()
    parent.remove(break_p)
    parent.insert(list(parent).index(p_el), break_p)
    return True


# ---------------------------------------------------------------------------
# Orphan-body-paragraph detection (front-matter hygiene)
# ---------------------------------------------------------------------------
FRONTMATTER_STYLES: tuple[str, ...] = (
    "Title", "Subtitle", "Copyright", "Dedication", "Epigraph",
    "Half Title", "TOC Heading", "TOC 1", "TOC 2", "TOC 3",
)


def iter_orphan_frontmatter_paragraphs(
    doc: _DocType,
    allowed_styles: Sequence[str] = FRONTMATTER_STYLES,
    stop_after_style: str = "Heading 1",
) -> Iterator[Paragraph]:
    """Yield every paragraph in the front matter whose style is NOT in
    `allowed_styles`. Iteration stops as soon as a paragraph with style
    `stop_after_style` (the first chapter heading) is encountered.

    Typical use:

        for p in iter_orphan_frontmatter_paragraphs(doc):
            print("ORPHAN:", repr(p.text[:80]))
            # either delete it or move it to the correct front-matter page

    Common orphan examples:
      - a "Chapter 1" opener that accidentally lands on the copyright page
      - a leftover placeholder paragraph from a template
      - the first line of the Preface landing on the epigraph page
    """
    allowed = set(allowed_styles)
    for p in doc.paragraphs:
        style_name = p.style.name if p.style is not None else ""
        if style_name == stop_after_style:
            return
        if style_name in allowed:
            continue
        if not p.text.strip():
            continue
        yield p


# ---------------------------------------------------------------------------
# Sanity entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print(__doc__)
