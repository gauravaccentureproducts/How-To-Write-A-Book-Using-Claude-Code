"""
run_scan.py — Automated style guide scanner for a Waves Method book project.

Scans every chapter Markdown file in 01-manuscript/ and reports:
  - Em dash count, semicolon count
  - Banned words and phrases hits
  - Per-chapter sentence stats: count, mean/std length, min/max
  - Fragment count, And/But/So starts, one-sentence paragraphs, ellipsis count
  - Flags any chapter that misses anti-detection variety targets.

Usage:
    python run_scan.py                              # scans ./01-manuscript
    python run_scan.py --manuscript path/to/folder
    python run_scan.py --config scan_config.json    # override banned lists etc.
    python run_scan.py --json                       # machine-readable output

Config file (optional JSON):
    {
      "banned_words":   ["delve", "leverage", ...],
      "banned_phrases": ["here's the thing", ...],
      "manuscript_glob": "*.md",
      "targets": {
        "sentence_std_min": 8.0,
        "fragments_min": 3,
        "and_but_so_starts_min": 3,
        "one_sentence_paragraphs_min": 2
      }
    }
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

# Ensure Unicode output works on Windows consoles whose default code page
# (e.g. CP932, CP1252) cannot encode em-dashes, smart quotes, or CJK text.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass


# ----------------------------------------------------------------------------
# Defaults
# ----------------------------------------------------------------------------
DEFAULT_BANNED_WORDS = [
    "delve", "leverage", "robust", "utilise", "utilize", "holistic",
    "seamless", "vibrant", "unlock", "unleash", "tapestry", "landscape",
    "realm", "journey", "navigate", "empower", "foster", "cultivate",
    "embark", "myriad", "plethora", "meticulous", "quintessential",
    "paramount", "endeavor", "endeavour", "pivotal", "intricate",
    "multifaceted", "resonate", "dive into", "dive deep",
]

DEFAULT_BANNED_PHRASES = [
    "here's the thing", "the reality is", "at the end of the day",
    "in the age of", "if you just", "it's important to note",
    "in today's world", "let's dive in", "in this article", "in this chapter we will",
    "let's be honest", "make no mistake", "it goes without saying",
    "a wealth of", "a myriad of", "a plethora of", "the fact of the matter",
    "in a world where", "navigating the complex",
]

DEFAULT_TARGETS = {
    "sentence_std_min": 8.0,
    "fragments_min": 3,
    "and_but_so_starts_min": 3,
    "one_sentence_paragraphs_min": 2,
}


# ----------------------------------------------------------------------------
# Data model
# ----------------------------------------------------------------------------
@dataclass
class ChapterStats:
    file: str
    words: int = 0
    sentences: int = 0
    mean_sentence_len: float = 0.0
    std_sentence_len: float = 0.0
    min_sentence_len: int = 0
    max_sentence_len: int = 0
    fragments: int = 0
    and_but_so_starts: int = 0
    one_sentence_paragraphs: int = 0
    ellipsis_count: int = 0
    em_dash_count: int = 0
    semicolon_count: int = 0
    banned_word_hits: dict[str, int] = field(default_factory=dict)
    banned_phrase_hits: dict[str, int] = field(default_factory=dict)
    unsourced_percentages: list[str] = field(default_factory=list)
    violations: list[str] = field(default_factory=list)


@dataclass
class ManuscriptStats:
    chapters: list[ChapterStats] = field(default_factory=list)

    @property
    def total_em_dashes(self) -> int:
        return sum(c.em_dash_count for c in self.chapters)

    @property
    def total_semicolons(self) -> int:
        return sum(c.semicolon_count for c in self.chapters)

    @property
    def total_banned_words(self) -> int:
        return sum(sum(c.banned_word_hits.values()) for c in self.chapters)

    @property
    def total_banned_phrases(self) -> int:
        return sum(sum(c.banned_phrase_hits.values()) for c in self.chapters)

    @property
    def total_words(self) -> int:
        return sum(c.words for c in self.chapters)


# ----------------------------------------------------------------------------
# Scanner helpers
# ----------------------------------------------------------------------------
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"'])")
WORD_RE = re.compile(r"\b[\w'-]+\b")
PARAGRAPH_SPLIT_RE = re.compile(r"\n\s*\n")
CODE_BLOCK_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`]*`")
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s.*$", re.MULTILINE)
LIST_MARKER_RE = re.compile(r"^\s*([-*+]|\d+\.)\s+", re.MULTILINE)
BLOCKQUOTE_RE = re.compile(r"^\s*>.*$", re.MULTILINE)

# ----------------------------------------------------------------------------
# Unsourced-percentage detector (GATE-E, Checklist 17)
# ----------------------------------------------------------------------------
# A round-number percentage ("47%", "70 percent") with no nearby source or
# qualifying phrase is a red flag in nonfiction. See Review Checklists/17.
ROUND_PCT_RE = re.compile(r"\b\d{1,3}(?:\.\d+)?\s*(?:%|percent\b)", re.I)

# Whitelist patterns: a match within the context window means the percentage
# is legitimate (anecdote, pedagogical example, range, weight, dollar anchor,
# or already sourced).
_ANECDOTE_RE = re.compile(
    r"\b(i |my |i'?ve |i'?m |we |he |she |his |her |their friend|our )",
    re.I,
)
_PEDAGOGICAL_RE = re.compile(
    r"\b(for example|for instance|suppose|imagine|let'?s say|"
    r"say you|if you|pretend|hypothetical|anchoring|bias)\b",
    re.I,
)
_RANGE_RE = re.compile(r"\b\d+\s*[-\u2013]\s*\d+\s*(?:%|percent)", re.I)
_WEIGHT_RE = re.compile(r"\(\s*\d{1,3}(?:\.\d+)?\s*%\s*\)")
_DOLLAR_ANCHOR_RE = re.compile(r"\$[0-9][0-9,]*")
# A legitimate source is: a 4-digit year, "according to <Name>", or a
# recognised institution/researcher name. Generic words like "study",
# "research", or "data" by themselves do NOT count — "studies show X%"
# is exactly the vague claim the GATE-E check is trying to catch.
_SOURCE_RE = re.compile(
    r"\b(19|20)\d{2}\b"
    r"|\baccording to\s+[A-Z]"
    r"|\bDALBAR\b|\bMorningstar\b|\bS&P\b|\bCRSP\b|\bFed\b|\bBLS\b"
    r"|\bOECD\b|\bIMF\b|\bPew\b|\bGallup\b|\bGartner\b|\bIPCC\b|\bCDC\b"
    r"|\bNBER\b|\bQJE\b|\bJournal\s+of\s+[A-Z]",
)


def detect_unsourced_percentages(prose: str) -> list[str]:
    """Return a list of snippet strings where a round-number percentage
    appears without a nearby source or qualifying phrase."""
    hits: list[str] = []
    for m in ROUND_PCT_RE.finditer(prose):
        start = max(0, m.start() - 400)
        end = min(len(prose), m.end() + 200)
        window = prose[start:end]
        if _RANGE_RE.search(window):
            continue
        if _WEIGHT_RE.search(window):
            continue
        if _ANECDOTE_RE.search(window):
            continue
        if _PEDAGOGICAL_RE.search(window):
            continue
        if _DOLLAR_ANCHOR_RE.search(window):
            continue
        if _SOURCE_RE.search(window):
            continue
        # Keep a short snippet for reporting
        snippet_start = max(0, m.start() - 60)
        snippet_end = min(len(prose), m.end() + 60)
        snippet = prose[snippet_start:snippet_end].replace("\n", " ").strip()
        hits.append(snippet)
    return hits


def strip_non_prose(text: str) -> str:
    """Remove code blocks, inline code, headings, bullets, and blockquotes
    so the scanner only analyses prose."""
    text = CODE_BLOCK_RE.sub(" ", text)
    text = INLINE_CODE_RE.sub(" ", text)
    text = HEADING_RE.sub("", text)
    text = LIST_MARKER_RE.sub("", text)
    text = BLOCKQUOTE_RE.sub("", text)
    return text


def count_banned(text_lower: str, patterns: Iterable[str]) -> dict[str, int]:
    hits: dict[str, int] = {}
    for p in patterns:
        n = text_lower.count(p.lower())
        if n:
            hits[p] = n
    return hits


def is_fragment(sentence: str) -> bool:
    """Heuristic: very short sentence with no verb-like token."""
    tokens = WORD_RE.findall(sentence)
    if len(tokens) < 2:
        return False
    if len(tokens) > 6:
        return False
    # No standard verb indicator — approximate
    text = sentence.lower()
    verb_hints = (
        " is ", " are ", " was ", " were ", " be ", " been ", " being ",
        " do ", " does ", " did ", " have ", " has ", " had ",
        " go ", " went ", " goes ", " run ", " ran ", " sat ",
        " said ", " saw ", " see ", " think ", " thought ",
    )
    if any(v in f" {text} " for v in verb_hints):
        return False
    return True


def analyse_chapter(path: Path, banned_words: list[str],
                    banned_phrases: list[str]) -> ChapterStats:
    raw = path.read_text(encoding="utf-8", errors="replace")
    prose = strip_non_prose(raw)

    stats = ChapterStats(file=str(path))

    # Raw counts (em dash and semicolon scanned on original so we catch everywhere)
    stats.em_dash_count = raw.count("\u2014") + raw.count("—")
    # Also check double hyphen used as em-dash
    stats.em_dash_count += len(re.findall(r"(?<!-)--(?!-)", raw))
    stats.semicolon_count = prose.count(";")

    # Banned lists (case-insensitive, on prose only)
    lowered = prose.lower()
    # banned words must be whole-word matches
    word_hits: dict[str, int] = {}
    for w in banned_words:
        n = len(re.findall(rf"\b{re.escape(w.lower())}\b", lowered))
        if n:
            word_hits[w] = n
    stats.banned_word_hits = word_hits
    stats.banned_phrase_hits = count_banned(lowered, banned_phrases)

    # Ellipsis
    stats.ellipsis_count = prose.count("…") + len(re.findall(r"\.{3,}", prose))

    # Sentence segmentation
    sentences: list[str] = []
    for para in PARAGRAPH_SPLIT_RE.split(prose):
        para = para.strip()
        if not para:
            continue
        parts = SENTENCE_SPLIT_RE.split(para)
        sentences.extend(s.strip() for s in parts if s.strip())

    stats.sentences = len(sentences)
    lengths = [len(WORD_RE.findall(s)) for s in sentences]
    stats.words = sum(lengths)
    if lengths:
        mean = sum(lengths) / len(lengths)
        stats.mean_sentence_len = mean
        var = sum((x - mean) ** 2 for x in lengths) / len(lengths)
        stats.std_sentence_len = math.sqrt(var)
        stats.min_sentence_len = min(lengths)
        stats.max_sentence_len = max(lengths)

    stats.fragments = sum(1 for s in sentences if is_fragment(s))
    stats.and_but_so_starts = sum(
        1 for s in sentences if re.match(r"^(And|But|So)\b", s)
    )

    # One-sentence paragraphs
    osp = 0
    for para in PARAGRAPH_SPLIT_RE.split(prose):
        para = para.strip()
        if not para:
            continue
        parts = [p.strip() for p in SENTENCE_SPLIT_RE.split(para) if p.strip()]
        if len(parts) == 1:
            osp += 1
    stats.one_sentence_paragraphs = osp

    # Unsourced round-number percentages (GATE-E)
    stats.unsourced_percentages = detect_unsourced_percentages(prose)
    return stats


def check_violations(stats: ChapterStats, targets: dict) -> None:
    if stats.em_dash_count > 0:
        stats.violations.append(f"CRITICAL: {stats.em_dash_count} em dashes found")
    if stats.semicolon_count > 0:
        stats.violations.append(f"CRITICAL: {stats.semicolon_count} semicolons found")
    if stats.banned_word_hits:
        stats.violations.append(
            f"HIGH: banned words — {sum(stats.banned_word_hits.values())} hits "
            f"({', '.join(stats.banned_word_hits)})"
        )
    if stats.banned_phrase_hits:
        stats.violations.append(
            f"HIGH: banned phrases — {sum(stats.banned_phrase_hits.values())} hits "
            f"({', '.join(stats.banned_phrase_hits)})"
        )
    if stats.std_sentence_len and stats.std_sentence_len < targets["sentence_std_min"]:
        stats.violations.append(
            f"MEDIUM: sentence variety low — std={stats.std_sentence_len:.1f} "
            f"< {targets['sentence_std_min']}"
        )
    if stats.fragments < targets["fragments_min"]:
        stats.violations.append(
            f"MEDIUM: only {stats.fragments} fragments "
            f"(target >= {targets['fragments_min']})"
        )
    if stats.and_but_so_starts < targets["and_but_so_starts_min"]:
        stats.violations.append(
            f"MEDIUM: only {stats.and_but_so_starts} And/But/So starts "
            f"(target >= {targets['and_but_so_starts_min']})"
        )
    if stats.one_sentence_paragraphs < targets["one_sentence_paragraphs_min"]:
        stats.violations.append(
            f"LOW: only {stats.one_sentence_paragraphs} one-sentence paragraphs"
        )
    if stats.unsourced_percentages:
        stats.violations.append(
            f"HIGH: {len(stats.unsourced_percentages)} unsourced round-number "
            f"percentages (GATE-E: add citation or soften language)"
        )


def load_config(path: Path | None) -> tuple[list[str], list[str], str, dict]:
    banned_words = list(DEFAULT_BANNED_WORDS)
    banned_phrases = list(DEFAULT_BANNED_PHRASES)
    glob_pat = "*.md"
    targets = dict(DEFAULT_TARGETS)
    if path and path.exists():
        cfg = json.loads(path.read_text(encoding="utf-8"))
        banned_words = cfg.get("banned_words", banned_words)
        banned_phrases = cfg.get("banned_phrases", banned_phrases)
        glob_pat = cfg.get("manuscript_glob", glob_pat)
        targets.update(cfg.get("targets", {}))
    return banned_words, banned_phrases, glob_pat, targets


# ----------------------------------------------------------------------------
# Reporting
# ----------------------------------------------------------------------------
def print_report(manuscript: ManuscriptStats) -> None:
    print("=" * 70)
    print("WAVES METHOD — SCAN REPORT")
    print("=" * 70)
    print(f"Chapters scanned: {len(manuscript.chapters)}")
    print(f"Total words:      {manuscript.total_words:,}")
    print(f"Em dashes:        {manuscript.total_em_dashes}")
    print(f"Semicolons:       {manuscript.total_semicolons}")
    print(f"Banned words:     {manuscript.total_banned_words}")
    print(f"Banned phrases:   {manuscript.total_banned_phrases}")
    print()
    print(f"{'Chapter':<44} {'Words':>6} {'Sents':>6} {'Std':>6} {'Frg':>4} {'ABS':>4} {'OSP':>4}")
    print("-" * 78)
    for c in manuscript.chapters:
        name = Path(c.file).name
        print(f"{name:<44} {c.words:>6} {c.sentences:>6} "
              f"{c.std_sentence_len:>6.1f} {c.fragments:>4} "
              f"{c.and_but_so_starts:>4} {c.one_sentence_paragraphs:>4}")

    print()
    any_violation = False
    for c in manuscript.chapters:
        if not c.violations:
            continue
        any_violation = True
        print(f"\n{Path(c.file).name}")
        for v in c.violations:
            print(f"  - {v}")

    print()
    print("=" * 70)
    if any_violation:
        print("RESULT: Violations found. Fix Critical first, then High, then Medium.")
    else:
        print("RESULT: Clean. Nothing critical flagged.")
    print("=" * 70)


def to_json(manuscript: ManuscriptStats) -> str:
    return json.dumps({
        "summary": {
            "chapters": len(manuscript.chapters),
            "total_words": manuscript.total_words,
            "total_em_dashes": manuscript.total_em_dashes,
            "total_semicolons": manuscript.total_semicolons,
            "total_banned_words": manuscript.total_banned_words,
            "total_banned_phrases": manuscript.total_banned_phrases,
        },
        "chapters": [
            {
                "file": c.file,
                "words": c.words,
                "sentences": c.sentences,
                "mean_sentence_len": round(c.mean_sentence_len, 2),
                "std_sentence_len": round(c.std_sentence_len, 2),
                "min_sentence_len": c.min_sentence_len,
                "max_sentence_len": c.max_sentence_len,
                "fragments": c.fragments,
                "and_but_so_starts": c.and_but_so_starts,
                "one_sentence_paragraphs": c.one_sentence_paragraphs,
                "ellipsis_count": c.ellipsis_count,
                "em_dash_count": c.em_dash_count,
                "semicolon_count": c.semicolon_count,
                "banned_word_hits": c.banned_word_hits,
                "banned_phrase_hits": c.banned_phrase_hits,
                "unsourced_percentages": c.unsourced_percentages,
                "violations": c.violations,
            }
            for c in manuscript.chapters
        ],
    }, indent=2, ensure_ascii=False)


# ----------------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(description="Scan a book manuscript for style violations.")
    ap.add_argument("--manuscript", default="01-manuscript",
                    help="Folder containing chapter .md files (default: 01-manuscript).")
    ap.add_argument("--config", default=None,
                    help="Optional JSON config with banned lists and targets.")
    ap.add_argument("--json", action="store_true",
                    help="Emit machine-readable JSON instead of text report.")
    args = ap.parse_args()

    folder = Path(args.manuscript)
    if not folder.exists():
        print(f"ERROR: manuscript folder not found: {folder}", file=sys.stderr)
        return 1

    banned_words, banned_phrases, glob_pat, targets = load_config(
        Path(args.config) if args.config else None
    )

    files = sorted(folder.glob(glob_pat))
    # Skip combined full-manuscript files to avoid double-counting
    files = [f for f in files if "_Full_Manuscript" not in f.name]

    manuscript = ManuscriptStats()
    for f in files:
        stats = analyse_chapter(f, banned_words, banned_phrases)
        check_violations(stats, targets)
        manuscript.chapters.append(stats)

    if args.json:
        print(to_json(manuscript))
    else:
        print_report(manuscript)

    # Non-zero exit if any Critical violation
    for c in manuscript.chapters:
        if any(v.startswith("CRITICAL") for v in c.violations):
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
