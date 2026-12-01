"""The two ways a phase's cards are authored: by the LLM, or replayed from an earlier run."""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from pathlib import Path

from iliad.layout import RunLayout
from iliad.llm import cards
from iliad.llm.client import LLMCallError, LLMClient, write_exchange
from iliad.loop import Author
from iliad.prompt import render

logger = logging.getLogger(__name__)
_ATTEMPTS = 2


def llm_author(client: LLMClient, layout: RunLayout, max_input_tokens: int) -> Author:
    """Author cards by sending the prompt package to the LLM.

    Every call is saved under llm/ (a rejected first attempt under llm_attempt_1/) before its reply is
    parsed. A reply with no card is retried once unless it was cut off at the output-token limit.
    """

    def author(phase: str, package: Path) -> list[str]:
        message = render.llm_message(package)
        estimate = len(message) // 4
        if estimate > max_input_tokens:
            raise RuntimeError(
                f"The prompt is roughly {estimate:,} tokens, over the {max_input_tokens:,} limit set by "
                "MAX_INPUT_TOKENS in config_llm.py"
            )
        payload = client.payload(message)
        for attempt in range(1, _ATTEMPTS + 1):
            logger.info("Iteration %s: ~%s tokens to %s (attempt %d)", phase, f"{estimate:,}", client.settings.model,
                        attempt)
            manifest = {"model": client.settings.model, "phase": phase, "attempt": attempt,
                        "started": datetime.now(UTC).isoformat(timespec="seconds")}
            try:
                reply = client.complete(message)
            except LLMCallError as exc:
                write_exchange(layout.llm(phase), payload, exc.partial, {**manifest, "error": str(exc)})
                raise
            manifest.update(
                {"served_model": reply.model, "seconds": round(reply.seconds, 1), "usage": reply.usage,
                 "stop_reason": reply.stop_reason}
            )
            directory = layout.llm(phase)
            write_exchange(directory, payload, reply, manifest)
            rows = cards.parse_rows(reply.text)
            if reply.model and reply.model != client.settings.model:
                logger.warning("Iteration %s: asked for %s, but the provider answered with %s", phase,
                               client.settings.model, reply.model)
            logger.info("Iteration %s: reply from %s in %.0f s (%s tokens in, %s out, stop reason %s)",
                        phase, reply.model or client.settings.model, reply.seconds, reply.usage["input"],
                        reply.usage["output"], reply.stop_reason)
            if reply.stop_reason == "max_tokens":
                logger.warning("Iteration %s: the reply ran into the output-token cap (MAX_TOKENS in config_llm.py) "
                               "and may be cut short", phase)
            if rows:
                return rows
            if reply.stop_reason == "max_tokens" or attempt == _ATTEMPTS:
                break
            directory.rename(directory.with_name("llm_attempt_1"))
            logger.warning("Iteration %s: the reply had no usable hypothesis in it, so trying once more", phase)
        raise RuntimeError(f"Iteration {phase}: the LLM replied, but with no usable hypothesis. The full "
                           f"exchange is saved in {layout.llm(phase)}")

    return author


def replay_author(run_dir: Path) -> Author:
    """Author cards by reading them from an earlier run folder (no LLM call)."""
    source = RunLayout(Path(run_dir))

    def author(phase: str, package: Path) -> list[str]:
        path = source.cards(phase)
        if not path.exists():
            raise FileNotFoundError(f"Replay: there are no hypotheses for the {phase} iteration at {path}")
        rows = cards.parse_rows(path.read_text(encoding="utf-8-sig"))
        if not rows:
            raise ValueError(f"Replay: {path} has no usable hypothesis in it")
        return rows

    return author
