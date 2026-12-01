"""model_card: a card's validation score per fold and, for a continuous target, its error by target bin."""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from iliad.endpoints import Endpoint
from iliad.evidence import bins

_FIELD_TOKEN = {"MAE": "MAE", "SPEARMAN": "Spearman", "AUROC": "AUROC", "AUPRC": "AUPRC"}


def val_field(endpoint: Endpoint) -> str:
    """Name of the validation-score field, e.g. "val_Spearman"."""
    return f"val_{_FIELD_TOKEN[endpoint.metric_key]}"


def build(
    hypothesis_id: str,
    endpoint: Endpoint,
    unknown_descriptors: list[str],
    fold_scores: list[float],
    fold_predictions: list[tuple[np.ndarray, np.ndarray]],
    target_edges: np.ndarray | None,
) -> dict[str, Any]:
    """The record at full precision. `fold_predictions` holds (y_true, y_pred) per validation fold."""
    record: dict[str, Any] = {
        "hypothesis_id": hypothesis_id,
        "record_type": "model_card",
        "descriptors_with_nan": [],
        "unknown_descriptors": sorted(unknown_descriptors),
        val_field(endpoint): _mean_sd_splits(fold_scores),
    }
    if endpoint.is_regression:
        record["error_by_target_quantile"] = _error_by_bin(fold_predictions, target_edges)
    return record


def _mean_sd_splits(values: list[float]) -> dict[str, Any]:
    splits = [None if v is None or (isinstance(v, float) and math.isnan(v)) else float(v) for v in values]
    finite = [v for v in splits if v is not None]
    if not finite:
        return {"mean": None, "sd": None, "splits": splits}
    mean = sum(finite) / len(finite)
    sd = math.sqrt(sum((v - mean) ** 2 for v in finite) / len(finite))
    return {"mean": mean, "sd": sd, "splits": splits}


def _error_by_bin(fold_predictions: list[tuple[np.ndarray, np.ndarray]], edges: np.ndarray) -> dict[str, Any]:
    """Mean |residual| and mean signed residual (y_true - y_pred) per target bin, averaged over folds."""
    n_bins = len(edges) - 1
    mae_by_fold: list[list[float | None]] = []
    signed_by_fold: list[list[float | None]] = []
    for y_true, y_pred in fold_predictions:
        residuals = np.asarray(y_true, dtype=float).reshape(-1) - np.asarray(y_pred, dtype=float).reshape(-1)
        abs_residuals = np.abs(residuals)
        assigned = bins.assign(np.asarray(y_true, dtype=float).reshape(-1), edges)
        maes: list[float | None] = []
        signed: list[float | None] = []
        for b in range(n_bins):
            mask = assigned == b
            if not mask.any():
                maes.append(None)
                signed.append(None)
            else:
                maes.append(float(np.mean(abs_residuals[mask])))
                signed.append(float(np.mean(residuals[mask])))
        mae_by_fold.append(maes)
        signed_by_fold.append(signed)
    return {
        "bin_edges": [float(v) for v in edges],
        "mae": [_mean_present([fold[b] for fold in mae_by_fold]) for b in range(n_bins)],
        "signed_residual": [_mean_present([fold[b] for fold in signed_by_fold]) for b in range(n_bins)],
    }


def _mean_present(values: list[float | None]) -> float | None:
    present = np.asarray([v for v in values if v is not None and not math.isnan(v)], dtype=float)
    return float(np.mean(present)) if present.size else None
