# Test Scenarios — Waves Method Book Toolkit

This document catalogues **system-level** and **function-level** test scenarios for the toolkit at the project root. It is written for a test engineer or for Claude Code to execute and turn into executable tests.

Sections:

1. App overview (what is under test)
2. System-level test scenarios (end-to-end flows)
3. Function-level test scenarios, per script
4. Cross-cutting non-functional scenarios
5. Test data fixtures
6. Coverage matrix

---

## 1. App Overview

The toolkit is a set of eight Python CLI scripts that collectively turn a Markdown manuscript into a KDP-ready PDF, with planning-doc scaffolding, task tracking, style scanning, review checklists, and post-render QA.

| Script | Wave | Output |
|--------|------|--------|
| `init_book_project.py` | 1 | Project folder tree, planning `.md` stubs, `CLAUDE.md`, `progress.md`, `errata.md` |
| `create_tasklist.py` | 1-7 | Excel workbook with 26 pre-seeded tasks, `Meta` sheet, styled header, frozen panes |
| `update_tasklist.py` | 1-7 | Mutations on the workbook, or read-only `--list` / `--summary` views |
| `run_scan.py` | 3, 5 | Per-chapter style metrics; non-zero exit on Critical |
| `create_review_checklist.py` | 4 | 19 checklist `.txt` files with `{{BOOK_TITLE}}` / `{{DATE}}` substitutions |
| `gen_preview.py` | 6 | Preview PDF (front matter + first N chapters) |
| `gen_full_pdf.py` | 6 | Full book PDF (6x9 trim, 0.75" gutter, page numbers, EB Garamond or Times fallback) |
| `final_qa.py` | 6 | Widow/orphan + word-spacing report; optional per-page PNGs; non-zero exit on flags |

Shared contracts:
- Exit code `0` = success, `1` = usage/path error, `2` = quality gate failed.
- All scripts read UTF-8 with `errors="replace"`.
- `_Full_Manuscript`-named files are **excluded** from scanning and rendering to avoid double-counting.

---

## 2. System-Level Test Scenarios

End-to-end flows. Each scenario spans multiple scripts and asserts observable artefacts on disk.

### SYS-01 — Bootstrap A New Project From Zero
**Goal:** verify a brand-new author can get from empty folder to a runnable project.

**Steps:**
1. In an empty parent directory, run `python scripts/init_book_project.py MyBook --path . --genre self-help`.
2. Run `python scripts/create_tasklist.py MyBook --out MyBook/MyBook_Tasks.xlsx`.
3. Run `python scripts/create_review_checklist.py MyBook --dest MyBook/00-planning/Review\ Checklists`.

**Assertions:**
- `MyBook/` exists with 11 subfolders matching `FOLDERS` in `init_book_project.py`.
- All eight planning `.md` files exist under `00-planning/`.
- `CLAUDE.md`, `progress.md`, `errata.md` exist at project root.
- Two manuscript stubs: `00-preface.md`, `01-introduction.md`.
- `MyBook_Tasks.xlsx` exists, has exactly 26 data rows (`len(SEED_TASKS)`), header row styled with fill `1F4E79`.
- 19 checklist files in `00-planning/Review Checklists/`, each containing the string `MyBook` (substituted for `{{BOOK_TITLE}}`).
- All scripts exit `0`.

### SYS-02 — Idempotent Re-Init Does Not Clobber Author Edits
**Goal:** re-running `init_book_project.py` on an existing project must not overwrite user-edited files.

**Steps:**
1. Run SYS-01 steps 1-3.
2. Edit `MyBook/00-planning/thesis.md` to contain a sentinel string `MY CENTRAL ARGUMENT IS X`.
3. Re-run `python scripts/init_book_project.py MyBook --path . --genre self-help`.

**Assertions:**
- `thesis.md` still contains the sentinel string.
- Console output includes `skip (exists):` for every previously-created file.
- No file timestamps other than the sentinel-edited file have changed.

### SYS-03 — Draft-Scan-Fix-Rescan Loop
**Goal:** the scanner catches violations, the author fixes, and a rescan passes.

**Steps:**
1. Bootstrap a project (SYS-01).
2. Write a chapter with deliberate violations to `01-manuscript/02-ch01.md`:
   - Two em dashes, one semicolon, the word `delve`, the phrase `at the end of the day`, uniform 12-word sentences, zero fragments, zero And/But/So starts.
3. Run `python scripts/run_scan.py --manuscript MyBook/01-manuscript --json > scan1.json`.
4. Rewrite the chapter to remove all violations and meet all anti-detection targets.
5. Run `python scripts/run_scan.py --manuscript MyBook/01-manuscript --json > scan2.json`.

**Assertions:**
- `scan1.json` reports at least one CRITICAL violation (em dash) for `02-ch01.md`; scanner exit code is `2`.
- `scan2.json` reports zero violations; exit code `0`.
- `total_em_dashes`, `total_semicolons`, `total_banned_words`, `total_banned_phrases` all `0` in `scan2.json`.

### SYS-04 — Preview Then Full Render Of The Same Manuscript
**Goal:** the preview and full PDFs agree on front matter and disagree only on chapter count.

**Steps:**
1. Bootstrap a project and create `02-ch01.md`, `02-ch02.md`, `02-ch03.md`, `02-ch04.md`, `02-ch05.md`, each with one heading and one paragraph.
2. `python scripts/gen_preview.py --project MyBook --author "Jane Doe" --chapters 3 --manuscript MyBook/01-manuscript --out MyBook/preview.pdf`.
3. `python scripts/gen_full_pdf.py --project MyBook --author "Jane Doe" --manuscript MyBook/01-manuscript --out MyBook/full.pdf`.

**Assertions:**
- `preview.pdf` exists; `fitz.open(preview.pdf).page_count` is strictly less than `full.pdf`.
- Both PDFs contain the book title `MyBook` in page metadata.
- Both contain a Contents page.
- Full PDF's last page contains text from `00d-copyright.md` (if present).

### SYS-05 — Post-Render QA Blocks Publication On Flags
**Goal:** `final_qa.py` exits non-zero when the PDF contains widows/orphans/spacing issues, so a CI pipeline can block the KDP upload.

**Steps:**
1. Render a deliberately badly-formatted PDF: many very short paragraphs that produce single-word first lines on a page.
2. Run `python scripts/final_qa.py bad.pdf --json`.

**Assertions:**
- Output JSON contains non-empty `widows` or `orphans` or `spacing_flags`.
- Exit code is `2`.

**And conversely:**
3. Run on a well-formed PDF.
4. Exit code `0`, all three arrays empty.

### SYS-06 — Task Tracker Round-Trip
**Goal:** seeded tasks can be listed, updated, and summarised without losing data.

**Steps:**
1. `create_tasklist.py MyBook --out t.xlsx`.
2. `update_tasklist.py t.xlsx --list` (capture output).
3. `update_tasklist.py t.xlsx --task 3 --status Done`.
4. `update_tasklist.py t.xlsx --task 4 --status "In progress" --notes "WIP"`.
5. `update_tasklist.py t.xlsx --summary` (capture output).

**Assertions:**
- Step 2 output contains 26 rows matching the `SEED_TASKS` phase/wave/task fields.
- After step 3, opening `t.xlsx` shows row 4 (task `#3`) has status `Done` and today's date in column G.
- Step 5 summary counts `Done: 1`, `In progress: 1`, and a `By wave:` breakdown with one wave showing non-zero `done/total`.

### SYS-07 — Cross-Platform Path Handling
**Goal:** project names with spaces and non-ASCII characters work.

**Steps:**
1. `init_book_project.py "Maya & the Middle Way" --path .`.
2. `gen_full_pdf.py --project "Maya & the Middle Way" --author "Aarav Singh"`.

**Assertions:**
- Folder `Maya & the Middle Way/` created.
- Default output filename is `Maya_&_the_Middle_Way_Final.pdf` (space → underscore per `replace(' ', '_')`).
- PDF opens; no UnicodeDecodeError on the way.

### SYS-08 — Config-Driven Scan Override
**Goal:** the scanner respects a user-supplied `scan_config.json`.

**Steps:**
1. Write `scan_config.json` with one banned word `foobar` and `sentence_std_min: 0`.
2. Create chapter containing `foobar` but no default-banned words.
3. Run `run_scan.py --config scan_config.json`.

**Assertions:**
- Banned-word hit reported for `foobar`.
- No MEDIUM "sentence variety low" violation.
- No hits for any default banned word (because the config override replaced the list).

### SYS-09 — Full Toolchain CI Pipeline
**Goal:** composite check suitable for a GitHub Actions workflow.

**Steps:**
1. Bootstrap project.
2. Populate with five chapters.
3. `run_scan.py` (must exit 0 before rendering).
4. `gen_full_pdf.py`.
5. `final_qa.py` on the rendered PDF (must exit 0).

**Assertions:**
- Each step exits 0.
- Wall-clock total under N seconds (see PERF scenarios).
- Final PDF is a valid PDF (header `%PDF-`).

### SYS-10 — Partial Manuscript Graceful Degradation
**Goal:** missing optional files do not crash the renderer.

**Steps:** bootstrap project, delete `01-introduction.md`, run `gen_full_pdf.py`.

**Assertions:** exit 0, PDF produced, no preface/intro page in the TOC.

### SYS-11 — Concurrent Safety
**Goal:** two concurrent scan runs on the same manuscript do not corrupt each other. (Scan is read-only; establish a baseline guarantee.)

**Steps:** run two `run_scan.py --json` processes in parallel.

**Assertions:** both exit 0 with byte-identical JSON.

### SYS-12 — Template Fallback Path In Checklist Generator
**Goal:** when `--source` is omitted or points at a missing folder, stubs are generated.

**Steps:** run `create_review_checklist.py MyBook` with no master checklists folder present.

**Assertions:** 19 files appear, each starts with `"<TITLE> — CHECKLIST NN"`, body contains `ROLE`, `SCOPE`, `SEVERITY RUBRIC`, `OUTPUT FORMAT`, and `FINAL SUMMARY` sections.

---

## 3. Function-Level Test Scenarios

Per-script, per-function. Scenarios marked **H** are happy path; **E** are edge; **N** are negative.

### 3.1 `init_book_project.py`

#### `FOLDERS` constant
- **FN-INIT-01 (H):** `len(FOLDERS) == 11`.
- **FN-INIT-02 (H):** every path is relative, no leading slash, no `..`.

#### `progress_md(project_name, genre)` / `claude_md` / `thesis_md` / ...
- **FN-INIT-03 (H):** the project_name argument appears verbatim in the returned string.
- **FN-INIT-04 (H):** genre is substituted into `progress_md` and `thesis_md` only.
- **FN-INIT-05 (E):** project_name containing `{`, `}`, unicode, or newlines does not raise (the function only does `f"..."` interpolation).

#### `write_file(path, content, overwrite=False)`
- **FN-INIT-06 (H):** writes when target does not exist; prints `wrote: <path>`.
- **FN-INIT-07 (E):** when target exists and `overwrite=False`, prints `skip (exists)` and leaves file content unchanged.
- **FN-INIT-08 (E):** when target exists and `overwrite=True`, overwrites.
- **FN-INIT-09 (N):** write to a read-only parent raises `PermissionError`.

#### `copy_templates_if_available(project_root, templates_dir)`
- **FN-INIT-10 (H):** with a valid templates_dir containing `x.md`, file appears under `00-planning/x.md`.
- **FN-INIT-11 (E):** templates_dir is None → no-op.
- **FN-INIT-12 (E):** templates_dir does not exist → no-op, no exception.
- **FN-INIT-13 (E):** if `00-planning/x.md` already exists, do not overwrite.

#### `init_project(project_name, parent_dir, genre, templates_dir=None)`
- **FN-INIT-14 (H):** creates all 11 folders, all planning files, manuscript stubs, and root files.
- **FN-INIT-15 (H):** returns the project root path.
- **FN-INIT-16 (E):** running twice is idempotent (no exception, no content change on second run).
- **FN-INIT-17 (N):** if `parent_dir` does not exist, raises (caller `main` handles this).

#### `main()` / argparse surface
- **FN-INIT-18 (H):** `argv=["Name", "--path", ".", "--genre", "memoir"]` exits 0.
- **FN-INIT-19 (N):** missing `project_name` exits non-zero with usage message.
- **FN-INIT-20 (N):** `--path /does/not/exist` prints ERROR and exits 1.
- **FN-INIT-21 (E):** `--templates-dir` pointing at a real folder copies its `.md` files.

### 3.2 `create_tasklist.py`

#### `HEADERS` / `SEED_TASKS`
- **FN-CT-01 (H):** `HEADERS` has exactly 8 entries in documented order.
- **FN-CT-02 (H):** `SEED_TASKS` contains entries spanning waves "1 - Clarify" through "7 - Launch" (assert set of distinct wave values == 7).

#### `build_workbook(project_name)`
- **FN-CT-03 (H):** returns an `openpyxl.Workbook` with sheets `["Tasks", "Meta"]`.
- **FN-CT-04 (H):** `Tasks` row 1 matches `HEADERS`.
- **FN-CT-05 (H):** `Tasks` has `len(SEED_TASKS) + 1` rows.
- **FN-CT-06 (H):** every seeded row has column F `"Not started"`, columns G/H empty.
- **FN-CT-07 (H):** `freeze_panes == "A2"`.
- **FN-CT-08 (H):** header row font is bold white (`FFFFFF`), fill is `1F4E79`.
- **FN-CT-09 (H):** column widths match the `widths` list exactly.
- **FN-CT-10 (H):** `Meta!A1..B3` contains Project/Created/Method labels and today's ISO date.
- **FN-CT-11 (E):** project_name with quotes / unicode is stored verbatim in `Meta!B1`.

#### `main()`
- **FN-CT-12 (H):** with `project_name`, default `--out` is `<project_name>_Tasks.xlsx` in CWD.
- **FN-CT-13 (E):** `--out /tmp/x.xlsx` writes to that path; parent must exist.
- **FN-CT-14 (N):** missing `project_name` → argparse error → exit 2.

### 3.3 `update_tasklist.py`

#### `load_sheet(path)`
- **FN-UT-01 (H):** returns `(wb, ws)` for a workbook with a `Tasks` sheet.
- **FN-UT-02 (N):** a workbook without a `Tasks` sheet raises `SystemExit`.

#### `list_tasks(ws)`
- **FN-UT-03 (H):** prints a header line and one line per populated row.
- **FN-UT-04 (E):** skips rows whose column A is `None`.
- **FN-UT-05 (E):** handles a row with status `None` by printing empty string.

#### `summary(ws)`
- **FN-UT-06 (H):** with the default seeded workbook, prints `Done: 0`, `Not started: 26`, and a by-wave breakdown covering 7 waves at 0% done.
- **FN-UT-07 (H):** after one task is marked Done, re-running `summary` shows `Done: 1` and correct per-wave percentage.
- **FN-UT-08 (E):** percentage is `0` when `tot == 0` (guard against ZeroDivisionError).

#### `update_task(ws, task_num, status, date, notes)`
- **FN-UT-09 (H):** updates row with matching task `#`.
- **FN-UT-10 (H):** when `status` is one of `STATUS_VALUES`, no warning is emitted.
- **FN-UT-11 (E):** when `status` is not in `STATUS_VALUES`, a warning is printed but the update still applies.
- **FN-UT-12 (E):** `None` for any of status/date/notes leaves that column untouched.
- **FN-UT-13 (N):** task number not found raises `SystemExit`.

#### `main()` auto-date behaviour
- **FN-UT-14 (H):** `--status Done` without `--date` fills today's ISO date.
- **FN-UT-15 (E):** `--status Done --no-date` leaves the date column alone.
- **FN-UT-16 (E):** `--date 2030-01-01 --status Done` uses the supplied date.
- **FN-UT-17 (N):** neither `--task` nor `--list` nor `--summary` → argparse error.
- **FN-UT-18 (N):** path does not exist → exit 1 with ERROR on stderr.
- **FN-UT-19 (H):** `--list` and `--summary` do not mutate the file (mtime unchanged).

### 3.4 `run_scan.py`

#### `DEFAULT_BANNED_WORDS` / `DEFAULT_BANNED_PHRASES` / `DEFAULT_TARGETS`
- **FN-SCAN-01 (H):** banned word list contains `delve`, `leverage`, `utilize`, `utilise`.
- **FN-SCAN-02 (H):** banned phrase list contains `"at the end of the day"` and `"let's dive in"`.
- **FN-SCAN-03 (H):** targets dict has four keys matching the config schema.

#### `strip_non_prose(text)`
- **FN-SCAN-04 (H):** removes fenced ``` blocks.
- **FN-SCAN-05 (H):** removes inline backtick code.
- **FN-SCAN-06 (H):** removes `# heading` lines.
- **FN-SCAN-07 (H):** removes leading `-` / `*` / `+` / `1.` list markers.
- **FN-SCAN-08 (H):** removes `>` blockquote lines.
- **FN-SCAN-09 (E):** nested structures (bullet inside blockquote) do not raise.
- **FN-SCAN-10 (E):** input with only code/headings returns an empty or whitespace-only string.

#### `count_banned(text_lower, patterns)`
- **FN-SCAN-11 (H):** returns dict of pattern -> count for hits.
- **FN-SCAN-12 (H):** ignores patterns with zero hits.
- **FN-SCAN-13 (E):** case-insensitive match (`"Here's The Thing"` counts).

#### `is_fragment(sentence)`
- **FN-SCAN-14 (H):** `"Never mind."` → fragment (no verb hint).
- **FN-SCAN-15 (E):** `"He is tired."` → NOT a fragment (matches ` is `).
- **FN-SCAN-16 (E):** one-word `"Enough."` → NOT a fragment (tokens < 2).
- **FN-SCAN-17 (E):** long 10-word sentence → NOT a fragment (tokens > 6).
- **FN-SCAN-18 (E):** verb hint appears only as substring within a word (`"thesis"` containing `"the"`): must NOT false-classify — note the hints are surrounded by spaces.

#### `analyse_chapter(path, banned_words, banned_phrases)`
- **FN-SCAN-19 (H):** counts em dashes from both `\u2014`, literal `—`, and `--` double-hyphen patterns.
- **FN-SCAN-20 (H):** em dashes in code blocks still count (raw text is used, not prose).
- **FN-SCAN-21 (H):** semicolons in code blocks are NOT counted (prose is used).
- **FN-SCAN-22 (H):** banned word match respects word boundaries: `"delve"` matches, `"delves"` does not (because `re.escape` + `\b`).
- **FN-SCAN-23 (H):** ellipsis counts `…` and `...` and `....`.
- **FN-SCAN-24 (H):** sentence segmentation splits on `. `, `! `, `? ` followed by an uppercase/quote.
- **FN-SCAN-25 (H):** `min_sentence_len`, `max_sentence_len`, `mean_sentence_len`, `std_sentence_len` populated when sentences exist.
- **FN-SCAN-26 (E):** empty chapter yields zeros without crash.
- **FN-SCAN-27 (H):** `and_but_so_starts` counts sentences starting with `And`, `But`, or `So` (case-sensitive — per the `^(And|But|So)\b` regex).
- **FN-SCAN-28 (H):** `one_sentence_paragraphs` counts paragraphs with exactly one sentence.

#### `check_violations(stats, targets)`
- **FN-SCAN-29 (H):** any em dash → CRITICAL entry.
- **FN-SCAN-30 (H):** any semicolon → CRITICAL entry.
- **FN-SCAN-31 (H):** banned word hits → HIGH entry with comma-separated list.
- **FN-SCAN-32 (H):** low std → MEDIUM entry.
- **FN-SCAN-33 (E):** std `== 0` (empty chapter) does NOT trigger the low-std violation (guarded by `if stats.std_sentence_len`).
- **FN-SCAN-34 (H):** fragments < target → MEDIUM.
- **FN-SCAN-35 (H):** one-sentence paragraphs < target → LOW.

#### `load_config(path)`
- **FN-SCAN-36 (H):** returns the defaults when path is None.
- **FN-SCAN-37 (H):** returns defaults when file does not exist.
- **FN-SCAN-38 (H):** loads and fully overrides `banned_words` when present in config.
- **FN-SCAN-39 (H):** `targets` is merged (missing keys fall back to default).
- **FN-SCAN-40 (N):** malformed JSON raises `json.JSONDecodeError`.

#### `main()`
- **FN-SCAN-41 (H):** exits 0 on clean manuscript.
- **FN-SCAN-42 (H):** exits 2 if any chapter has a CRITICAL violation.
- **FN-SCAN-43 (E):** exits 0 if only HIGH / MEDIUM / LOW violations exist.
- **FN-SCAN-44 (N):** missing manuscript folder → exit 1 with ERROR.
- **FN-SCAN-45 (H):** `--json` emits parseable JSON on stdout.
- **FN-SCAN-46 (H):** files with `_Full_Manuscript` in name are excluded.

### 3.5 `create_review_checklist.py`

#### `CHECKLISTS`
- **FN-CRC-01 (H):** length is 19; numbers 1..19 monotonic.

#### `filename_for(num, title)`
- **FN-CRC-02 (H):** returns `"NN - Title.txt"` with zero-padded 2-digit number.

#### `stub_text(num, title, book_title)`
- **FN-CRC-03 (H):** contains `Book: <book_title>`, today's date, and all five required sections.
- **FN-CRC-04 (H):** title upper-cased in first line.

#### `copy_with_substitutions(src, dest, book_title)`
- **FN-CRC-05 (H):** `{{BOOK_TITLE}}` → book_title.
- **FN-CRC-06 (H):** `{{DATE}}` → today's ISO date.
- **FN-CRC-07 (E):** source file without tokens copied verbatim.
- **FN-CRC-08 (E):** multiple occurrences of the token all replaced.

#### `main()`
- **FN-CRC-09 (H):** with `--source` missing, stubs all 19.
- **FN-CRC-10 (H):** with `--source` present but only 5 of 19 files present, copies those 5 and stubs 14.
- **FN-CRC-11 (H):** with `--overwrite`, existing destination files are replaced.
- **FN-CRC-12 (E):** without `--overwrite`, existing destination files are skipped and counted correctly.
- **FN-CRC-13 (H):** `dest` path is created if missing.

### 3.6 `gen_full_pdf.py`

#### Constants / layout
- **FN-GFP-01 (H):** `TRIM_WIDTH == 6.0 * inch`, `TRIM_HEIGHT == 9.0 * inch`.
- **FN-GFP-02 (H):** gutter > outside margin.

#### `register_fonts(fonts_dir)`
- **FN-GFP-03 (H):** with no `fonts_dir`, returns the Times-Roman tuple.
- **FN-GFP-04 (H):** with `EBGaramond-Regular.ttf` present, returns `"EBGaramond"` as body.
- **FN-GFP-05 (E):** with only `EBGaramond-Regular.ttf` (no italic/bold), italic/bold fall back to body.
- **FN-GFP-06 (H):** with `Calibri-Bold.ttf` present, heading is `"Calibri-Bold"`.
- **FN-GFP-07 (E):** corrupted TTF prints error and continues with defaults.

#### `md_inline_to_html(text)`
- **FN-GFP-08 (H):** `"**x**"` → `"<b>x</b>"`.
- **FN-GFP-09 (H):** `"*x*"` → `"<i>x</i>"`.
- **FN-GFP-10 (H):** `` "`x`" `` → Courier span.
- **FN-GFP-11 (E):** `"<script>"` escaped to `"&lt;script&gt;"`.
- **FN-GFP-12 (E):** `"a&b"` → `"a&amp;b"`.
- **FN-GFP-13 (E):** nested bold+italic `"***x***"` does not crash.

#### `markdown_to_flowables(md, styles)`
- **FN-GFP-14 (H):** `# Title` produces `PageBreak`, `Spacer`, then a `ChapterTitle` paragraph.
- **FN-GFP-15 (H):** `## Section` produces a `SectionHeading` paragraph (no page break).
- **FN-GFP-16 (H):** `- item` produces a bullet paragraph under `BodyNoIndent`.
- **FN-GFP-17 (H):** `> quote` produces an italic blockquote paragraph.
- **FN-GFP-18 (E):** blank lines flush paragraph buffer.
- **FN-GFP-19 (E):** fenced code block toggles `in_code` flag; internal content rendered in Courier.
- **FN-GFP-20 (E):** unterminated code block at EOF does not crash (buffer flushes on exit).

#### `collect_files(manuscript_dir)`
- **FN-GFP-21 (H):** returns `(front, body, copyright_or_none)`.
- **FN-GFP-22 (H):** `00d-copyright.md` is pulled out as `copyright_file`, not included in body.
- **FN-GFP-23 (H):** files with `_Full_Manuscript` are excluded.
- **FN-GFP-24 (H):** front matter returned in `FRONT_MATTER_ORDER`.
- **FN-GFP-25 (E):** body sorted alphabetically (relies on `sorted`).

#### `build_title_page(styles, title, subtitle, author)`
- **FN-GFP-26 (H):** 5 flowables when subtitle provided; 4 when absent.
- **FN-GFP-27 (H):** ends with a `PageBreak`.

#### `build_toc(styles, files)`
- **FN-GFP-28 (H):** one `TOCEntry` per file.
- **FN-GFP-29 (H):** falls back to titlecased stem when file has no heading.

#### `_first_heading(p)`
- **FN-GFP-30 (H):** returns stripped heading text.
- **FN-GFP-31 (E):** returns `None` if file has no heading.
- **FN-GFP-32 (E):** returns `None` if file cannot be read.

#### `BookDocTemplate._draw_header_footer`
- **FN-GFP-33 (H):** page 1 (odd) draws author right-aligned in header.
- **FN-GFP-34 (H):** page 2 (even) draws book_title left-aligned in header.
- **FN-GFP-35 (H):** footer centred page number on every page.

#### `generate(...)`
- **FN-GFP-36 (H):** produces a PDF at `out_path` with a valid `%PDF-` header.
- **FN-GFP-37 (H):** page count ≥ 3 (title, TOC, at least one body page).
- **FN-GFP-38 (H):** PDF metadata `title == project`, `author == author`.
- **FN-GFP-39 (E):** copyright content appears on the final page(s).
- **FN-GFP-40 (E):** empty manuscript (no `.md` files) still produces a title+TOC PDF.

#### `main()`
- **FN-GFP-41 (N):** missing `--project` or `--author` → argparse error exit 2.
- **FN-GFP-42 (N):** `--manuscript /nope` → exit 1 with ERROR.
- **FN-GFP-43 (H):** default `--out` contains `_Final.pdf` suffix.

### 3.7 `gen_preview.py`

#### `main()`
- **FN-GPP-01 (H):** renders only front matter + first `--chapters` body files.
- **FN-GPP-02 (H):** always includes `COPYRIGHT_FILE` if present.
- **FN-GPP-03 (H):** default output path is `<manuscript>/<Project>_Preview.pdf`.
- **FN-GPP-04 (E):** `--chapters 0` produces front matter + copyright only.
- **FN-GPP-05 (E):** `--chapters 999` when fewer chapters exist includes all of them without error.
- **FN-GPP-06 (E):** temp directory is cleaned up after render (no leftover `book_preview_*`).
- **FN-GPP-07 (N):** missing manuscript → exit 1.

### 3.8 `final_qa.py`

#### Thresholds
- **FN-FQA-01 (H):** constants have documented values: `WORD_GAP_PT=8.0`, `SHORT_LINE_WORDS=8`, `WORD_GAP_ABS_PT=12.0`.

#### `check_widows_orphans(doc, report)`
- **FN-FQA-02 (H):** flags page where first block's first line has ≤4 words.
- **FN-FQA-03 (H):** flags page where last block's last line has ≤4 words.
- **FN-FQA-04 (E):** empty page (no blocks) is skipped without error.
- **FN-FQA-05 (E):** page with a long full-width last line is not flagged.

#### `check_word_spacing(doc, report)`
- **FN-FQA-06 (H):** line with ≤8 words and avg gap > 8pt flagged.
- **FN-FQA-07 (H):** line with max gap > 12pt flagged regardless of word count.
- **FN-FQA-08 (E):** line with fewer than 3 spans is skipped (per `len(pieces) < 3`).
- **FN-FQA-09 (E):** zero-width gaps are filtered out of `gaps` list.

#### `export_pages(doc, dest, dpi, report)`
- **FN-FQA-10 (H):** writes `page_0001.png`, `page_0002.png`, ... into `dest`.
- **FN-FQA-11 (H):** `report.pages_exported` equals `doc.page_count`.
- **FN-FQA-12 (H):** dpi argument reflected in pixmap dimensions (200 dpi on 6x9 → 1200x1800 ± rounding).
- **FN-FQA-13 (E):** destination folder is created if missing.

#### `print_report(r)` / `to_json(r)`
- **FN-FQA-14 (H):** JSON structure has keys `pdf`, `page_count`, `widows`, `orphans`, `spacing_flags`, `pages_exported`.
- **FN-FQA-15 (H):** text report truncates each category at 30 entries with `... and N more`.
- **FN-FQA-16 (E):** totally clean report prints `RESULT: Clean` equivalent (zero entries).

#### `main()`
- **FN-FQA-17 (N):** missing PDF → exit 1 with ERROR.
- **FN-FQA-18 (H):** no flags → exit 0.
- **FN-FQA-19 (H):** any flags → exit 2.
- **FN-FQA-20 (H):** `--json` emits parseable JSON.
- **FN-FQA-21 (E):** `--export-pages` folder filled even when QA found no flags.

---

## 4. Non-Functional / Cross-Cutting

### 4.1 Performance
- **PERF-01:** `run_scan.py` over a 10-chapter, 80 000-word manuscript completes in < 5 s on a typical laptop.
- **PERF-02:** `gen_full_pdf.py` over the same manuscript completes in < 60 s.
- **PERF-03:** `final_qa.py` with `--export-pages` at 200 dpi on a 300-page PDF completes in < 120 s.

### 4.2 Encoding / Internationalisation
- **I18N-01:** Japanese / CJK content in chapters passes scan without crash (but banned-word hits may be zero — acceptable).
- **I18N-02:** smart quotes, en dashes, em dashes, ellipsis all counted correctly.
- **I18N-03:** BOM-prefixed UTF-8 files are read correctly.

### 4.3 Resilience
- **RES-01:** binary file dropped in `01-manuscript/` with `.md` extension: scanner emits a best-effort read (`errors="replace"`) and proceeds.
- **RES-02:** extremely long single line (>1 MB) does not cause memory blow-up.
- **RES-03:** file with Windows CRLF line endings analysed identically to LF version.

### 4.4 Determinism
- **DET-01:** running `run_scan.py --json` twice on the same input produces byte-identical output.
- **DET-02:** running `gen_full_pdf.py` twice produces PDFs with identical page counts and body text (PDF bytes may differ due to XObject IDs — verify text layer with `fitz`).

### 4.5 Security-ish
- **SEC-01:** `md_inline_to_html` escapes `<`, `>`, `&` so reportlab does not execute embedded tags.
- **SEC-02:** `create_review_checklist.py` with `project_name` containing `{{BOOK_TITLE}}` literally — verify it is substituted only once (no infinite loop).
- **SEC-03:** no script writes outside the supplied destination path (`init_book_project` writes only under `parent / project_name`).

---

## 5. Test Data Fixtures

Provide these fixtures under `tests/fixtures/`:

- `tiny_manuscript/` — 1 chapter, 3 paragraphs, clean.
- `dirty_manuscript/` — 1 chapter with each violation type at least once.
- `large_manuscript/` — 10 chapters, ~8 000 words each, procedurally generated.
- `unicode_manuscript/` — 1 chapter with CJK + emoji + smart quotes.
- `fonts_available/` — EB Garamond TTFs copied from Google Fonts.
- `fonts_missing/` — empty folder.
- `scan_config_override.json` — `{ "banned_words": ["foobar"], "targets": { "sentence_std_min": 0 } }`.
- `good_pdf/` and `bad_pdf/` — pre-generated PDFs for `final_qa.py` tests.
- `master_checklists/` — a copy of the shipped `Review Checklists/` folder.

Fixtures are bootstrapped by a `conftest.py` or a `tests/fixtures/make_fixtures.py` helper.

---

## 6. Coverage Matrix

| Script | H cases | E cases | N cases | System scenarios hitting it |
|--------|---------|---------|---------|-----------------------------|
| init_book_project.py | 10 | 6 | 5 | SYS-01, SYS-02, SYS-07 |
| create_tasklist.py | 10 | 3 | 1 | SYS-01, SYS-06 |
| update_tasklist.py | 8 | 6 | 5 | SYS-06 |
| run_scan.py | 24 | 11 | 11 | SYS-03, SYS-08, SYS-09, SYS-11 |
| create_review_checklist.py | 8 | 4 | 0 | SYS-01, SYS-12 |
| gen_full_pdf.py | 20 | 9 | 14 | SYS-04, SYS-07, SYS-09, SYS-10 |
| gen_preview.py | 3 | 3 | 1 | SYS-04 |
| final_qa.py | 10 | 6 | 5 | SYS-05, SYS-09 |

**Green bar** = every H case passing, every N case returning the documented exit code, and all 12 SYS scenarios completing end-to-end.

---

## 7. Execution Harness (Recommended)

- **Framework:** `pytest` with `pytest-subprocess` (or `subprocess.run(...)`) for CLI tests.
- **PDF inspection:** `pymupdf` (`fitz`) to parse output PDFs.
- **Excel inspection:** `openpyxl.load_workbook`.
- **Fixture isolation:** each test uses `tmp_path`; never write to the real project.
- **Marks:**
  - `@pytest.mark.system` for SYS scenarios.
  - `@pytest.mark.perf` for PERF scenarios — gated behind `--run-perf`.
  - `@pytest.mark.requires_fonts` / `@pytest.mark.requires_reportlab` / `@pytest.mark.requires_pymupdf` for tests that need external deps; `skipif` when absent.

### Suggested layout

```
tests/
  TEST_SCENARIOS.md            # this file
  conftest.py                  # shared fixtures
  fixtures/                    # test data
  system/
    test_sys01_bootstrap.py
    test_sys02_idempotent.py
    ...
  unit/
    test_init_book_project.py
    test_create_tasklist.py
    test_update_tasklist.py
    test_run_scan.py
    test_create_review_checklist.py
    test_gen_full_pdf.py
    test_gen_preview.py
    test_final_qa.py
  perf/
    test_perf.py
```

---

*Version 1.0 — initial scenario catalogue. Add new scenarios next to the matching section and bump the version. Every fixed bug deserves at least one new negative-case scenario.*
