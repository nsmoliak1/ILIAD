"""The four LLM phases of a session: explore, assemble, refine, submit.

In each phase the cards authored in the previous phase are fitted, the evidence is rendered into the
phase's prompt package, and the LLM (or a replay of earlier cards) authors the next cards. Only
train_val is read; the test set belongs to submission.py.
"""

from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
from tdc.benchmark_group import admet_group

from iliad import cv, data
from iliad.descriptors.cache import DescriptorCache
from iliad.endpoints import Endpoint
from iliad.evidence import bins, coefficients, model_card, prior, session_descriptors
from iliad.folds import stratified_folds
from iliad.layout import RunLayout
from iliad.prompt import render
from iliad.prompt.policy import PHASES, POLICIES
from iliad.rounding import finite_or_none, round_record

logger = logging.getLogger(__name__)

# Given a phase name and its prompt package folder, returns the card rows authored in that phase.
Author = Callable[[str, Path], list[str]]


def run_session(
    endpoint: Endpoint,
    group: admet_group,
    cache: DescriptorCache | None,
    layout: RunLayout,
    author: Author,
) -> list[dict[str, Any]]:
    """Run explore -> assemble -> refine -> submit; returns the cards authored in the submit phase."""
    pool = data.train_val(group, endpoint)
    folds = stratified_folds(pool, endpoint.is_regression)
    target_edges = bins.quantile_bins(pool["Y"].to_numpy(dtype=float))[1] if endpoint.is_regression else None
    prior_record = prior.build(endpoint, pool, cache)

    fitted_names: set[str] = set()
    session_record: dict[str, Any] | None = None
    card_thread: list[dict[str, Any]] = []
    evidence_store: list[dict[str, Any]] = []
    cards: list[dict[str, Any]] = []

    for k, phase in enumerate(PHASES):
        policy = POLICIES[phase]
        batch = PHASES[k - 1] if k else None
        logger.info("Iteration %d of %d, %s", k + 1, len(PHASES), phase)
        for card in cards:
            card_thread.append({**_card_record(card), "batch": batch})

        evidence: dict[str, list[dict[str, Any]]] = {}
        fits: list[cv.CardFit] = []
        started = time.perf_counter()
        counts_before = _cache_counts(cache)
        for card in cards:
            hypothesis_id = card["hypothesis_id"]
            try:
                fit = cv.fit_card(hypothesis_id, _descriptor_list(card), endpoint, folds, cache)
            except Exception:
                logger.exception("Hypothesis %s could not be fitted, so it is left out of this iteration",
                                 hypothesis_id)
                continue
            fits.append(fit)
            fitted_names.update(fit.columns)
            evidence[hypothesis_id] = _llm_evidence(fit, endpoint, target_edges)
            _write_validation(layout.model(phase, hypothesis_id), fit)
        if cards and not evidence:
            raise RuntimeError(f"Iteration {phase}: none of the hypotheses could be fitted, so there is nothing to "
                               "show the LLM. The errors are in the log above.")
        if cards:
            _log_fits(phase, len(cards), fits, endpoint, time.perf_counter() - started)
        for card in cards:
            for record in evidence.get(card["hypothesis_id"], []):
                evidence_store.append({**record, "batch": batch})

        if policy.session_descriptors and evidence and fitted_names:
            session_record = session_descriptors.build(endpoint, pool, fitted_names, prior_record, cache)
        _log_cache(cache, counts_before)

        records: list[dict[str, Any]] = [prior_record]
        if policy.session_descriptors and session_record is not None:
            records.append(session_record)
        if policy.card_thread:
            records += card_thread
        else:
            for card in cards:
                records.append(_card_record(card))
                records += evidence.get(card["hypothesis_id"], [])
        if policy.replayed_batches:
            keep = set(policy.replayed_batches) | {batch}
            records += [record for record in evidence_store if record["batch"] in keep]

        package = layout.prompt_package(phase)
        render.write_package(package, render.readme(endpoint, policy, k), records)
        rows = author(phase, package)
        cards_path = layout.cards(phase)
        cards_path.parent.mkdir(parents=True, exist_ok=True)
        cards_path.write_text("".join(row + "\n" for row in rows), encoding="utf-8", newline="\n")
        cards = [json.loads(row) for row in rows]
        _log_authored(phase, cards)
    if len(cards) != 1:
        raise RuntimeError(
            f"The submit iteration should return exactly one hypothesis but returned {len(cards)} "
            f"({layout.cards('submit')}). "
            f"Pick one and rebuild the submission with: python main.py reproduce {endpoint.name} --card <file>"
        )
    return cards


