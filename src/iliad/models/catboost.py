"""CatBoost with fixed parameters: library defaults apart from the loss, bootstrap and missing-value mode."""

from __future__ import annotations

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, CatBoostRegressor

from iliad.targets import TargetTransform


def params(is_regression: bool, seed: int) -> dict:
    """CatBoost parameters; everything not listed resolves to CatBoost's defaults."""
    return {
        "loss_function": "MAE" if is_regression else "Logloss",
        "bootstrap_type": "MVS",
        "random_seed": seed,
        "nan_mode": "Min",
        "verbose": 0,
        "allow_writing_files": False,
    }


def fit(X: pd.DataFrame, y: pd.Series, is_regression: bool, seed: int, transform: TargetTransform):
    """Fit one model on descriptor frame X; no evaluation set, so no early stopping."""
    if is_regression:
        model = CatBoostRegressor(**params(True, seed))
        model.fit(X, transform.forward(np.asarray(y, dtype=float)))
    else:
        model = CatBoostClassifier(**params(False, seed))
        model.fit(X, y)
    return model


def predict(model, X: pd.DataFrame, is_regression: bool, transform: TargetTransform) -> np.ndarray:
    """Predictions in target units (probability of class 1 for classification)."""
    if is_regression:
        return transform.inverse(np.asarray(model.predict(X), dtype=float))
    return np.asarray(model.predict_proba(X)[:, 1], dtype=float)
