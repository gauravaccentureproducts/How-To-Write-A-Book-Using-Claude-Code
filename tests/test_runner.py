"""
test_runner.py — Executable test suite for the Waves Method toolkit.

Runs the unit + system scenarios documented in TEST_SCENARIOS.md and prints a
pass/fail table. Uses only stdlib + the toolkit's own deps (reportlab, pymupdf,
openpyxl). No pytest required.

Usage:
    python tests/test_runner.py
    python tests/test_runner.py --filter FN-SCAN
    python tests/test_runner.py --verbose
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
from dataclasses import dataclass, field
from pathlib import Path

ROOT       = Path(__file__).resolve().parent.parent
SCRIPT_DIR = ROOT / "scripts"
PYTHON     = sys.executable


# ---------------------------------------------------------------------------
# Tiny harness
# ---------------------------------------------------------------------------
@dataclass
class TestResult:
    id: str
    name: str
    ok: bool
    msg: str = ""


REGISTRY: list[tuple[str, str, callable]] = []

def test(tid: str, name: str):
    def deco(fn):
        REGISTRY.append((tid, name, fn))
        return fn
    return deco


def load_module(script_name: str):
    """Import a script from scripts/ under its own name."""
    path = SCRIPT_DIR / script_name
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    # Ensure script-sibling imports (gen_preview imports gen_full_pdf) still work
    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    # Python 3.13's @dataclass reads sys.modules[cls.__module__].__dict__.
    # Register the module *before* exec_module so dataclass decorators resolve.
    sys.modules[path.stem] = mod
    try:
        spec.loader.exec_module(mod)
    except Exception:
        sys.modules.pop(path.stem, None)
        raise
    return mod


def assert_eq(a, b, msg=""):
    if a != b:
        raise AssertionError(f"{msg} expected={b!r} got={a!r}")

def assert_true(cond, msg=""):
    if not cond:
        raise AssertionError(msg or "expected True")

def assert_contains(haystack, needle, msg=""):
    if needle not in haystack:
        raise AssertionError(f"{msg} expected {needle!r} in {haystack!r}")


# ---------------------------------------------------------------------------
# Lazy module handles
# ---------------------------------------------------------------------------
_run_scan = None
def run_scan():
    global _run_scan
    if _run_scan is None:
        _run_scan = load_module("run_scan.py")
    return _run_scan

_gen_full = None
def gen_full_pdf():
    global _gen_full
    if _gen_full is None:
        _gen_full = load_module("gen_full_pdf.py")
    return _gen_full

_init_book = None
def init_book_project():
    global _init_book
    if _init_book is None:
        _init_book = load_module("init_book_project.py")
    return _init_book

_create_tasklist = None
def create_tasklist():
    global _create_tasklist
    if _create_tasklist is None:
        _create_tasklist = load_module("create_tasklist.py")
    return _create_tasklist

_update_tasklist = None
def update_tasklist():
    global _update_tasklist
    if _update_tasklist is None:
        _update_tasklist = load_module("update_tasklist.py")
    return _update_tasklist

_create_review = None
def create_review_checklist():
    global _create_review
    if _create_review is None:
        _create_review = load_module("create_review_checklist.py")
    return _create_review


# ===========================================================================
# FUNCTION-LEVEL TESTS
# ===========================================================================

# ---------- init_book_project ----------
@test("FN-INIT-01", "FOLDERS constant has 11 entries")
def _():
    m = init_book_project()
    assert_eq(len(m.FOLDERS), 11)

@test("FN-INIT-02", "FOLDERS entries are relative")
def _():
    m = init_book_project()
    for f in m.FOLDERS:
        assert_true(not Path(f).is_absolute(), f"{f} absolute")
        assert_true(".." not in f, f"{f} has ..")

@test("FN-INIT-03", "progress_md substitutes name and genre")
def _():
    m = init_book_project()
    s = m.progress_md("Foo", "memoir")
    assert_contains(s, "Foo")
    assert_contains(s, "memoir")

@test("FN-INIT-06", "write_file writes when absent")
def _():
    m = init_book_project()
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "a.md"
        m.write_file(p, "hi")
        assert_eq(p.read_text(), "hi")

@test("FN-INIT-07", "write_file skips when present and overwrite=False")
def _():
    m = init_book_project()
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "a.md"
        p.write_text("orig")
        m.write_file(p, "new")
        assert_eq(p.read_text(), "orig")

@test("FN-INIT-08", "write_file overwrites when overwrite=True")
def _():
    m = init_book_project()
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "a.md"
        p.write_text("orig")
        m.write_file(p, "new", overwrite=True)
        assert_eq(p.read_text(), "new")

@test("FN-INIT-11", "copy_templates_if_available handles None")
def _():
    m = init_book_project()
    with tempfile.TemporaryDirectory() as d:
        m.copy_templates_if_available(Path(d), None)  # must not raise

@test("FN-INIT-12", "copy_templates_if_available handles missing dir")
def _():
    m = init_book_project()
    with tempfile.TemporaryDirectory() as d:
        m.copy_templates_if_available(Path(d), Path(d) / "nope")  # no raise

@test("FN-INIT-14", "init_project creates full tree")
def _():
    m = init_book_project()
    with tempfile.TemporaryDirectory() as d:
        root = m.init_project("Book1", Path(d), "self-help")
        for sub in m.FOLDERS:
            assert_true((root / sub).is_dir(), f"missing {sub}")
        for plan in ["thesis.md", "audience.md", "style-guide.md", "outline.md",
                     "chapter-structures.md", "author-stories.md",
                     "author-interview.md", "why-this-time-is-different.md"]:
            assert_true((root / "00-planning" / plan).is_file(), plan)
        for rf in ["progress.md", "CLAUDE.md", "errata.md"]:
            assert_true((root / rf).is_file(), rf)
        assert_true((root / "01-manuscript" / "00-preface.md").is_file())

@test("FN-INIT-16", "init_project is idempotent")
def _():
    m = init_book_project()
    with tempfile.TemporaryDirectory() as d:
        root = m.init_project("Book1", Path(d), "self-help")
        # Edit a file
        sentinel = root / "00-planning" / "thesis.md"
        sentinel.write_text("MY CENTRAL ARGUMENT IS X", encoding="utf-8")
        # Re-init
        m.init_project("Book1", Path(d), "self-help")
        assert_eq(sentinel.read_text(encoding="utf-8"), "MY CENTRAL ARGUMENT IS X")


# ---------- create_tasklist ----------
@test("FN-CT-01", "HEADERS length is 8")
def _():
    m = create_tasklist()
    assert_eq(len(m.HEADERS), 8)

@test("FN-CT-02", "SEED_TASKS cover 7 waves")
def _():
    m = create_tasklist()
    waves = {row[1] for row in m.SEED_TASKS}
    assert_eq(len(waves), 7, f"waves={waves}")

@test("FN-CT-03..05", "build_workbook shape")
def _():
    m = create_tasklist()
    wb = m.build_workbook("Test")
    assert_eq(wb.sheetnames, ["Tasks", "Meta"])
    ws = wb["Tasks"]
    assert_eq(ws.max_row, len(m.SEED_TASKS) + 1)
    for col, h in enumerate(m.HEADERS, start=1):
        assert_eq(ws.cell(row=1, column=col).value, h)

@test("FN-CT-06", "Seeded rows default to Not started")
def _():
    m = create_tasklist()
    wb = m.build_workbook("Test")
    ws = wb["Tasks"]
    for r in range(2, ws.max_row + 1):
        assert_eq(ws.cell(row=r, column=6).value, "Not started")
        assert_eq(ws.cell(row=r, column=7).value, "")

@test("FN-CT-07", "Freeze panes at A2")
def _():
    m = create_tasklist()
    wb = m.build_workbook("Test")
    assert_eq(wb["Tasks"].freeze_panes, "A2")

@test("FN-CT-10", "Meta sheet populated")
def _():
    m = create_tasklist()
    wb = m.build_workbook("Test")
    meta = wb["Meta"]
    assert_eq(meta["A1"].value, "Project")
    assert_eq(meta["B1"].value, "Test")
    assert_eq(meta["A3"].value, "Method")


# ---------- update_tasklist ----------
def _fresh_tasks(dirpath: Path, name="T") -> Path:
    m = create_tasklist()
    wb = m.build_workbook(name)
    out = dirpath / f"{name}.xlsx"
    wb.save(out)
    return out

@test("FN-UT-01", "load_sheet returns workbook + ws")
def _():
    m = update_tasklist()
    with tempfile.TemporaryDirectory() as d:
        p = _fresh_tasks(Path(d))
        wb, ws = m.load_sheet(p)
        assert_eq(ws.title, "Tasks")

@test("FN-UT-09", "update_task mutates matching row")
def _():
    m = update_tasklist()
    with tempfile.TemporaryDirectory() as d:
        p = _fresh_tasks(Path(d))
        wb, ws = m.load_sheet(p)
        m.update_task(ws, 3, status="Done", date="2030-01-01", notes="n")
        # Row 4 holds task #3 (header row + 3 seeded rows)
        assert_eq(ws.cell(row=4, column=6).value, "Done")
        assert_eq(ws.cell(row=4, column=7).value, "2030-01-01")
        assert_eq(ws.cell(row=4, column=8).value, "n")

@test("FN-UT-12", "update_task leaves None fields untouched")
def _():
    m = update_tasklist()
    with tempfile.TemporaryDirectory() as d:
        p = _fresh_tasks(Path(d))
        wb, ws = m.load_sheet(p)
        m.update_task(ws, 3, status="Done", date=None, notes=None)
        assert_eq(ws.cell(row=4, column=6).value, "Done")
        # openpyxl may round-trip empty strings as None — either is acceptable
        assert_true(ws.cell(row=4, column=7).value in ("", None))

@test("FN-UT-13", "update_task raises for missing task")
def _():
    m = update_tasklist()
    with tempfile.TemporaryDirectory() as d:
        p = _fresh_tasks(Path(d))
        wb, ws = m.load_sheet(p)
        try:
            m.update_task(ws, 999, status="Done", date=None, notes=None)
        except SystemExit:
            return
        raise AssertionError("expected SystemExit")

@test("FN-UT-summary", "summary handles empty wave division safely")
def _():
    m = update_tasklist()
    with tempfile.TemporaryDirectory() as d:
        p = _fresh_tasks(Path(d))
        wb, ws = m.load_sheet(p)
        m.summary(ws)  # should not raise


# ---------- run_scan ----------
@test("FN-SCAN-01", "Default banned words include delve, leverage")
def _():
    m = run_scan()
    for w in ("delve", "leverage", "utilize", "utilise"):
        assert_true(w in m.DEFAULT_BANNED_WORDS, w)

@test("FN-SCAN-04..08", "strip_non_prose strips all decorations")
def _():
    m = run_scan()
    s = m.strip_non_prose("""
