"""
refine_rewriter.py - the "rewriter" half of the refinement loop.

Takes one manuscript chunk plus a CriticReport and asks Claude to produce a
revised chunk that addresses the top-K issues. The model is instructed to
emit ONLY the revised prose - no diff markers, no fences, no preamble.

Regression guards (length ratio, heading/proper-noun retention) live in
``refine_common.regression_reason``; the orchestration layer applies them to
the output of this module.
"""

from __future__ import annotations

from typing import Callable

from refine_common import CriticReport

# Signature mirrors streamlit_app.llm_chat:
#   llm_chat_fn(messages, *, extend_system="", max_tokens=4096) -> {"content": str, ...}
LlmChatFn = Callable[..., dict]


# ---------------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------------
_SYSTEM_PROMPT = """You are a senior book editor executing a targeted revision \
of one chunk of a manuscript. You will receive:

  1. The chunk, unmarked (no line numbers).
  2. A numbered list of issues flagged by a critic. Each issue lists a \
dimension, severity, the offending excerpt, the problem, and a suggested fix.

Produce a REVISED CHUNK that addresses the issues while preserving the \
author's intent, structure, and voice.

HARD RULES
  * Output ONLY the revised chunk. No preamble, no trailing commentary, no \
code fences, no diff markers, no "Here is the revision:" line.
  * Keep every markdown heading. You may reword a heading only if its meaning \
is fully preserved.
  * Keep every proper noun (character names, cited authors, brands, places) \
that appears in the original unless the critic explicitly flagged it.
  * Keep the chunk roughly the same length. Avoid shrinking below ~75% or \
growing past ~130% of the original.
  * Prefer surgical edits over wholesale rewrites. Fix the flagged phrase; \
don't restart the paragraph.
  * Do NOT invent new facts, quotes, statistics, or examples. If the critic \
asked for more evidence, sharpen what's already there.
  * Do NOT leave editorial notes like "[citation needed]" or "(TODO)".
  * Do NOT respond in a second language. Match the original's language.

Respond with the revised chunk and nothing else.
"""

_VOICE_PREFIX = """AUTHOR VOICE REFERENCE
Match the cadence, word choice, and attitude of the sample below. Do not \
import phrases verbatim; do not drift toward generic "AI prose".

--- BEGIN VOICE SAMPLE ---
{sample}
--- END VOICE SAMPLE ---

"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _format_issues(report: CriticReport, *, top_k: int) -> str:
    """Render the critic's top-K issues as a rewriter-ready numbered list."""
    issues = report.issues[:top_k]
    if not issues:
        return "(critic flagged no issues; minor polish only)"
    out: list[str] = []
    for i, iss in enumerate(issues, 1):
        out.append(
            f"{i}. [{iss.severity.upper()}/{iss.dimension}] "
            f"lines {iss.line_start}-{iss.line_end}\n"
            f"   excerpt:    \"{iss.excerpt}\"\n"
            f"   problem:    {iss.problem}\n"
            f"   suggestion: {iss.suggestion}"
        )
    return "\n".join(out)


def _strip_stray_preamble(text: str) -> str:
    """Remove incidental leading artefacts if the model ignored the 'no preamble'
    instruction. Conservative - only strips well-known tells."""
    t = text.lstrip()

    # Drop a wrapping ``` fence pair.
    if t.startswith("```"):
        nl = t.find("\n")
        if nl >= 0:
            t = t[nl + 1:]
        if t.rstrip().endswith("```"):
            t = t.rstrip()[:-3]

    # Drop a leading "Revised chunk:" style header.
    first_line, _, rest = t.partition("\n")
    normalized = first_line.strip().rstrip(":").lower()
    if normalized in {
        "revised chunk",
        "revised",
        "revision",
        "here is the revision",
        "here is the revised chunk",
        "here's the revised chunk",
    }:
        t = rest
    return t


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------
def rewrite(
    chunk_text: str,
    report: CriticReport,
    *,
    llm_chat_fn: LlmChatFn,
    voice_sample: str = "",
    top_k: int = 10,
    max_tokens: int = 8192,
) -> str:
    """Produce a revised chunk that addresses the critic's top-K issues.

    Returns the revised text (whitespace-stripped). If the critic flagged
    zero issues, returns ``chunk_text`` unchanged - the orchestration layer
    is responsible for noticing the plateau.

    Args:
        chunk_text:   the original chunk to revise.
        report:       a validated CriticReport; issues are consumed in order.
        llm_chat_fn:  injected LLM client matching streamlit_app.llm_chat.
        voice_sample: optional short passage of the author's existing work,
                      used to anchor the rewrite's voice.
        top_k:        max issues fed to the rewriter. Defaults to 10; the
                      critic caps at 12 so this focuses on the severest.
        max_tokens:   budget for the rewriter reply. Default 8192 to keep
                      headroom for chunks near the 12000-char split limit.

    Raises:
        ValueError   if ``chunk_text`` is empty.
    """
    if not chunk_text.strip():
        raise ValueError("chunk_text is empty")
    if not report.issues:
        # Critic found nothing actionable; pass the chunk through untouched.
        return chunk_text

    extend_system = _SYSTEM_PROMPT
    if voice_sample.strip():
        extend_system = _VOICE_PREFIX.format(sample=voice_sample.strip()) + _SYSTEM_PROMPT

    issue_list = _format_issues(report, top_k=top_k)
    user_msg = (
        "Revise the chunk below to address the listed issues. Emit ONLY the "
        "revised chunk - no fences, no preamble, no trailing commentary.\n\n"
        "--- ISSUES FLAGGED BY CRITIC ---\n"
        f"{issue_list}\n\n"
        "--- ORIGINAL CHUNK ---\n"
        f"{chunk_text}\n"
        "--- END ORIGINAL CHUNK ---\n\n"
        "Revised chunk:"
    )

    reply = llm_chat_fn(
        [{"role": "user", "content": user_msg}],
        extend_system=extend_system,
        max_tokens=max_tokens,
    )
    text = reply.get("content", "") if isinstance(reply, dict) else str(reply)
    return _strip_stray_preamble(text).strip()


__all__ = ["rewrite", "LlmChatFn"]
