"""coefficient_profile: standardised GLM coefficients across folds, their spread, and co-varying descriptors."""

from __future__ import annotations

from typing import Any

import numpy as np

CO_VARYING_TOP_K = 3


def build(
    hypothesis_id: str,
    names: list[str],
    fold_evidence: list[dict[str, Any]],
    with_co_varying: bool,
) -> dict[str, Any]:
    """The record at full precision; `fold_evidence` is GLM.evidence() per fold."""
    co_varying = _co_varying(names, fold_evidence) if with_co_varying else {}
    descriptors: list[dict[str, Any]] = []
    for name in names:
        values = [float(ev["coef"][name]) for ev in fold_evidence if ev["coef"].get(name) is not None]
        if values:
            beta = float(np.mean(values))
            se = float(np.std(values)) if len(values) > 1 else 0.0
            sign = np.sign(beta)
            sign_splits = int(sum(1 for v in values if np.sign(v) == sign))
        else:
            beta, se, sign_splits = None, None, 0
        entry: dict[str, Any] = {"descriptor": name, "beta_std": beta, "se": se, "sign_splits": sign_splits}
        if with_co_varying:
            entry["co_varying"] = co_varying.get(name, [])
        descriptors.append(entry)
    intercepts = [ev["intercept"] for ev in fold_evidence if ev.get("intercept") is not None]
    finite = [v for v in intercepts if np.isfinite(v)]
    return {
        "hypothesis_id": hypothesis_id,
        "record_type": "coefficient_profile",
        "intercept": float(np.mean(finite)) if finite else None,
        "descriptors": descriptors,
    }


def _co_varying(names: list[str], fold_evidence: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """Per descriptor, the CO_VARYING_TOP_K others with the largest |mean Pearson r|; ties keep column order."""
    result: dict[str, list[dict[str, Any]]] = {}
    for name in names:
        candidates: list[tuple[str, float]] = []
        for other in names:
            if other == name:
                continue
            values = [ev["r"][name][other] for ev in fold_evidence if other in ev["r"].get(name, {})]
            if values:
                candidates.append((other, float(np.mean(values))))
        candidates.sort(key=lambda pair: -abs(pair[1]))
        result[name] = [{"descriptor": other, "r": r} for other, r in candidates[:CO_VARYING_TOP_K]]
    return result
