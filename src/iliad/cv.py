"""Cross-validated GLM fit of one card on the train_val folds."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from iliad.descriptors import parser
from iliad.descriptors.cache import DescriptorCache
from iliad.descriptors.compute import compute
from iliad.endpoints import Endpoint
from iliad.evidence import metrics
from iliad.folds import Fold
from iliad.models.glm import GLM
from iliad.targets import glm_transform


@dataclass
class CardFit:
    """A card fitted on every fold."""

    hypothesis_id: str
    columns: list[str]
    unknown: list[str]
    scores: list[float] = field(default_factory=list)
    predictions: list[tuple[np.ndarray, np.ndarray]] = field(default_factory=list)
    evidence: list[dict[str, Any]] = field(default_factory=list)
    models: list[GLM] = field(default_factory=list)
    val_drug_ids: list[list[str]] = field(default_factory=list)


def fit_card(
    hypothesis_id: str,
    descriptors: list[str],
    endpoint: Endpoint,
    folds: list[Fold],
    cache: DescriptorCache | None,
) -> CardFit:
    """Fit the card's GLM on each fold's train rows, on one train_val-wide target scale; score on validation rows."""
    nodes, unknown = parser.parse_card(descriptors)
    if not nodes:
        raise ValueError(f"No descriptor in hypothesis {hypothesis_id!r} resolved; unknown: {unknown}")
    transform = glm_transform(endpoint, np.concatenate([folds[0][0]["Y"], folds[0][1]["Y"]]).astype(float))
    result: CardFit | None = None
    for train, val in folds:
        X_train = _features(train, nodes, cache)
        X_val = _features(val, nodes, cache)
        if result is None:
            result = CardFit(hypothesis_id, list(X_train.columns), unknown)
        y_train = train["Y"].to_numpy(dtype=float)
        y_val = val["Y"].to_numpy(dtype=float)
        model = GLM(endpoint.is_regression, transform)
        model.fit(X_train.to_numpy(dtype=float), y_train)
        y_pred = model.predict(X_val.to_numpy(dtype=float))
        result.scores.append(metrics.score(endpoint.metric, y_val, y_pred))
        result.predictions.append((y_val, y_pred))
        result.evidence.append(model.evidence(result.columns))
        result.models.append(model)
        result.val_drug_ids.append([str(d) for d in val["Drug_ID"]])
    return result


def _features(frame: pd.DataFrame, nodes: list[parser.Node], cache: DescriptorCache | None) -> pd.DataFrame:
    """Descriptor matrix of one split, columns sorted by name."""
    X = compute(frame["Drug"], frame["Drug_ID"], nodes, cache)
    return X[sorted(X.columns)]
