"""
refine_common.py - shared types and helpers for the manuscript-refinement loop.

The loop runs in three phases on each chunk of manuscript:

    critic   -> read the chunk, produce a dimensional scorecard + issue list
    rewriter -> given the chunk + the critic's issues, emit a revised chunk
    verify   -> re-score; exit if plateaued or regressions detected

This module defines the data shapes the three phases exchange. Keeping them
here (not inside streamlit_app.py) means the modules can also be driven from
scripts or tests without importing Streamlit.
"""

from __future__ import annotations

import difflib
import json
import re
from dataclasses import asdict, dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# Scoring dimensions
# ---------------------------------------------------------------------------
# Kept deliberately short — more dimensions dilute the signal from the critic
# model and slow down convergence.
DIMENSIONS: tuple[str, ...] = (
    "clarity",       # sentence/paragraph readability, passive voice, jargon
    "structure",     # flow, transitions, signposting
    "evidence",      # specificity, unsourced claims, vague quantifiers
    "style",         # voice adherence vs. generic "AI prose"
    "correctness",   # grammar, spelling, factual slips
    "redundancy",    # duplication, padding, repeated examples
)

SEVERITIES: tuple[str, ...] = ("high", "medium", "low")


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------
@dataclass
class Issue:
    """A single critique finding tied to a slice of text."""
    dimension: str
    severity: str
    line_start: int
    line_end: int
    excerpt: str
    problem: str
    suggestion: str

    def validate(self) -> None:
        if self.dimension not in DIMENSIONS:
            raise ValueError(f"Unknown dimension: {self.dimension!r}")
        if self.severity not in SEVERITIES:
            raise ValueError(f"Unknown severity: {self.severity!r}")
        if self.line_end < self.line_start:
            raise ValueError("line_end < line_start")


@dataclass
class CriticReport:
    """Structured output of a single critic pass over one chunk."""
    scores: dict[str, float]                  # dimension -> 0..10
    overall: float                            # mean of scores
    issues: list[Issue] = field(default_factory=list)
    summary: str = ""

    def validate(self) -> None:
        missing = [d for d in DIMENSIONS if d not in self.scores]
        if missing:
            raise ValueError(f"CriticReport missing dimensions: {missing}")
        for dim, val in self.scores.items():
            if not (0.0 <= float(val) <= 10.0):
                raise ValueError(f"Score for {dim} out of range: {val}")
        for i in self.issues:
            i.validate()

    def passes_gate(self, *, target: float = 9.0) -> bool:
        """Exit condition #1: every dimension at or above `target`."""
        return all(self.scores.get(d, 0.0) >= target for d in DIMENSIONS)

    def to_dict(self) -> dict[str, Any]:
        return {
            "scores": dict(self.scores),
            "overall": self.overall,
            "summary": self.summary,
            "issues": [asdict(i) for i in self.issues],
        }


@dataclass
class RefinePass:
    """One iteration of the critic <-> rewriter loop."""
    pass_num: int
    before: str
    after: str
    report_before: CriticReport
    report_after: CriticReport
    rejected_reason: str | None = None   # set if regression guard rejected the rewrite
    accepted: bool | None = None         # user decision; None = pending

    @property
    def delta(self) -> float:
        """Largest per-dimension improvement from this pass (>=0 when better)."""
        deltas = [
            self.report_after.scores.get(d, 0.0) - self.report_before.scores.get(d, 0.0)
            for d in DIMENSIONS
        ]
        return max(deltas) if deltas else 0.0

    @property
    def overall_delta(self) -> float:
        return self.report_after.overall - self.report_before.overall

    def unified_diff(self) -> str:
        """Side-by-side ready diff of before -> after."""
        return "\n".join(
            difflib.unified_diff(
                self.before.splitlines(),
                self.after.splitlines(),
                fromfile=f"pass-{self.pass_num}-before",
                tofile=f"pass-{self.pass_num}-after",
                lineterm="",
            )
        )


# ---------------------------------------------------------------------------
# JSON extraction (critic model is asked to emit a single JSON block)
# ---------------------------------------------------------------------------
_JSON_BLOCK_RE = re.compile(
    r"```(?:json)?\s*(\{.*?\})\s*```|(\{.*\})",
    re.DOTALL,
)


