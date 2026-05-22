"""
init_book_project.py — Scaffold a new book project following the Waves Method.

Usage:
    python init_book_project.py <project_name> [--path <parent_dir>] [--genre <genre>]

Example:
    python init_book_project.py My_First_Book --path "C:/Users/me/Documents/Books" --genre self-help

Creates:
    <project_name>/
      00-planning/
        Feedback/
        Prompts/
        Review Checklists/
        thesis.md, audience.md, style-guide.md, outline.md,
        chapter-structures.md, author-stories.md, author-interview.md,
        why-this-time-is-different.md
      01-manuscript/
        Images/
        pages_final/
        00-preface.md, 01-introduction.md (empty stubs)
      02-drafts/
      03-resources/
      fonts/static/
      progress.md
      CLAUDE.md
      errata.md
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path
from textwrap import dedent

# Ensure Unicode output works on Windows consoles whose default code page
# cannot encode non-ASCII characters in project names or file paths.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass


# ----------------------------------------------------------------------------
# Folder structure
# ----------------------------------------------------------------------------
FOLDERS = [
    "00-planning",
    "00-planning/Feedback",
    "00-planning/Prompts",
    "00-planning/Review Checklists",
    "01-manuscript",
    "01-manuscript/Images",
    "01-manuscript/pages_final",
    "02-drafts",
    "03-resources",
    "fonts",
    "fonts/static",
]


# ----------------------------------------------------------------------------
# File content generators
# ----------------------------------------------------------------------------
def progress_md(project_name: str, genre: str) -> str:
    return dedent(f"""\
        # {project_name} — Progress Dashboard

        **Genre:** {genre}
        **Status:** Wave 1 — Clarify (just initialised)

        ## Word Count
        - Target: TBD
        - Current: 0

        ## Wave Status
        - [ ] Wave 1 — Clarify (interview, thesis, audience, style guide)
        - [ ] Wave 2 — Architect (outline, chapter structures, story inventory)
        - [ ] Wave 3 — Draft (chapter by chapter, scan after each)
        - [ ] Wave 4 — Review (19 parallel checklists)
        - [ ] Wave 5 — Fix (editorial passes)
        - [ ] Wave 6 — Render (design, PDF, QA, title, KDP metadata)
        - [ ] Wave 7 — Launch (publish + review flywheel + next book)

        ## Today's Focus
        _Update after each session._

        ## Blockers
        _Note anything holding you back here, so Claude Code sees it next session._
        """)


def claude_md(project_name: str) -> str:
    return dedent(f"""\
        # CLAUDE.md — Project Rules for {project_name}

        Read this at the start of every session.

        ## Method
        This project uses **The Waves Method** as documented in
        How_To_Write_A_Book_Using_Claude_Code.md. Follow it literally.

        ## House Rules
        - **Clarifying Interview is mandatory before any chapter is drafted.**
          See Step 3.5 in the main manual.
        - **No em dashes in body text.** Use commas, parentheses, or new sentences.
        - **No semicolons in body text.**
        - **Style guide is the tiebreaker.** If a user request conflicts with
          `00-planning/style-guide.md`, flag it and ask before writing.
        - **Scan after every session.** Run `scripts/run_scan.py` and fix
          critical violations before closing the laptop.
        - **One chapter per session.** Do not batch-draft multiple chapters.

        ## Banned Phrases (starter list, expand in style-guide.md)
        - "here's the thing"
        - "the reality is"
        - "at the end of the day"
        - "in the age of"
        - "if you just"
        - "let's be honest"

        ## Voice
        Warm, direct, first-person where appropriate, contractions allowed,
        short sentences preferred, specific examples over generalisations.

        ## Never
        - Never add motivational filler.
        - Never add content that was not in the outline or author-interview.
        - Never delete an author's sentence without flagging it first.
        """)


def thesis_md(project_name: str, genre: str) -> str:
    return dedent(f"""\
        # Thesis — {project_name}

        _One page. Keep it tight. Rewrite until every word earns its place._

        ## Central Argument (one paragraph)
        {{Write the one paragraph that tells a stranger what this book argues.}}

        ## The Problem The Book Addresses
        - {{bullet}}
        - {{bullet}}
        - {{bullet}}

        ## The Counter-Argument The Book Makes
        - {{bullet}}
        - {{bullet}}

        ## The Transformation
        **From:** {{state of reader before the book}}
        **To:** {{state of reader after the book}}

        ## Genre
        {genre}

        ## The One Sentence
        If the reader remembers one sentence a year later, it should be this:
        > {{...}}
        """)


def audience_md(project_name: str) -> str:
    return dedent(f"""\
        # Audience — {project_name}

        ## The Specific Reader
        - Name: {{e.g. "Maya, 38, mid-career product manager in Seattle"}}
        - Age range:
        - Profession / life stage:
        - Core pain point (one sentence):
        - What they have already tried that did not work:
        - What they secretly believe (that the book must confirm or overturn):

        ## What They Will NOT Read
        - Tone that will make them close the book:
        - Words / phrases they cannot stand:
        - Formats that feel like homework:

        ## Where They Live
        - Platforms:
        - Podcasts / newsletters they consume:
        - Books they just finished:

        ## Success For The Reader
        If this book works, what changes in their life in 30 days? In 1 year?
        - 30 days: {{...}}
        - 1 year:  {{...}}
        """)


def style_guide_md(project_name: str) -> str:
    return dedent(f"""\
        # Style Guide — {project_name}

        _This file is the single source of authority on voice and formatting._
        _Edits here take precedence over intuition during drafting._

        ## 1. Voice and Tone
        - Warm, conversational, first-person where natural.
        - Direct address (the reader is "you").
        - Contractions allowed throughout.
        - Short sentences preferred. Mix with longer explanatory sentences.

        ## 2. Anti-Preachy Rules
        - Do not lecture.
        - Do not moralise.
        - Show through story or specific example, then name the lesson briefly.

        ## 3. Language Rules
        - Small words over big words.
        - One idea per sentence.
        - Specific names and numbers over generalities.

        ## 4. Anti-AI Writing Rules
        ### Banned Punctuation
        - Em dashes ( — ) in body text. Use commas, parentheses, or new sentences.
        - Semicolons in body text.

        ### Banned Words (starter list — expand)
        - delve, leverage, robust, utilise, holistic, seamless, vibrant,
          unlock, unleash, tapestry, landscape, realm, journey, navigate,
          empower, foster, cultivate, embark

        ### Banned Phrases (starter list — expand)
        - "here's the thing"
        - "the reality is"
        - "at the end of the day"
        - "in the age of"
        - "if you just"
        - "it's important to note"
        - "in today's world"
        - "let's dive in"

        ### Banned Sentence Patterns
        - "It's not X, it's Y."
        - "Not only X, but also Y."
        - Three-part parallel structures repeating more than once per chapter.

        ## 5. Anti-Detection Metrics (per-chapter targets)
        - Sentence length standard deviation: >= 8
        - Sentence fragments per chapter: >= 3
        - And / But / So sentence starts per chapter: >= 3
        - One-sentence paragraphs per chapter: >= 2

        ## 6. Formatting Rules
        - Chapter titles: Title Case.
        - Section headings: Sentence case.
        - Em dash replacement: comma, parenthesis, or new sentence.
        - Lists: keep parallel structure within a list.

        ## 7. Dialogue And Quotation
        - Direct quotes in double quotes.
        - Attribute before the quote when introducing a new speaker.

        ## 8. Revision Checklist (run before marking a chapter done)
        - [ ] Read aloud once. Fix every sentence that stumbles.
        - [ ] Run scan script. Zero critical violations.
        - [ ] Confirm sentence variety targets met.
        - [ ] Confirm at least one concrete example in the chapter.

        ## 9. Glossary Of Project Terms
        _Add project-specific terminology so usage stays consistent._
        """)


def outline_md(project_name: str) -> str:
    return dedent(f"""\
        # Outline — {project_name}

        _Iterate this document. Label versions v1, v2, v3 as you refine._

        ## v1 — Draft Outline

        ### Front Matter
        - Dedication
        - Epigraph
        - Table of Contents
        - Preface
        - Introduction

        ### Part One — {{Title}}
        - Chapter 1 — {{Title}}
        - Chapter 2 — {{Title}}
        - Chapter 3 — {{Title}}

        ### Part Two — {{Title}}
        - Chapter 4 — {{Title}}
        - Chapter 5 — {{Title}}
        - Chapter 6 — {{Title}}

        ### Part Three — {{Title}}
        - Chapter 7 — {{Title}}
        - Chapter 8 — {{Title}}
        - Chapter 9 — {{Title}}

        ### Back Matter
        - Appendices
        - Glossary
        - Discussion Guide
        - About The Author
        - Copyright Page (placed at end, not front)
        """)


def chapter_structures_md(project_name: str) -> str:
    return dedent(f"""\
        # Chapter Structures — {project_name}

        _Beat-by-beat blueprint for every chapter. Fill in before drafting._

        ## Template (copy per chapter)

        ### Chapter {{N}} — {{Title}}
        - **Opening hook:** {{one sentence}}
        - **Core argument:** {{one sentence}}
        - **Key stories in this chapter:** {{story IDs from author-stories.md}}
        - **Supporting evidence / frameworks:** {{...}}
        - **Takeaway:** {{one sentence the reader should remember}}
        - **Closing beat:** {{one sentence that lands and bridges to next chapter}}
        - **Target word count:** {{2,900 - 3,600}}
        - **Draft status:** Not started / In progress / Scanned clean / Reviewed
        """)


def author_stories_md(project_name: str) -> str:
    return dedent(f"""\
        # Author Stories — {project_name}

        _Inventory of personal stories that may appear in the book._
        _Add freely. Prune later._

        ## Template (copy per story)

        ### Story ID: S-001
        - **One-line summary:** {{...}}
        - **Scene details (sensory):** {{where, when, who, what you saw/heard/felt}}
        - **Emotional turning point:** {{the specific moment that shifted}}
        - **The lesson it illustrates:** {{...}}
        - **Candidate chapter placement:** {{Chapter N or "unassigned"}}
        - **Sensitivities:** {{people to anonymise, consent needed, legal notes}}
        """)


def author_interview_md(project_name: str) -> str:
    return dedent(f"""\
        # Author Interview — {project_name}

        _Run this interview with Claude Code BEFORE writing any chapter._
        _See Step 3.5 of the main manual._

        ## Instructions
        Paste this into Claude Code at the start of your first session:

        > Before writing any planning documents or chapters, interview me.
        > Ask as many clarifying questions as possible, in waves of five to ten
        > questions. After each wave, wait for my answers, then ask follow-ups.
        > Keep going until you are confident you understand my thesis, audience,
        > voice, stories, non-negotiables, and what I do NOT want in the book.
        > Save every answer here, verbatim.

        ## Interview Record

        ### Wave 1 — The Book Itself
        {{questions and answers go here}}

        ### Wave 2 — The Reader
        {{...}}

        ### Wave 3 — You As The Author
        {{...}}

        ### Wave 4 — Constraints And Non-Negotiables
        {{...}}

        ### Wave 5 — The Finished Product
        {{...}}
        """)


def why_this_time_md(project_name: str) -> str:
    return dedent(f"""\
        # Why This Time Is Different — {project_name}

        _Open this file whenever you hit the ugly middle of the book._

        ## The Beliefs That Were Loudest For Me
        - {{e.g. "I am not a real writer"}}
        - {{...}}

        ## The Reframes (in my own words)
        - {{...}}
        - {{...}}

        ## Why I Am Finishing This Book
        {{one paragraph in your own voice — come back and reread when stuck}}
        """)


def errata_md(project_name: str) -> str:
    return dedent(f"""\
        # Errata — {project_name}

        _Running log of issues reported by readers after publication._
        _Roll fixes into a revised edition every month or two._

        ## Format
        | Date | Reporter | Page / Location | Issue | Status |
        |------|----------|-----------------|-------|--------|
        |      |          |                 |       | Open   |
        """)


def manuscript_stub(chapter_title: str) -> str:
    return dedent(f"""\
        # {chapter_title}

        _Draft this chapter from its blueprint in `00-planning/chapter-structures.md`._
        _Run `scripts/run_scan.py` at the end of the session._
        """)


# ----------------------------------------------------------------------------
# Writers
# ----------------------------------------------------------------------------
def write_file(path: Path, content: str, *, overwrite: bool = False) -> None:
    if path.exists() and not overwrite:
        print(f"  skip (exists): {path}")
        return
    path.write_text(content, encoding="utf-8")
    print(f"  wrote: {path}")


def copy_templates_if_available(project_root: Path, templates_dir: Path | None) -> None:
    """If a central templates/ directory was passed, copy anything extra over."""
    if templates_dir is None or not templates_dir.exists():
        return
    for tmpl in templates_dir.glob("*.md"):
        dest = project_root / "00-planning" / tmpl.name
        if not dest.exists():
            shutil.copy2(tmpl, dest)
            print(f"  copied template: {tmpl.name}")


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def init_project(project_name: str, parent_dir: Path, genre: str,
                 templates_dir: Path | None = None) -> Path:
    project_root = parent_dir / project_name
    print(f"\nInitialising book project at: {project_root}")
    print("-" * 60)

    # Folders
    for folder in FOLDERS:
        (project_root / folder).mkdir(parents=True, exist_ok=True)
    print(f"  created {len(FOLDERS)} folders")

    # Planning docs
    plan = project_root / "00-planning"
    write_file(plan / "thesis.md",              thesis_md(project_name, genre))
    write_file(plan / "audience.md",            audience_md(project_name))
    write_file(plan / "style-guide.md",         style_guide_md(project_name))
    write_file(plan / "outline.md",             outline_md(project_name))
    write_file(plan / "chapter-structures.md",  chapter_structures_md(project_name))
    write_file(plan / "author-stories.md",      author_stories_md(project_name))
    write_file(plan / "author-interview.md",    author_interview_md(project_name))
    write_file(plan / "why-this-time-is-different.md", why_this_time_md(project_name))

    # Manuscript stubs
    ms = project_root / "01-manuscript"
    write_file(ms / "00-preface.md",       manuscript_stub("Preface"))
    write_file(ms / "01-introduction.md",  manuscript_stub("Introduction"))

    # Root files
    write_file(project_root / "progress.md", progress_md(project_name, genre))
    write_file(project_root / "CLAUDE.md",   claude_md(project_name))
    write_file(project_root / "errata.md",   errata_md(project_name))

    # Optional central templates
    copy_templates_if_available(project_root, templates_dir)

    print("-" * 60)
    print("Done. Next step: open CLAUDE.md and run the clarifying interview.")
    print(f"  cd \"{project_root}\"")
    return project_root


def main() -> int:
    ap = argparse.ArgumentParser(description="Scaffold a new Waves Method book project.")
    ap.add_argument("project_name", help="Folder name for the new project (no spaces).")
    ap.add_argument("--path", default=".", help="Parent directory (defaults to current).")
    ap.add_argument("--genre", default="self-help",
                    help="Book genre (informational; used in templates).")
    ap.add_argument("--templates-dir", default=None,
                    help="Optional path to a templates/ folder with shared .md templates.")
    args = ap.parse_args()

    parent = Path(args.path).expanduser().resolve()
    if not parent.exists():
        print(f"ERROR: parent path does not exist: {parent}", file=sys.stderr)
        return 1

    templates_dir = Path(args.templates_dir).expanduser().resolve() if args.templates_dir else None
    init_project(args.project_name, parent, args.genre, templates_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
