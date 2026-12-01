"""Unpenalised canonical-link GLM: identity link for regression, logit link for classification.

Preprocessing is fitted on the training rows only: train-median imputation, one missing-indicator
column per descriptor that is NaN somewhere in train, then z-scoring. Coefficients are therefore
standardised (target units, or log-odds, per 1 sd of the descriptor).
"""

from __future__ import annotations

import warnings
from typing import Any

import numpy as np
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

from iliad.targets import TargetTransform

MAX_ITER = 5000
_CONDITION_NUMBER_CAP = 1000.0


class GLM:
    """One fitted GLM with its preprocessing."""

    def __init__(self, is_regression: bool, transform: TargetTransform) -> None:
        self.is_regression = is_regression
        self.transform = transform if is_regression else TargetTransform()
        self.medians: np.ndarray | None = None
        self.indicator_columns: list[int] = []
        self.mean: np.ndarray | None = None
        self.sd: np.ndarray | None = None
        self.coef: np.ndarray | None = None
        self.intercept: float = 0.0
        self.converged = True
        self._model: Any = None
        self._train_design: np.ndarray | None = None

    def fit(self, X: np.ndarray, y: np.ndarray) -> GLM:
        """Fit on raw descriptor matrix X (NaN allowed) and target y in target units."""
        X = np.asarray(X, dtype=float)
        medians = _column_medians(X)
        self.indicator_columns = [j for j in range(X.shape[1]) if bool((~np.isfinite(X[:, j])).any())]
        self.medians = (
            np.concatenate([medians, np.zeros(len(self.indicator_columns))]) if self.indicator_columns else medians
        )
        design = _impute(_append_indicators(X, self.indicator_columns), self.medians)
        self.mean = design.mean(axis=0)
        sd = design.std(axis=0)
        self.sd = np.where(sd > 0, sd, 1.0)
        design = (design - self.mean) / self.sd

        target = self.transform.forward(np.asarray(y, dtype=float))
        self._model = LinearRegression() if self.is_regression else LogisticRegression(penalty=None, max_iter=MAX_ITER)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            self._model.fit(design, target if self.is_regression else target.astype(int))
        self.converged = not any("converge" in str(w.message).lower() for w in caught)
        self.coef = np.ravel(self._model.coef_).astype(float)
        self.intercept = float(np.ravel(np.atleast_1d(self._model.intercept_))[0])
        self._train_design = design
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predictions in target units (probability of class 1 for classification)."""
        X = np.asarray(X, dtype=float)
        if X.shape[0] == 0:
            return np.empty(0, dtype=float)
        design = (_impute(_append_indicators(X, self.indicator_columns), self.medians) - self.mean) / self.sd
        if self._model is not None:
            raw = self._model.predict(design) if self.is_regression else self._model.predict_proba(design)[:, 1]
        else:
            linear = design @ self.coef + self.intercept
            raw = linear if self.is_regression else expit(linear)
        return self.transform.inverse(np.asarray(raw, dtype=float))

    def evidence(self, names: list[str]) -> dict[str, Any]:
        """Per-fold evidence on the fitted training design: coefficients, VIF, pairwise r, conditioning."""
        design = self._train_design
        coef = {name: float(self.coef[j]) for j, name in enumerate(names) if j < len(self.coef)}
        vif = _vif(design)
        live = [j for j in range(min(len(names), design.shape[1])) if np.ptp(design[:, j]) > 0]
        r: dict[str, dict[str, float]] = {}
        if len(live) > 1:
            corr = np.corrcoef(design[:, live], rowvar=False)
            for a, ja in enumerate(live):
                for b, jb in enumerate(live):
                    if a != b and np.isfinite(corr[a, b]):
                        r.setdefault(names[ja], {})[names[jb]] = float(corr[a, b])
        try:
            condition_number = min(float(np.linalg.cond(design)), _CONDITION_NUMBER_CAP)
        except np.linalg.LinAlgError:
            condition_number = float("nan")
        vif_by_name = {
            name: (float(vif[j]) if np.isfinite(vif[j]) else None) for j, name in enumerate(names) if j < len(vif)
        }
        return {
            "coef": coef,
            "vif": vif_by_name,
            "r": r,
            "intercept": self.intercept,
            "condition_number": condition_number,
            "converged": self.converged,
        }

    def to_dict(self, columns: list[str]) -> dict[str, Any]:
        """Portable JSON form: everything needed to predict from raw descriptor values."""
        return {
            "model": "glm",
            "task": "regression" if self.is_regression else "classification",
            "columns": list(columns),
            "transform": self.transform.to_dict(),
            "indicator_columns": list(self.indicator_columns),
            "medians": self.medians.tolist(),
            "mean": self.mean.tolist(),
            "sd": self.sd.tolist(),
            "coef": self.coef.tolist(),
            "intercept": self.intercept,
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> GLM:
        """Rebuild a fitted GLM from to_dict output; predicts without scikit-learn."""
        glm = cls(payload["task"] == "regression", TargetTransform.from_dict(payload["transform"]))
        glm.indicator_columns = list(payload["indicator_columns"])
        glm.medians = np.asarray(payload["medians"], dtype=float)
        glm.mean = np.asarray(payload["mean"], dtype=float)
        glm.sd = np.asarray(payload["sd"], dtype=float)
        glm.coef = np.asarray(payload["coef"], dtype=float)
        glm.intercept = float(payload["intercept"])
        return glm


def _column_medians(X: np.ndarray) -> np.ndarray:
    """Finite per-column median; columns with no finite value -> 0."""
    finite = np.where(np.isfinite(X), X, np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        med = np.nanmedian(finite, axis=0)
    return np.where(np.isfinite(med), med, 0.0)


def _append_indicators(X: np.ndarray, columns: list[int]) -> np.ndarray:
    """X with one 1/0 missing flag per listed column appended, read from X's own rows."""
    if not columns:
        return X
    return np.hstack([X, (~np.isfinite(X[:, columns])).astype(float)])


def _impute(X: np.ndarray, fill: np.ndarray) -> np.ndarray:
    """Replace non-finite cells with the per-column fill value."""
    bad = ~np.isfinite(X)
    return np.where(bad, np.broadcast_to(fill, X.shape), X) if bad.any() else X


def _vif(design: np.ndarray) -> np.ndarray:
    """VIF per column as 1 / (1 - R^2) of that column on the rest; NaN when exactly reproducible."""
    n_rows, n_features = design.shape
    if n_features < 2:
        return np.ones(n_features, dtype=float)
    out = np.full(n_features, float("nan"), dtype=float)
    for j in range(n_features):
        xj = design[:, j]
        sst = float(np.sum((xj - xj.mean()) ** 2))
        if sst <= 0.0:
            continue
        others = np.hstack([np.delete(design, j, axis=1), np.ones((n_rows, 1))])
        try:
            coef, *_ = np.linalg.lstsq(others, xj, rcond=None)
        except np.linalg.LinAlgError:
            continue
        r_squared = 1.0 - float(np.sum((xj - others @ coef) ** 2)) / sst
        if r_squared < 1.0 - 1e-10:
            out[j] = 1.0 / (1.0 - r_squared)
    return out