def _log_authored(phase: str, cards: list[dict[str, Any]]) -> None:
    counts = [sum(isinstance(d, str) for d in c.get("descriptors") or []) for c in cards]
    distinct = {d for c in cards for d in c.get("descriptors") or [] if isinstance(d, str)}
    noun = "hypothesis" if len(cards) == 1 else "hypotheses"
    if len(counts) <= 1:
        logger.info("Iteration %s: %d %s%s", phase, len(counts), noun,
                    f", {counts[0]} descriptors" if counts else "")
        return
    logger.info("Iteration %s: %d %s; descriptors per hypothesis min %d, mean %.1f, max %d; %d distinct",
                phase, len(cards), noun, min(counts), float(np.mean(counts)), max(counts), len(distinct))


def _log_fits(phase: str, n_cards: int, fits: list[cv.CardFit], endpoint: Endpoint, seconds: float) -> None:
    means = [(float(np.mean(f.scores)), f.hypothesis_id) for f in fits
             if f.scores and np.all(np.isfinite(f.scores))]
    line = f"Iteration {phase}: fitted {len(fits)} of {n_cards} hypotheses in {seconds:.0f} s"
    if means:
        best = min(means) if endpoint.lower_is_better else max(means)
        median = float(np.median([m for m, _ in means]))
        line += f"; val {endpoint.metric_key} best {best[0]:.3f} ({best[1]}), median {median:.3f}"
    unknown = sorted({name for f in fits for name in f.unknown})
    if unknown:
        line += f"; unrecognised descriptor names: {', '.join(unknown)}"
    logger.info(line)


def _cache_counts(cache: DescriptorCache | None) -> tuple[int, int, int, float]:
    if cache is None:
        return (0, 0, 0, 0.0)
    return (cache.rows_requested, cache.rows_from_cache, cache.rows_computed, cache.compute_seconds)


def _log_cache(cache: DescriptorCache | None, before: tuple[int, int, int, float]) -> None:
    now = _cache_counts(cache)
    requested, from_cache, computed, seconds = (a - b for a, b in zip(now, before, strict=True))
    if requested:
        logger.info("Descriptor cache: %s of %s molecule rows served from cache (%.0f%%); %s computed in %.1f s",
                    f"{from_cache:,}", f"{requested:,}", 100 * from_cache / requested, f"{computed:,}", seconds)


def _descriptor_list(card: dict[str, Any]) -> list[str]:
    descriptors = card.get("descriptors")
    kept = [d for d in descriptors if isinstance(d, str)] if isinstance(descriptors, list) else []
    if not isinstance(descriptors, list) or len(kept) < len(descriptors):
        logger.warning("Hypothesis %s has descriptor entries that are not text; those were ignored",
                       card.get("hypothesis_id"))
    return kept


def _card_record(card: dict[str, Any]) -> dict[str, Any]:
    """The hypothesis_card record the LLM reads back: its own note and descriptors."""
    return {
        "hypothesis_id": card["hypothesis_id"],
        "record_type": "hypothesis_card",
        "hypothesis_note": card.get("hypothesis_note"),
        "descriptors": _descriptor_list(card),
    }


def _llm_evidence(fit: cv.CardFit, endpoint: Endpoint, target_edges: Any) -> list[dict[str, Any]]:
    """model_card and coefficient_profile as the LLM reads them (rounded)."""
    card = model_card.build(fit.hypothesis_id, endpoint, fit.unknown, fit.scores, fit.predictions, target_edges)
    profile = coefficients.build(fit.hypothesis_id, fit.columns, fit.evidence, with_co_varying=True)
    return [round_record(card), round_record(profile)]


def _write_validation(directory: Path, fit: cv.CardFit) -> None:
    """Per-fold validation predictions, scores and GLM coefficients of one card."""
    directory.mkdir(parents=True, exist_ok=True)
    payload = {
        "hypothesis_id": fit.hypothesis_id,
        "columns": fit.columns,
        "unknown_descriptors": fit.unknown,
        "folds": [
            {
                "fold": i,
                "score": fit.scores[i],
                "coefficients": fit.evidence[i]["coef"],
                "intercept": fit.evidence[i]["intercept"],
                "vif": fit.evidence[i]["vif"],
                "condition_number": fit.evidence[i]["condition_number"],
                "predictions": [
                    {"Drug_ID": drug_id, "y_true": float(y_true), "y_pred": float(y_pred)}
                    for drug_id, y_true, y_pred in zip(fit.val_drug_ids[i], *fit.predictions[i], strict=True)
                ],
            }
            for i in range(len(fit.scores))
        ],
    }
    text = json.dumps(finite_or_none(payload), indent=1, allow_nan=False)
    (directory / "validation.json").write_text(text, encoding="utf-8", newline="\n")
