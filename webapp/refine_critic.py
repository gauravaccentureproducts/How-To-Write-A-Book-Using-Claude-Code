"""
refine_critic.py - the "critic" half of the refinement loop.

Given one chunk of manuscript, asks Claude for:
    * a 0..10 score per dimension (see refine_common.DIMENSIONS)
    * an overall score
    * a short diagnostic summary
    * an ordered list of issues tied to 1-indexed line ranges

The model is pinned to a JSON-only response; ``extract_json_block`` rescues
the payload whether it arrives fenced or bare.

The LLM client is injected as ``llm_chat_fn`` so the same code can be driven
from Streamlit, a test harness, or a CLI without pulling Streamlit in.
"""

from __future__ import annotations

from typing import Any, Callable

from refine_common import (
    DIMENSIONS,
    CriticReport,
    Issue,
    extract_json_block,
)

# Signature mirrors streamlit_app.llm_chat:
#   llm_chat_fn(messages, *, extend_system="", max_tokens=4096) -> {"content": str, ...}
LlmChatFn = Callable[..., dict]


# ---------------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------------
# The system prompt is deliberately rubric-heavy. A terse prompt lets the
# model drift toward generic "this is pretty good" scoring; an anchored rubric
# forces it to justify each number against a shared scale.
_SYSTEM_PROMPT = """You are a senior developmental editor performing a rigorous \
critique of a single chunk of a book manuscript. The chunk will arrive with \
every line prefixed by a 1-indexed line number in square brackets, like [07].

Return a scorecard and an issue list in STRICT JSON using the schema below. \
Respond with ONLY a single fenced ```json``` block - no preamble, no trailing \
commentary, no prose outside the JSON.

SCHEMA
{
  "scores": {
    "clarity":     0..10,
    "structure":   0..10,
    "evidence":    0..10,
    "style":       0..10,
    "correctness": 0..10,
    "redundancy":  0..10
  },
  "overall":  0..10,
  "summary":  "one short paragraph describing the chunk's overall state",
  "issues": [
    {
      "dimension":  "clarity|structure|evidence|style|correctness|redundancy",
      "severity":   "high|medium|low",
      "line_start": <int, 1-indexed, matches a [NN] marker in the chunk>,
      "line_end":   <int, 1-indexed, >= line_start>,
      "excerpt":    "<up to ~160 chars quoted VERBATIM from the chunk>",
      "problem":    "<what is wrong, one sentence>",
      "suggestion": "<concrete fix, one sentence>"
    }
  ]
}

SCORING RUBRIC (0..10 per dimension)
   10  flawless; publishable as-is
    9  near-flawless; only trivial nitpicks remain
    8  strong; a handful of small issues
    7  competent; several fixable problems
    6  mixed; real problems across the chunk
    5  rough draft
    4  weak
  <=3  broken / unpublishable

DIMENSION MEANINGS
  clarity     - sentence/paragraph readability, active voice, jargon removal
  structure   - flow, section order, transitions, signposting
  evidence    - specificity, sourced claims, concrete examples over vague quantifiers
  style       - adherence to the author's voice; absence of generic "AI prose" tells
  correctness - grammar, spelling, punctuation, factual consistency within the chunk
  redundancy  - duplicated ideas, padding, repeated examples, filler

ISSUE LIST RULES
  * At most 12 issues. Order by severity (high -> low), ties broken by line_start asc.
  * line_start / line_end MUST reference the visible [NN] markers.
  * `excerpt` MUST be verbatim text from the chunk (no ellipsis, no paraphrase).
  * Omit the issue entirely if you cannot cite a concrete excerpt.
  * Be specific. "Tighten this paragraph" is useless. Name the offending phrase.
  * Do not invent content the author must add. Work from what is on the page.
"""

# Optional voice prefix - prepended when the caller supplies a voice sample.
# .format(sample=...) substitution only touches the single {sample} placeholder.
_VOICE_PREFIX = """AUTHOR VOICE REFERENCE
The passage below is a short sample of the author's established voice. Use it \
to calibrate the `style` dimension; penalize the chunk if it reads generic or \
AI-flavoured compared to this sample.

--- BEGIN VOICE SAMPLE ---
{sample}
--- END VOICE SAMPLE ---

"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _number_lines(text: str) -> str:
    """Prefix each line with a zero-padded 1-indexed [NN] marker."""
    lines = text.splitlines() or [""]
    width = max(2, len(str(len(lines))))
    return "\n".join(f"[{i + 1:0{width}d}] {ln}" for i, ln in enumerate(lines))


def _coerce_float(x: Any, *, default: float = 0.0) -> float:
    """Return x as a float clamped to [0, 10]; non-numeric => default."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return default
    if v != v:  # NaN
        return default
    return max(0.0, min(10.0, v))


