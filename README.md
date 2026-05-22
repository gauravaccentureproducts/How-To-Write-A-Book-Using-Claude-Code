# How To Write A Book Using Claude Code

A working toolkit for authors who want to use Claude Code as their drafting partner, editor, and production assistant. One long manual plus a set of small Python scripts that turn the manual into something you can actually run.

The method is called **The Waves Method**. Seven waves, from the first clarifying question to the day the book goes on sale.

---

## What Is In This Repository

```
How_To_Write_A_Book_Using_Claude_Code/
|
|-- How_To_Write_A_Book_Using_Claude_Code.md   # The manual. Start here.
|-- README.md                                  # This file.
|-- requirements.txt                           # Python dependencies.
|
|-- scripts/                                   # The toolkit.
|   |-- init_book_project.py                   # Scaffold a new book project.
|   |-- create_tasklist.py                     # Build the Excel task tracker.
|   |-- update_tasklist.py                     # Update task status / dates / notes.
|   |-- run_scan.py                            # Style and anti-AI scanner.
|   |-- create_review_checklist.py             # Emit 19 review checklists.
|   |-- gen_preview.py                         # Render preview PDF (first N chapters).
|   |-- gen_full_pdf.py                        # Render full book PDF for KDP.
|   `-- final_qa.py                            # Widow / orphan / spacing QA.
|
|-- templates/                                 # Central, editable planning templates.
|   |-- thesis.md
|   |-- audience.md
|   |-- style-guide.md
|   |-- outline.md
|   |-- chapter-structures.md
|   |-- author-stories.md
|   |-- author-interview.md
|   |-- why-this-time-is-different.md
|   |-- progress.md
|   |-- CLAUDE.md
|   `-- errata.md
|
`-- Review Checklists/                         # Master review checklists.
    |-- 01 - Design Review.txt
    |-- 02 - Content Editorial Review.txt
    |-- ... (19 files total)
    `-- 19 - Outline Review.txt
```

---

## Who This Is For

- You want to write one book, well, without quitting your job.
- You can read plain English and follow step-by-step instructions.
- You do not need to know Python. You just need to be willing to open a terminal, type one command at a time, and let Claude Code do the heavy lifting.

If you have never used Claude Code before, read the first two sections of the manual first. They tell you what the tool is and how to set it up.

---

## Quickstart

### 1. Install Python and the toolkit dependencies

Python 3.10 or newer. Create a virtual environment and install.

```
python -m venv .venv
.venv\Scripts\activate          # on Windows
# or: source .venv/bin/activate  # on macOS / Linux
pip install -r requirements.txt
```

### 2. Read the manual end to end

Open `How_To_Write_A_Book_Using_Claude_Code.md`. Read it once before you write a word. The Waves Method only works if you know the shape of the whole thing.

### 3. Scaffold your book project

```
python scripts/init_book_project.py "My Book Title" --path ~/books/my-book --genre self-help
```

This creates the folder structure, drops in templated planning docs, writes a project-local `CLAUDE.md`, and seeds `progress.md`.

### 4. Fill in the planning docs

Inside your new project folder, open `00-planning/` and work through:

1. `author-interview.md` — answer every question.
2. `audience.md` — name the specific reader.
3. `why-this-time-is-different.md` — argue why now.
4. `thesis.md` — one page, pressure-tested.
5. `style-guide.md` — adjust the defaults to your voice.
6. `outline.md` — every chapter gets three questions answered.
7. `author-stories.md` — dump raw material.

### 5. Build the task tracker

```
python scripts/create_tasklist.py --project "My Book Title" --out ~/books/my-book/tasks.xlsx
```

You now have an Excel sheet with roughly twenty-six pre-seeded tasks across all seven waves.

### 6. Draft chapter by chapter with Claude Code

For each chapter:

```
# In Claude Code, point it at your project and ask it to draft Chapter 1.
# After the draft, scan for style violations:
python scripts/run_scan.py --input ~/books/my-book/01-manuscript/ch01.md
```

Fix critical violations before moving on. Mark the task done:

```
python scripts/update_tasklist.py --file ~/books/my-book/tasks.xlsx --task "Draft chapter 1" --status Done
```

### 7. Run reviews

```
python scripts/create_review_checklist.py --project "My Book Title" --out ~/books/my-book/04-reviews
```

Nineteen checklists will appear, one folder each. Work through them. Most can be run as Claude Code sessions where you hand Claude the manuscript and the checklist together.

### 8. Render the book

