"""The benchmark metric of each endpoint, computed on one validation fold."""

from __future__ import annotations

import numpy as np
from scipy.stats import spearmanr
from sklearn.metrics import average_precision_score, mean_absolute_error, roc_auc_score


def score(metric: str, y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Metric value; NaN when a ranking metric is undefined (a fold holding one class)."""
    y_true = np.asarray(y_true, dtype=float).reshape(-1)
    y_pred = np.asarray(y_pred, dtype=float).reshape(-1)
    if metric == "mae":
        return float(mean_absolute_error(y_true, y_pred))
    if metric == "spearman":
        return float(spearmanr(y_true, y_pred)[0])
    scorer = roc_auc_score if metric == "auroc" else average_precision_score
    try:
        return float(scorer(y_true, y_pred))
    except ValueError:
        return float("nan")
