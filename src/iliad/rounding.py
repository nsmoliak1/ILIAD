"""Significant-figure rounding for values shown to the LLM, and strict-JSON cleaning."""

from __future__ import annotations

import math
from typing import Any

SIGNIFICANT_FIGURES = 3
_EXACT_INT_CAP = 1_000_000
_SMALLEST_MAGNITUDE = -300


def round_sf(value: Any, digits: int = SIGNIFICANT_FIGURES) -> float | None:
    """Round to `digits` significant figures; None for non-finite or non-numeric input."""
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v):
        return None
    if v == 0.0:
        return 0.0
    magnitude = math.floor(math.log10(abs(v)))
    if magnitude < _SMALLEST_MAGNITUDE:
        return 0.0
    factor = 10 ** (digits - magnitude - 1)
    return round(v * factor) / factor


def round_sf_or_int(value: float, integral: bool, digits: int = SIGNIFICANT_FIGURES) -> float | int | None:
    """Like round_sf, but an integral value stays an exact int below one million."""
    if not integral:
        return round_sf(value, digits)
    if math.isfinite(value) and abs(value) < _EXACT_INT_CAP:
        return int(round(value))
    rounded = round_sf(value, digits)
    return None if rounded is None else int(round(rounded))


def round_record(obj: Any, digits: int = SIGNIFICANT_FIGURES) -> Any:
    """Copy of a nested dict/list structure with every float rounded to `digits` significant figures."""
    if isinstance(obj, dict):
        return {k: round_record(v, digits) for k, v in obj.items()}
    if isinstance(obj, list):
        return [round_record(item, digits) for item in obj]
    if isinstance(obj, float):
        return round_sf(obj, digits)
    return obj


def finite_or_none(obj: Any) -> Any:
    """Copy of a nested dict/list structure with NaN and infinite floats replaced by None."""
    if isinstance(obj, dict):
        return {k: finite_or_none(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [finite_or_none(item) for item in obj]
    if isinstance(obj, float) and not math.isfinite(obj):
        return None
    return obj
