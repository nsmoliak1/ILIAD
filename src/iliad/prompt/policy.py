"""What each phase's prompt package contains."""

from __future__ import annotations

from dataclasses import dataclass

PHASES: tuple[str, ...] = ("explore", "assemble", "refine", "submit")


@dataclass(frozen=True)
class PhasePolicy:
    """Records and documents one phase shows the LLM."""

    name: str
    session_descriptors: bool
    scored_evidence: bool
    card_thread: bool
    replayed_batches: tuple[str, ...] = ()


POLICIES: dict[str, PhasePolicy] = {
    "explore": PhasePolicy("explore", session_descriptors=False, scored_evidence=False, card_thread=False),
    "assemble": PhasePolicy("assemble", session_descriptors=True, scored_evidence=True, card_thread=False),
    "refine": PhasePolicy("refine", session_descriptors=True, scored_evidence=True, card_thread=False),
    "submit": PhasePolicy(
        "submit", session_descriptors=True, scored_evidence=True, card_thread=True,
        replayed_batches=("assemble", "refine"),
    ),
}


def fragments(policy: PhasePolicy, metric_key: str) -> list[str]:
    """Reading-evidence fragment files for the phase, in the order they appear."""
    files = ["chemistry_prior.md"]
    if policy.session_descriptors:
        files.append("session_descriptors.md")
    files.append("hypothesis_card.md")
    if policy.scored_evidence:
        files += [f"model_card_{metric_key}.md", "coefficient_profile.md", "co_varying.md"]
    return files
