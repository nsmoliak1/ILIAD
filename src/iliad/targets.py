"""Target transforms for the GLM and for CatBoost, and their inverses."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.special import expit, logit

from iliad.endpoints import Endpoint

GLM_LOG_MIN_ORDERS = 1.0
CATBOOST_LOG_MIN_ORDERS = 2.0
_BOUNDED_UNITS: dict[str, tuple[float, float]] = {"%": (0.0, 100.0)}
_LOGIT_EPS = 1e-6


@dataclass(frozen=True)
class TargetTransform:
    """A target transform: "none", "log10", or "logit" over `bounds`."""

    kind: str = "none"
    bounds: tuple[float, float] | None = None

    def forward(self, y: np.ndarray) -> np.ndarray:
        """Target units -> the scale the model is fitted on."""
        if self.kind == "none":
            return y
        if self.kind == "log10":
            return np.log10(y)
        lo, hi = self.bounds
        return logit(np.clip((y - lo) / (hi - lo), _LOGIT_EPS, 1.0 - _LOGIT_EPS))

    def inverse(self, p: np.ndarray) -> np.ndarray:
        """Model scale -> target units."""
        if self.kind == "none":
            return p
        if self.kind == "log10":
            return np.power(10.0, p)
        lo, hi = self.bounds
        return lo + (hi - lo) * expit(p)

    def to_dict(self) -> dict:
        """JSON-serialisable form."""
        return {"kind": self.kind, "bounds": list(self.bounds) if self.bounds else None}

    @classmethod
    def from_dict(cls, payload: dict) -> TargetTransform:
        """Inverse of to_dict."""
        bounds = payload.get("bounds")
        return cls(kind=payload["kind"], bounds=tuple(bounds) if bounds else None)


def _log_span(y: np.ndarray) -> float | None:
    """Orders of magnitude spanned by y, or None when y is not strictly positive."""
    y_min = float(np.min(y))
    if y_min <= 0.0:
        return None
    return float(np.log10(float(np.max(y))) - np.log10(y_min))


def glm_transform(endpoint: Endpoint, y_train: np.ndarray) -> TargetTransform:
    """Logit for a bounded unit, log10 over at least GLM_LOG_MIN_ORDERS orders, else none."""
    if not endpoint.is_regression:
        return TargetTransform()
    if endpoint.unit in _BOUNDED_UNITS:
        return TargetTransform("logit", _BOUNDED_UNITS[endpoint.unit])
    span = _log_span(np.asarray(y_train, dtype=float))
    return TargetTransform("log10") if span is not None and span >= GLM_LOG_MIN_ORDERS else TargetTransform()


def catboost_transform(endpoint: Endpoint, y_train: np.ndarray) -> TargetTransform:
    """log10 over at least CATBOOST_LOG_MIN_ORDERS orders, else none; no bounded-unit rule."""
    if not endpoint.is_regression:
        return TargetTransform()
    span = _log_span(np.asarray(y_train, dtype=float))
    return TargetTransform("log10") if span is not None and span >= CATBOOST_LOG_MIN_ORDERS else TargetTransform()