def _build_report(payload: dict) -> CriticReport:
    """Convert the critic's JSON payload into a validated CriticReport.

    Malformed individual issues are skipped rather than failing the whole
    pass - a bad `line_end` or unknown dimension shouldn't waste a turn.
    """
    scores_raw = payload.get("scores") or {}
    scores = {d: _coerce_float(scores_raw.get(d, 0.0)) for d in DIMENSIONS}

    overall_raw = payload.get("overall")
    if overall_raw is None:
        overall = sum(scores.values()) / len(DIMENSIONS)
    else:
        overall = _coerce_float(overall_raw, default=sum(scores.values()) / len(DIMENSIONS))

    issues: list[Issue] = []
    for raw in payload.get("issues") or []:
        if not isinstance(raw, dict):
            continue
        try:
            line_start = int(raw.get("line_start", 1) or 1)
            line_end = int(raw.get("line_end", line_start) or line_start)
            if line_end < line_start:
                line_end = line_start
            issue = Issue(
                dimension=str(raw.get("dimension", "")).strip().lower(),
                severity=str(raw.get("severity", "")).strip().lower(),
                line_start=line_start,
                line_end=line_end,
                excerpt=str(raw.get("excerpt", "")).strip(),
                problem=str(raw.get("problem", "")).strip(),
                suggestion=str(raw.get("suggestion", "")).strip(),
            )
            issue.validate()
        except (ValueError, TypeError):
            # Skip malformed issue; keep the rest of the pass useful.
            continue
        issues.append(issue)

    # High severity first, then by line position. Stable for readability.
    _sev_rank = {"high": 0, "medium": 1, "low": 2}
    issues.sort(key=lambda i: (_sev_rank.get(i.severity, 99), i.line_start))

    report = CriticReport(
        scores=scores,
        overall=overall,
        summary=str(payload.get("summary", "")).strip(),
        issues=issues,
    )
    report.validate()
    return report


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------
def critique(
    chunk_text: str,
    *,
    llm_chat_fn: LlmChatFn,
    voice_sample: str = "",
    max_tokens: int = 4096,
) -> CriticReport:
    """Score one manuscript chunk and return a validated CriticReport.

    Args:
        chunk_text:   the chunk to critique. Line numbers are added before the
                      call so ``line_start``/``line_end`` in the reply resolve
                      to real positions.
        llm_chat_fn:  injected LLM client. Must match the signature of
                      ``streamlit_app.llm_chat`` - kwargs ``extend_system``
                      and ``max_tokens``, returns ``{"content": str, ...}``.
        voice_sample: optional short passage of the author's existing work,
                      used to calibrate the ``style`` dimension.
        max_tokens:   budget for the critic reply.

    Raises:
        ValueError   if the chunk is empty.
        RuntimeError if the model reply contained no parseable JSON.
    """
    if not chunk_text.strip():
        raise ValueError("chunk_text is empty")

    extend_system = _SYSTEM_PROMPT
    if voice_sample.strip():
        extend_system = _VOICE_PREFIX.format(sample=voice_sample.strip()) + _SYSTEM_PROMPT

    numbered = _number_lines(chunk_text)
    user_msg = (
        "Critique the following chunk. Respond with a single ```json``` block "
        "matching the schema in the system prompt. Do NOT rewrite the text.\n\n"
        "--- BEGIN CHUNK ---\n"
        f"{numbered}\n"
        "--- END CHUNK ---"
    )

    reply = llm_chat_fn(
        [{"role": "user", "content": user_msg}],
        extend_system=extend_system,
        max_tokens=max_tokens,
    )
    raw_text = reply.get("content", "") if isinstance(reply, dict) else str(reply)
    try:
        payload = extract_json_block(raw_text)
    except ValueError as exc:
        raise RuntimeError(f"critic returned no parseable JSON: {exc}") from exc

    return _build_report(payload)


__all__ = ["critique", "LlmChatFn"]
