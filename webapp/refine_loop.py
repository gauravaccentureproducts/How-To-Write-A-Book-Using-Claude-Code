"""
refine_loop.py - orchestrates the critic <-> rewriter loop on one chunk.

The loop is a generator so the UI can display each pass as soon as it lands
and abort early if the user rejects a rewrite::

    for pass_ in iter_passes(
        chunk_text,
        llm_chat_fn=llm_chat,
        voice_sample="...",
        max_passes=5,
        target=9.0,
        delta_cutoff=0.3,
    ):
        display(pass_)
        if user_rejects(pass_):
            break

Termination rules (any one triggers a stop):
  * every dimension >= ``target``                    (quality gate hit)
  * ``overall`` score regressed more than 0.05       (scoring regression)
  * ``regression_reason(before, after)`` fires       (structural regression)
  * ``max(per-dimension delta) < delta_cutoff``      (plateau)
  * ``pass_num`` reaches ``max_passes``              (budget)
"""

from __future__ import annotations

from typing import Iterator

from refine_common import (
    CriticReport,
    RefinePass,
    regression_reason,
)
from refine_critic import LlmChatFn, critique
from refine_rewriter import rewrite


# How much the overall score is allowed to dip before we call it a regression.
# Claude's scoring is noisy at the second decimal; 0.05 filters that jitter.
_OVERALL_REGRESSION_TOLERANCE = 0.05


def iter_passes(
    chunk_text: str,
    *,
    llm_chat_fn: LlmChatFn,
    voice_sample: str = "",
    max_passes: int = 5,
    target: float = 9.0,
    delta_cutoff: float = 0.3,
    initial_report: CriticReport | None = None,
    critic_max_tokens: int = 4096,
    rewriter_max_tokens: int = 8192,
) -> Iterator[RefinePass]:
    """Yield RefinePass objects until the loop terminates.

    Args:
        chunk_text:          the chunk to refine.
        llm_chat_fn:         injected LLM client matching streamlit_app.llm_chat.
        voice_sample:        optional author-voice anchor passed to both phases.
        max_passes:          hard upper bound on critic+rewrite cycles.
        target:              minimum score per dimension to declare success.
        delta_cutoff:        if the best per-dimension improvement in a pass
                             is below this, we call it a plateau and stop.
        initial_report:      pre-computed critic report for ``chunk_text`` if
                             the caller already has one (avoids re-scoring).
        critic_max_tokens:   token budget for the critic call(s).
        rewriter_max_tokens: token budget for the rewriter call.

    Yields:
        RefinePass - one per completed rewrite attempt. Each pass carries
        both ``report_before`` and ``report_after``; the ``rejected_reason``
        field is set when the loop is terminating because of a guard.
    """
    if not chunk_text.strip():
        raise ValueError("chunk_text is empty")
    if max_passes < 1:
        return

    current_text = chunk_text
    report_before = initial_report if initial_report is not None else critique(
        current_text,
        llm_chat_fn=llm_chat_fn,
        voice_sample=voice_sample,
        max_tokens=critic_max_tokens,
    )

    # Already at target: emit a degenerate pass so the UI can display the
    # starting scorecard, then stop.
    if report_before.passes_gate(target=target):
        yield RefinePass(
            pass_num=0,
            before=current_text,
            after=current_text,
            report_before=report_before,
            report_after=report_before,
            rejected_reason="already at target",
            accepted=None,
        )
        return

    for pass_num in range(1, max_passes + 1):
        # --- Rewrite ------------------------------------------------------
        rewritten = rewrite(
            current_text,
            report_before,
            llm_chat_fn=llm_chat_fn,
            voice_sample=voice_sample,
            max_tokens=rewriter_max_tokens,
        )

        # --- Structural regression guard ---------------------------------
        # Heading drops, proper-noun drops, extreme length swings: reject the
        # rewrite outright without spending a critique call re-scoring it.
        guard = regression_reason(current_text, rewritten)
        if guard is not None:
            yield RefinePass(
                pass_num=pass_num,
                before=current_text,
                after=rewritten,
                report_before=report_before,
                report_after=report_before,  # not re-scored; rejected outright
                rejected_reason=guard,
                accepted=None,
            )
            return

        # --- Re-score -----------------------------------------------------
        report_after = critique(
            rewritten,
            llm_chat_fn=llm_chat_fn,
            voice_sample=voice_sample,
            max_tokens=critic_max_tokens,
        )

        this_pass = RefinePass(
            pass_num=pass_num,
            before=current_text,
            after=rewritten,
            report_before=report_before,
            report_after=report_after,
            rejected_reason=None,
            accepted=None,
        )

        # --- Scoring regression check ------------------------------------
        if report_after.overall < report_before.overall - _OVERALL_REGRESSION_TOLERANCE:
            this_pass.rejected_reason = (
                f"overall score regressed "
                f"({report_before.overall:.2f} -> {report_after.overall:.2f})"
            )
            yield this_pass
            return

        yield this_pass

        # --- Termination checks (evaluated AFTER yielding) ---------------
        if report_after.passes_gate(target=target):
            return
        if this_pass.delta < delta_cutoff:
            return

        # Continue: the rewritten chunk is now the new baseline.
        current_text = rewritten
        report_before = report_after


def refine_chunk(
    chunk_text: str,
    *,
    llm_chat_fn: LlmChatFn,
    voice_sample: str = "",
    max_passes: int = 5,
    target: float = 9.0,
    delta_cutoff: float = 0.3,
    initial_report: CriticReport | None = None,
    critic_max_tokens: int = 4096,
    rewriter_max_tokens: int = 8192,
) -> list[RefinePass]:
    """Non-streaming convenience wrapper: collect all passes into a list."""
    return list(
        iter_passes(
            chunk_text,
            llm_chat_fn=llm_chat_fn,
            voice_sample=voice_sample,
            max_passes=max_passes,
            target=target,
            delta_cutoff=delta_cutoff,
            initial_report=initial_report,
            critic_max_tokens=critic_max_tokens,
            rewriter_max_tokens=rewriter_max_tokens,
        )
    )


def final_text(passes: list[RefinePass]) -> str:
    """Pick the best text out of a completed sequence of passes.

    Picks the ``after`` text of the highest-``overall``, non-rejected pass;
    falls back to the original ``before`` if every pass was rejected.
    """
    if not passes:
        return ""
    # Rejected passes cannot be trusted — their `after` is the raw rewrite
    # that triggered the guard.
    candidates = [p for p in passes if p.rejected_reason is None]
    if not candidates:
        return passes[0].before
    best = max(candidates, key=lambda p: p.report_after.overall)
    return best.after


__all__ = ["iter_passes", "refine_chunk", "final_text"]