def extract_json_block(text: str) -> dict[str, Any]:
    """Pull the first JSON object out of the critic model's raw reply.

    Accepts either a fenced ```json``` block or a bare object. Raises
    ``ValueError`` if no parseable object is found.
    """
    if not text:
        raise ValueError("empty critic response")
    m = _JSON_BLOCK_RE.search(text)
    if not m:
        raise ValueError("no JSON block found in critic reply")
    raw = m.group(1) or m.group(2)
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        # Attempt to salvage: strip trailing commas that sometimes sneak in.
        salvaged = re.sub(r",(\s*[\]}])", r"\1", raw)
        return json.loads(salvaged)  # raises again if still bad


# ---------------------------------------------------------------------------
# Chunking helpers
# ---------------------------------------------------------------------------
_HEADING_RE = re.compile(r"^(#{1,6})\s+.+$", re.MULTILINE)


def split_by_headings(text: str, *, max_chars: int = 12000) -> list[str]:
    """Split a manuscript into chunks at markdown headings, never exceeding
    ``max_chars``. Falls back to paragraph-boundary splitting for long
    heading-less prose.
    """
    text = text.strip()
    if not text:
        return []
    # First pass: split at heading lines.
    pieces: list[str] = []
    last = 0
    for m in _HEADING_RE.finditer(text):
        if m.start() > last:
            pieces.append(text[last:m.start()].rstrip())
        last = m.start()
    pieces.append(text[last:])
    pieces = [p for p in (p.strip() for p in pieces) if p]

    # Second pass: any chunk over max_chars gets paragraph-split.
    out: list[str] = []
    for p in pieces:
        if len(p) <= max_chars:
            out.append(p)
            continue
        buf: list[str] = []
        size = 0
        for para in re.split(r"\n\s*\n", p):
            if size + len(para) + 2 > max_chars and buf:
                out.append("\n\n".join(buf))
                buf, size = [], 0
            buf.append(para)
            size += len(para) + 2
        if buf:
            out.append("\n\n".join(buf))
    return out


# ---------------------------------------------------------------------------
# Regression guard
# ---------------------------------------------------------------------------
_HEADING_LINE_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
_PROPER_NOUN_RE = re.compile(r"\b([A-Z][a-z]{2,})(?:\s+[A-Z][a-z]{2,})*\b")


def _headings(text: str) -> set[str]:
    return {m.group(2).strip().lower() for m in _HEADING_LINE_RE.finditer(text)}


def _proper_nouns(text: str) -> set[str]:
    # Rough heuristic; sufficient to notice when a rewrite drops a character
    # name or a cited author.
    return {m.group(0) for m in _PROPER_NOUN_RE.finditer(text)}


def regression_reason(before: str, after: str) -> str | None:
    """Return a short reason string if the rewrite should be rejected,
    or None if it passes the structural guards.

    Rules enforced:
      * heading count must not drop below the original
      * no heading text may vanish entirely
      * <70% retention of proper-noun set is suspicious (likely name drops)
      * <50% length is suspicious (likely over-compression)
      * >180% length is suspicious (likely inventing content)
    """
    if not after.strip():
        return "rewrite is empty"

    b_len = len(before)
    a_len = len(after)
    if b_len > 200:
        ratio = a_len / b_len
        if ratio < 0.5:
            return f"rewrite shrank to {ratio:.0%} of original"
        if ratio > 1.8:
            return f"rewrite grew to {ratio:.0%} of original"

    b_head = _headings(before)
    a_head = _headings(after)
    if b_head and len(a_head) < len(b_head):
        return f"heading count dropped ({len(b_head)} -> {len(a_head)})"
    missing = b_head - a_head
    if missing and len(missing) / max(len(b_head), 1) > 0.25:
        return f"missing headings: {sorted(missing)[:3]}"

    b_nouns = _proper_nouns(before)
    a_nouns = _proper_nouns(after)
    if len(b_nouns) >= 5:
        retained = len(b_nouns & a_nouns) / len(b_nouns)
        if retained < 0.7:
            dropped = sorted(b_nouns - a_nouns)[:5]
            return f"proper-noun retention {retained:.0%}; dropped e.g. {dropped}"

    return None


__all__ = [
    "DIMENSIONS",
    "SEVERITIES",
    "Issue",
    "CriticReport",
    "RefinePass",
    "extract_json_block",
    "split_by_headings",
    "regression_reason",
]