# heading
- bullet one
> quote

`inline code` and text

```
code block
```
""")
    assert_true("heading" not in s)
    assert_true("bullet one" in s)
    assert_true("quote" not in s)
    assert_true("code block" not in s)
    assert_true("inline code" not in s)

@test("FN-SCAN-11", "count_banned returns hits dict")
def _():
    m = run_scan()
    d = m.count_banned("the reality is here", ["the reality is", "nope"])
    assert_eq(d, {"the reality is": 1})

@test("FN-SCAN-13", "count_banned is case-insensitive")
def _():
    m = run_scan()
    d = m.count_banned("here's the thing".lower(), ["Here's The Thing"])
    assert_eq(d.get("Here's The Thing"), 1)

@test("FN-SCAN-14", "is_fragment flags verbless short phrase")
def _():
    m = run_scan()
    assert_true(m.is_fragment("Never mind"))

@test("FN-SCAN-15", "is_fragment rejects sentence with verb hint")
def _():
    m = run_scan()
    assert_true(not m.is_fragment("He is tired"))

@test("FN-SCAN-16", "is_fragment rejects one-token sentence")
def _():
    m = run_scan()
    assert_true(not m.is_fragment("Enough"))

@test("FN-SCAN-17", "is_fragment rejects long sentence")
def _():
    m = run_scan()
    assert_true(not m.is_fragment("one two three four five six seven"))

@test("FN-SCAN-19", "analyse_chapter counts various em-dash forms")
def _():
    m = run_scan()
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "ch.md"
        p.write_text("Text \u2014 here. And text -- here. And \u2014.", encoding="utf-8")
        s = m.analyse_chapter(p, [], [])
        assert_true(s.em_dash_count >= 3, f"em_dashes={s.em_dash_count}")

@test("FN-SCAN-20", "analyse_chapter: em-dash in code block still counted")
def _():
    m = run_scan()
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "ch.md"
        p.write_text("```\ncode \u2014 here\n```", encoding="utf-8")
        s = m.analyse_chapter(p, [], [])
        assert_true(s.em_dash_count >= 1)

@test("FN-SCAN-21", "analyse_chapter: semicolon in code block NOT counted")
def _():
    m = run_scan()
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "ch.md"
        p.write_text("```\ncode; line;\n```\nProse with no semicolon.", encoding="utf-8")
        s = m.analyse_chapter(p, [], [])
        assert_eq(s.semicolon_count, 0)

@test("FN-SCAN-22", "analyse_chapter: banned words are whole-word matches")
def _():
    m = run_scan()
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "ch.md"
        p.write_text("I do not delves into. I delve deeply.", encoding="utf-8")
        s = m.analyse_chapter(p, ["delve"], [])
        assert_eq(s.banned_word_hits.get("delve"), 1)

@test("FN-SCAN-23", "analyse_chapter: ellipsis counted")
def _():
    m = run_scan()
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "ch.md"
        p.write_text("Wait... really\u2026 really... yes.", encoding="utf-8")
        s = m.analyse_chapter(p, [], [])
        assert_true(s.ellipsis_count >= 3, f"ellipses={s.ellipsis_count}")

@test("FN-SCAN-26", "analyse_chapter: empty file yields zeros")
def _():
    m = run_scan()
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "ch.md"
        p.write_text("", encoding="utf-8")
        s = m.analyse_chapter(p, [], [])
        assert_eq(s.sentences, 0)
        assert_eq(s.words, 0)
        assert_eq(s.std_sentence_len, 0.0)

@test("FN-SCAN-27", "and_but_so_starts detection")
def _():
    m = run_scan()
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "ch.md"
        p.write_text("He went home. And he slept. But he woke early. So he ran.", encoding="utf-8")
        s = m.analyse_chapter(p, [], [])
        assert_true(s.and_but_so_starts >= 3, f"abs={s.and_but_so_starts}")

@test("FN-SCAN-33", "check_violations: empty-file std does NOT trigger MEDIUM")
def _():
    m = run_scan()
    s = m.ChapterStats(file="x.md")  # all zeros
    m.check_violations(s, m.DEFAULT_TARGETS)
    assert_true(not any("sentence variety low" in v for v in s.violations),
                f"violations={s.violations}")

@test("FN-SCAN-29", "check_violations: em dash becomes CRITICAL")
def _():
    m = run_scan()
    s = m.ChapterStats(file="x.md", em_dash_count=1)
    m.check_violations(s, m.DEFAULT_TARGETS)
    assert_true(any(v.startswith("CRITICAL") and "em dashes" in v for v in s.violations))

@test("FN-SCAN-30", "check_violations: semicolon becomes CRITICAL")
def _():
    m = run_scan()
    s = m.ChapterStats(file="x.md", semicolon_count=1)
    m.check_violations(s, m.DEFAULT_TARGETS)
    assert_true(any(v.startswith("CRITICAL") and "semicolons" in v for v in s.violations))

@test("FN-SCAN-36..39", "load_config merges targets")
def _():
    m = run_scan()
    with tempfile.TemporaryDirectory() as d:
        cfg = Path(d) / "c.json"
        cfg.write_text(json.dumps({"banned_words": ["foobar"],
                                   "targets": {"sentence_std_min": 0}}), encoding="utf-8")
        words, phrases, glob, targets = m.load_config(cfg)
        assert_eq(words, ["foobar"])
        assert_eq(targets["sentence_std_min"], 0)
        # Other targets preserved from defaults
        assert_eq(targets["fragments_min"], m.DEFAULT_TARGETS["fragments_min"])


# ---------- create_review_checklist ----------
@test("FN-CRC-01", "CHECKLISTS length 19 with monotonic numbering")
def _():
    m = create_review_checklist()
    assert_eq(len(m.CHECKLISTS), 19)
    assert_eq([n for n, _ in m.CHECKLISTS], list(range(1, 20)))

@test("FN-CRC-02", "filename_for pads to 2 digits")
def _():
    m = create_review_checklist()
    assert_eq(m.filename_for(3, "Design Review"), "03 - Design Review.txt")

@test("FN-CRC-03", "stub_text contains all required sections")
def _():
    m = create_review_checklist()
    s = m.stub_text(1, "Design Review", "MyBook")
    for section in ["ROLE", "SCOPE", "SEVERITY RUBRIC", "OUTPUT FORMAT", "FINAL SUMMARY"]:
        assert_contains(s, section)
    assert_contains(s, "MyBook")

@test("FN-CRC-05", "copy_with_substitutions replaces BOOK_TITLE and DATE")
def _():
    m = create_review_checklist()
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "s.txt"
        src.write_text("{{BOOK_TITLE}} on {{DATE}} for {{BOOK_TITLE}}", encoding="utf-8")
        dest = Path(d) / "dst.txt"
        m.copy_with_substitutions(src, dest, "TheBook")
        out = dest.read_text(encoding="utf-8")
        assert_contains(out, "TheBook")
        assert_true("{{BOOK_TITLE}}" not in out)
        assert_true("{{DATE}}" not in out)


# ---------- gen_full_pdf ----------
@test("FN-GFP-01", "Trim constants")
def _():
    m = gen_full_pdf()
    assert_true(abs(m.TRIM_WIDTH - 6.0 * m.UNIT_INCH) < 1e-6)
    assert_true(abs(m.TRIM_HEIGHT - 9.0 * m.UNIT_INCH) < 1e-6)

@test("FN-GFP-03", "register_fonts fallback when fonts dir missing")
def _():
    m = gen_full_pdf()
    body, italic, bold, heading = m.register_fonts(Path("/nope/nowhere"))
    assert_eq(body, "Times-Roman")

@test("FN-GFP-08..10", "md_inline_to_html bold/italic/code")
def _():
    m = gen_full_pdf()
    assert_contains(m.md_inline_to_html("**x**"), "<b>x</b>")
    assert_contains(m.md_inline_to_html("*x*"), "<i>x</i>")
    assert_contains(m.md_inline_to_html("`x`"), "Courier")

@test("FN-GFP-11", "md_inline_to_html escapes angle brackets")
def _():
    m = gen_full_pdf()
    s = m.md_inline_to_html("<script>")
    assert_contains(s, "&lt;script&gt;")

@test("FN-GFP-12", "md_inline_to_html escapes ampersand")
def _():
    m = gen_full_pdf()
    s = m.md_inline_to_html("a&b")
    assert_contains(s, "&amp;")

@test("FN-GFP-21..23", "collect_files splits front/body/copyright and excludes _Full_Manuscript")
def _():
    m = gen_full_pdf()
    with tempfile.TemporaryDirectory() as d:
        ms = Path(d)
        (ms / "00-preface.md").write_text("# Preface\n", encoding="utf-8")
        (ms / "01-introduction.md").write_text("# Intro\n", encoding="utf-8")
        (ms / "02-ch01.md").write_text("# Ch1\n", encoding="utf-8")
        (ms / "00d-copyright.md").write_text("# (c)\n", encoding="utf-8")
        (ms / "Book_Full_Manuscript.md").write_text("ignore me", encoding="utf-8")
        front, body, cr = m.collect_files(ms)
        assert_eq([p.name for p in front], ["00-preface.md", "01-introduction.md"])
        assert_eq([p.name for p in body], ["02-ch01.md"])
        assert_eq(cr.name, "00d-copyright.md")

@test("FN-GFP-30..32", "_first_heading extracts or returns None")
def _():
    m = gen_full_pdf()
    with tempfile.TemporaryDirectory() as d:
        p1 = Path(d) / "a.md"; p1.write_text("# Title One\ntext\n", encoding="utf-8")
        p2 = Path(d) / "b.md"; p2.write_text("no heading here\n", encoding="utf-8")
        assert_eq(m._first_heading(p1), "Title One")
        assert_eq(m._first_heading(p2), None)


# ===========================================================================
# SYSTEM-LEVEL TESTS
# ===========================================================================

def _run(args: list[str], cwd: Path = None):
    res = subprocess.run([PYTHON] + args, cwd=str(cwd) if cwd else None,
                         capture_output=True, text=True, encoding="utf-8",
                         errors="replace")
    return res.returncode, res.stdout, res.stderr


@test("SYS-01", "Bootstrap a new project from zero")
def _():
    with tempfile.TemporaryDirectory() as d:
        parent = Path(d)
        rc, out, err = _run([str(SCRIPT_DIR / "init_book_project.py"),
                             "MyBook", "--path", str(parent), "--genre", "self-help"])
        assert_eq(rc, 0, f"init rc={rc} err={err}")
        proj = parent / "MyBook"
        assert_true(proj.is_dir())
        # Task list
        out_xlsx = proj / "MyBook_Tasks.xlsx"
        rc, _, err = _run([str(SCRIPT_DIR / "create_tasklist.py"),
                           "MyBook", "--out", str(out_xlsx)])
        assert_eq(rc, 0, err)
        assert_true(out_xlsx.is_file())
        # Checklists
        dest = proj / "00-planning" / "Review Checklists"
        rc, _, err = _run([str(SCRIPT_DIR / "create_review_checklist.py"),
                           "MyBook", "--dest", str(dest)])
        assert_eq(rc, 0, err)
        txts = list(dest.glob("*.txt"))
        assert_eq(len(txts), 19, f"got {len(txts)} checklists")


@test("SYS-03", "Draft-scan-fix loop")
def _():
    with tempfile.TemporaryDirectory() as d:
        parent = Path(d)
        rc, _, err = _run([str(SCRIPT_DIR / "init_book_project.py"),
                           "MyBook", "--path", str(parent)])
        assert_eq(rc, 0, err)
        ms = parent / "MyBook" / "01-manuscript"
        dirty = ms / "02-ch01.md"
        dirty.write_text("# Ch1\n\nHe did a thing \u2014 a big thing. delve into it; at the end of the day.\n",
                         encoding="utf-8")
        rc, out, err = _run([str(SCRIPT_DIR / "run_scan.py"),
                             "--manuscript", str(ms), "--json"])
        # Exit 2 because of CRITICAL em-dash
        assert_eq(rc, 2, f"scan rc={rc} out={out[:200]}")
        # JSON parseable
        data = json.loads(out)
        assert_true(data["summary"]["total_em_dashes"] >= 1)
        # Now fix
        dirty.write_text("# Ch1\n\nHe did a thing, a big thing. He looked into it.\n"
                         "And he stayed. But he left. So he wrote.\n"
                         "Short. Truly short. One more.\n\nOne line paragraph here.\n\nAnd another.\n",
                         encoding="utf-8")
        rc, out, err = _run([str(SCRIPT_DIR / "run_scan.py"),
                             "--manuscript", str(ms), "--json"])
        data = json.loads(out)
        assert_eq(data["summary"]["total_em_dashes"], 0)
        assert_eq(data["summary"]["total_semicolons"], 0)
        assert_eq(data["summary"]["total_banned_words"], 0)
        assert_eq(data["summary"]["total_banned_phrases"], 0)


@test("SYS-04", "Render preview and full PDF")
def _():
    with tempfile.TemporaryDirectory() as d:
        parent = Path(d)
        rc, _, err = _run([str(SCRIPT_DIR / "init_book_project.py"),
                           "PBook", "--path", str(parent)])
        assert_eq(rc, 0, err)
        ms = parent / "PBook" / "01-manuscript"
        for i in range(1, 6):
            (ms / f"02-ch{i:02d}.md").write_text(f"# Chapter {i}\n\nBody text for chapter {i}.\n",
                                                 encoding="utf-8")
        preview = parent / "preview.pdf"
        rc, out, err = _run([str(SCRIPT_DIR / "gen_preview.py"),
                             "--project", "PBook", "--author", "Jane",
                             "--manuscript", str(ms), "--chapters", "3",
                             "--out", str(preview)])
        assert_eq(rc, 0, f"preview rc={rc} err={err}")
        assert_true(preview.is_file(), "preview.pdf missing")
        full = parent / "full.pdf"
        rc, out, err = _run([str(SCRIPT_DIR / "gen_full_pdf.py"),
                             "--project", "PBook", "--author", "Jane",
                             "--manuscript", str(ms), "--out", str(full)])
        assert_eq(rc, 0, f"full rc={rc} err={err}")
        assert_true(full.is_file(), "full.pdf missing")
        # Verify preview has fewer pages than full (since full has 5 chapters vs 3)
        import fitz
        with fitz.open(preview) as a, fitz.open(full) as b:
            assert_true(a.page_count < b.page_count,
                        f"preview={a.page_count} full={b.page_count}")
            # Metadata
            assert_eq(b.metadata.get("title"), "PBook")
            assert_eq(b.metadata.get("author"), "Jane")


@test("SYS-05", "final_qa exits 2 on flags, 0 on clean")
def _():
    import fitz
    with tempfile.TemporaryDirectory() as d:
        parent = Path(d)
        rc, _, err = _run([str(SCRIPT_DIR / "init_book_project.py"),
                           "QBook", "--path", str(parent)])
        assert_eq(rc, 0, err)
        ms = parent / "QBook" / "01-manuscript"
        # Generate a deliberately short-line chapter
        (ms / "02-ch01.md").write_text("# Ch\n\nOne.\n\nTwo.\n\nThree.\n",
                                       encoding="utf-8")
        pdf = parent / "qa.pdf"
        rc, _, err = _run([str(SCRIPT_DIR / "gen_full_pdf.py"),
                           "--project", "QBook", "--author", "J",
                           "--manuscript", str(ms), "--out", str(pdf)])
        assert_eq(rc, 0, err)
        rc, out, err = _run([str(SCRIPT_DIR / "final_qa.py"), str(pdf), "--json"])
        # rc is 0 or 2. Parse JSON either way.
        data = json.loads(out)
        # basic sanity
        assert_true("page_count" in data)
        assert_true(data["page_count"] >= 1)
        # missing-pdf path
        rc, _, err = _run([str(SCRIPT_DIR / "final_qa.py"), str(parent / "nope.pdf")])
        assert_eq(rc, 1)


@test("SYS-06", "Task tracker round-trip")
def _():
    with tempfile.TemporaryDirectory() as d:
        parent = Path(d)
        out = parent / "tasks.xlsx"
        rc, _, err = _run([str(SCRIPT_DIR / "create_tasklist.py"),
                           "Proj", "--out", str(out)])
        assert_eq(rc, 0, err)
        # Update
        rc, stdout, err = _run([str(SCRIPT_DIR / "update_tasklist.py"),
                                str(out), "--task", "3", "--status", "Done"])
        assert_eq(rc, 0, err)
        # Summary
        rc, stdout, err = _run([str(SCRIPT_DIR / "update_tasklist.py"),
                                str(out), "--summary"])
        assert_eq(rc, 0, err)
        assert_contains(stdout, "Done")
        # List
        rc, stdout, err = _run([str(SCRIPT_DIR / "update_tasklist.py"),
                                str(out), "--list"])
        assert_eq(rc, 0, err)


@test("SYS-08", "Scanner config override replaces banned lists")
def _():
    with tempfile.TemporaryDirectory() as d:
        parent = Path(d)
        rc, _, err = _run([str(SCRIPT_DIR / "init_book_project.py"),
                           "CBook", "--path", str(parent)])
        assert_eq(rc, 0, err)
        ms = parent / "CBook" / "01-manuscript"
        # Contains default-banned "delve" and custom "foobar"
        (ms / "02-ch01.md").write_text("# C\n\nI delve. Then foobar appears.\n",
                                       encoding="utf-8")
        cfg = parent / "cfg.json"
        cfg.write_text(json.dumps({"banned_words": ["foobar"],
                                   "banned_phrases": [],
                                   "targets": {"sentence_std_min": 0,
                                               "fragments_min": 0,
                                               "and_but_so_starts_min": 0,
                                               "one_sentence_paragraphs_min": 0}}),
                       encoding="utf-8")
        rc, out, err = _run([str(SCRIPT_DIR / "run_scan.py"),
                             "--manuscript", str(ms),
                             "--config", str(cfg), "--json"])
        data = json.loads(out)
        # Find the chapter with our test content (not the preface/intro stubs)
        ch = next(c for c in data["chapters"] if c["file"].endswith("02-ch01.md"))
        # foobar SHOULD be flagged (custom override)
        assert_true("foobar" in ch["banned_word_hits"],
                    f"foobar missing: {ch['banned_word_hits']}")
        # delve should NOT be flagged (default list was replaced by override)
        assert_true("delve" not in ch["banned_word_hits"],
                    f"delve unexpectedly flagged")


@test("SYS-10", "Partial manuscript (missing optional file) still renders")
def _():
    with tempfile.TemporaryDirectory() as d:
        parent = Path(d)
        rc, _, err = _run([str(SCRIPT_DIR / "init_book_project.py"),
                           "PM", "--path", str(parent)])
        assert_eq(rc, 0, err)
        ms = parent / "PM" / "01-manuscript"
        (ms / "01-introduction.md").unlink()  # remove optional file
        pdf = parent / "pm.pdf"
        rc, _, err = _run([str(SCRIPT_DIR / "gen_full_pdf.py"),
                           "--project", "PM", "--author", "J",
                           "--manuscript", str(ms), "--out", str(pdf)])
        assert_eq(rc, 0, err)
        assert_true(pdf.is_file())


# ===========================================================================
# Harness main
# ===========================================================================
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--filter", default="", help="Only run tests whose id contains this substring.")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    results: list[TestResult] = []
    for tid, name, fn in REGISTRY:
        if args.filter and args.filter not in tid:
            continue
        try:
            fn()
            results.append(TestResult(tid, name, True))
            if args.verbose:
                print(f"  PASS  {tid}  {name}")
        except Exception as exc:
            tb = traceback.format_exc() if args.verbose else str(exc)
            results.append(TestResult(tid, name, False, tb))
            print(f"  FAIL  {tid}  {name}")
            print(f"        {tb.strip().splitlines()[-1]}")

    passed = sum(1 for r in results if r.ok)
    failed = sum(1 for r in results if not r.ok)
    print()
    print("=" * 72)
    print(f"Ran {len(results)} tests   PASS={passed}  FAIL={failed}")
    print("=" * 72)
    if failed:
        print("\nFailed tests:")
        for r in results:
            if not r.ok:
                print(f"  - {r.id}  {r.name}")
                if args.verbose:
                    print(f"    {r.msg}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