```
# Quick preview of the first three chapters:
python scripts/gen_preview.py --project "My Book Title" --author "Your Name" --chapters 3

# Full book:
python scripts/gen_full_pdf.py --project "My Book Title" --author "Your Name"

# Final QA:
python scripts/final_qa.py ~/books/my-book/01-manuscript/My_Book_Title_Final.pdf
```

Widow, orphan, and word-spacing flags come back. Fix them, re-render, re-check.

### 9. Upload to KDP

Manual step. Follow the checklist in Phase 12 of the manual.

### 10. After publishing

Open `errata.md` and keep it current. Track reader mail. Plan the second edition.

---

## Script Catalog

Each script is a standalone file with `--help` output. Here is the short version.

| Script | Purpose | Example |
|--------|---------|---------|
| `init_book_project.py` | Scaffold a new book project with folders, planning docs, CLAUDE.md, progress.md. | `python init_book_project.py "Title" --path ./books/title --genre self-help` |
| `create_tasklist.py` | Build an Excel task tracker with pre-seeded tasks across all seven waves. | `python create_tasklist.py --project "Title" --out tasks.xlsx` |
| `update_tasklist.py` | Update a task's status, date, or notes. Includes `--list` and `--summary` views. | `python update_tasklist.py --file tasks.xlsx --task "Draft chapter 1" --status Done` |
| `run_scan.py` | Scan markdown prose for banned punctuation, banned words and phrases, sentence variety, and anti-detection metrics. | `python run_scan.py --input 01-manuscript/` |
| `create_review_checklist.py` | Copy the 19 review checklists into a project, with title and date substitution. | `python create_review_checklist.py --project "Title" --out 04-reviews/` |
| `gen_preview.py` | Render a small preview PDF containing only the first N chapters. | `python gen_preview.py --project "Title" --author "You" --chapters 3` |
| `gen_full_pdf.py` | Render the full KDP-ready PDF (6x9 trim, print-correct margins, title and copyright pages, page numbers). | `python gen_full_pdf.py --project "Title" --author "You"` |
| `final_qa.py` | Flag widows, orphans, and loose inter-word spacing on the rendered PDF. Optional per-page PNG export. | `python final_qa.py book.pdf --export-pages pages_final/` |

Run any script with `--help` to see all flags.

---

## How Scripts Map To The Waves Method

| Wave | What you do | Scripts involved |
|------|-------------|------------------|
| 1. Clarify | Interview the author, name the reader, write the thesis. | `init_book_project.py`, `create_tasklist.py` |
| 2. Architect | Outline every chapter. Capture stories. Set the style guide. | templates in `00-planning/` |
| 3. Draft | Write chapter by chapter with Claude Code. | `run_scan.py` after each chapter |
| 4. Review | Nineteen parallel review checklists. | `create_review_checklist.py` |
| 5. Fix | Resolve every flagged issue. | `run_scan.py`, manual edits |
| 6. Render | Produce the PDF. | `gen_preview.py`, `gen_full_pdf.py`, `final_qa.py` |
| 7. Launch | Upload to KDP, set pricing, ship. | manual, with `update_tasklist.py` tracking |

---

## Using Claude Code Well Inside A Project

Each project gets its own `CLAUDE.md` (written by `init_book_project.py`). That file is the first thing any Claude Code session reads. It locks in:

- Your banned words and phrases.
- Your style rules.
- The project folder layout.
- What Claude is allowed to edit and what it must leave alone.

Edit it as the book evolves. The more honest the rules, the more useful the sessions.

---

## Fonts

`gen_full_pdf.py` looks for EB Garamond TTF files under `fonts/static/` (regular, italic, bold, bold italic). If the folder is missing, the script falls back to Times-Roman so it still produces a readable PDF. For a KDP-quality interior, download the EB Garamond static fonts from Google Fonts and drop them in.

---

## Philosophy

Read the manual. The short version: write one useful book for one specific reader, use Claude Code as leverage, run the reviews, ship. Nothing in this toolkit replaces thinking. It removes the parts of book production that should never have required thinking in the first place.

---

## Troubleshooting

- **`ModuleNotFoundError: No module named 'reportlab'`** — activate your venv and `pip install -r requirements.txt`.
- **`ImportError: PyMuPDF`** — same fix. On some systems the package is `pip install pymupdf` rather than `fitz` directly.
- **Fonts not embedding** — check that the TTF files exist under `fonts/static/` and that the filenames match what `gen_full_pdf.py` expects.
- **Scan flags feel too aggressive** — the banned word list in `templates/style-guide.md` is a starting point. Remove entries you genuinely want to keep. Keep the removal deliberate.

---

## License And Contributions

This toolkit is yours to use, modify, and extend for your own books. If you find a bug or want to contribute a script, open a pull request or submit a patch.

Happy writing.
