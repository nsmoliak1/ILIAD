"""TDC leaderboard submission from the SUBMIT card: GLM and CatBoost-full, scored by `evaluate_many`.

The pipeline's only reader of the test set.
  GLM:           the card's GLM fitted on each of the 5 train_val folds; each fold model predicts the test set.
  CatBoost-full: CatBoost on 100% of train_val, one model per seed 1-5; each predicts the test set.
"""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from tdc.benchmark_group import admet_group

from iliad import compliance, cv, data
from iliad.descriptors import parser
from iliad.descriptors.cache import DescriptorCache
from iliad.descriptors.compute import compute
from iliad.endpoints import Endpoint
from iliad.evidence import bins, coefficients, model_card
from iliad.folds import stratified_folds
from iliad.models import catboost
from iliad.rounding import finite_or_none, round_record
from iliad.targets import catboost_transform

logger = logging.getLogger(__name__)

CATBOOST_SEEDS: tuple[int, ...] = (1, 2, 3, 4, 5)


def run(
    endpoint: Endpoint,
    group: admet_group,
    cache: DescriptorCache | None,
    submit_cards: list[dict[str, Any]],
    out_dir: Path,
) -> dict[str, list[float]]:
    """Fit, predict and score both submissions; returns {"glm": [mean, sd], "catboost": [mean, sd]}."""
    if len(submit_cards) != 1:
        raise ValueError(f"The submission needs exactly one hypothesis, but was given {len(submit_cards)}")
    card = submit_cards[0]
    hypothesis_id = card["hypothesis_id"]
    descriptors = [d for d in card.get("descriptors", []) if isinstance(d, str)]
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "card.ndjson").write_text(json.dumps(card, ensure_ascii=False, separators=(",", ":")) + "\n",
                                         encoding="utf-8", newline="\n")

    logger.info("Building the submission from hypothesis %s: 5 GLM fold models and 5 CatBoost seeds", hypothesis_id)
    pool = data.train_val(group, endpoint)
    test_read_at = time.time()
    test = data.test_set(group, endpoint)
    nodes, unknown = parser.parse_card(descriptors)

    folds = stratified_folds(pool, endpoint.is_regression)
    fit = cv.fit_card(hypothesis_id, descriptors, endpoint, folds, cache)
    columns = fit.columns
    X_test = compute(test["Drug"], test["Drug_ID"], nodes, cache)[columns]
    glm_predictions = [model.predict(X_test.to_numpy(dtype=float)) for model in fit.models]
    _write_validation(out_dir, fit, endpoint, pool)

    X_pool = compute(pool["Drug"], pool["Drug_ID"], nodes, cache)[columns]
    transform = catboost_transform(endpoint, pool["Y"].to_numpy(dtype=float))
    catboost_predictions = []
    catboost_models = []
    models_dir = out_dir / "models"
    models_dir.mkdir(exist_ok=True)
    for seed in CATBOOST_SEEDS:
        model = catboost.fit(X_pool, pool["Y"], endpoint.is_regression, seed, transform)
        model.save_model(str(models_dir / f"catboost_seed{seed}.cbm"))
        catboost_models.append(model)
        catboost_predictions.append(catboost.predict(model, X_test, endpoint.is_regression, transform))
    for i, model in enumerate(fit.models, start=1):
        glm_json = json.dumps(model.to_dict(columns), indent=1)
        (models_dir / f"glm_fold{i}.json").write_text(glm_json, encoding="utf-8", newline="\n")

    predictions = pd.DataFrame({"Drug_ID": test["Drug_ID"], "Drug": test["Drug"], "Y": test["Y"]})
    for i, values in enumerate(glm_predictions, start=1):
        predictions[f"glm_fold{i}"] = values
    for seed, values in zip(CATBOOST_SEEDS, catboost_predictions, strict=True):
        predictions[f"catboost_seed{seed}"] = values
    predictions.to_csv(out_dir / "predictions.csv", index=False, lineterminator="\n")

    logger.info("TDC leaderboard checks for %s:", endpoint.name)
    compliance.enforce(compliance.before_scoring(
        endpoint, group, pool, test, folds, len(X_pool), glm_predictions, catboost_models, catboost_predictions,
        card, out_dir.parent, test_read_at,
    ), out_dir, endpoint)
    results = {
        "glm": _evaluate(group, endpoint, glm_predictions),
        "catboost": _evaluate(group, endpoint, catboost_predictions),
    }
    runs = {"glm": glm_predictions, "catboost": catboost_predictions}
    compliance.enforce(compliance.after_scoring(endpoint, test, runs, results), out_dir, endpoint)
    payload = {
        "endpoint": endpoint.name,
        "metric": endpoint.metric,
        "hypothesis_id": hypothesis_id,
        "n_descriptors": len(columns),
        "unknown_descriptors": unknown,
        "glm": {"runs": "5 stratified folds of train_val", "mean": results["glm"][0], "sd": results["glm"][1]},
        "catboost": {
            "runs": "100% of train_val, seeds 1-5", "mean": results["catboost"][0], "sd": results["catboost"][1],
        },
    }
    (out_dir / "tdc_results.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")
    logger.info("Scores for %s: GLM %s %.3f +/- %.3f, CatBoost %s %.3f +/- %.3f", endpoint.name,
                endpoint.metric_key, *results["glm"], endpoint.metric_key, *results["catboost"])
    return results


def _evaluate(group: admet_group, endpoint: Endpoint, runs: list) -> list[float]:
    """TDC's own scoring of five prediction runs: [mean, sd]."""
    for predictions in runs:
        if not np.all(np.isfinite(predictions)):
            raise ValueError(
                f"{endpoint.name}: some predictions are NaN or infinite, so nothing was sent to TDC for scoring"
            )
    mean, sd = group.evaluate_many([{endpoint.name: predictions} for predictions in runs])[endpoint.name]
    return [float(mean), float(sd)]


def _write_validation(out_dir: Path, fit: cv.CardFit, endpoint: Endpoint, pool: pd.DataFrame) -> None:
    """The SUBMIT card's 5-fold validation record, as the loop would show it."""
    edges = bins.quantile_bins(pool["Y"].to_numpy(dtype=float))[1] if endpoint.is_regression else None
    payload = {
        "model_card": round_record(model_card.build(
            fit.hypothesis_id, endpoint, fit.unknown, fit.scores, fit.predictions, edges)),
        "coefficient_profile": round_record(coefficients.build(
            fit.hypothesis_id, fit.columns, fit.evidence, with_co_varying=False)),
        "fold_scores": fit.scores,
    }
    text = json.dumps(finite_or_none(payload), indent=1, allow_nan=False)
    (out_dir / "validation.json").write_text(text + "\n", encoding="utf-8", newline="\n")
