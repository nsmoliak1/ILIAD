"""session_descriptors: every descriptor fitted so far, summarised over train_val and along the target bins."""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd

from iliad.descriptors import parser
from iliad.descriptors.cache import DescriptorCache
from iliad.descriptors.compute import compute
from iliad.descriptors.parser import Node
from iliad.descriptors.registry import UnknownDescriptorError
from iliad.endpoints import Endpoint
from iliad.evidence import bins
from iliad.rounding import round_sf, round_sf_or_int

logger = logging.getLogger(__name__)


def build(
    endpoint: Endpoint,
    pool: pd.DataFrame,
    names: set[str],
    prior: dict[str, Any],
    cache: DescriptorCache | None,
) -> dict[str, Any]:
    """The record; values are already rounded for the LLM."""
    ordered = sorted(names)
    nodes: dict[str, Node] = {}
    for name in ordered:
        try:
            nodes[name] = parser.parse(name)
        except (UnknownDescriptorError, ValueError) as exc:
            logger.warning("Session summary: could not read descriptor %r (%s); leaving it out", name, exc)
    frame = _values(pool, list(nodes.values()), cache)

    assigned, n_bins = bins.target_bins(pool["Y"].to_numpy(dtype=float), endpoint.is_regression)
    with_quartiles = not endpoint.is_regression
    descriptors = []
    for name in ordered:
        column = nodes[name].column if name in nodes else None
        if column is None or column not in frame.columns:
            descriptors.append(_entry(name, np.full(len(pool), np.nan), assigned, n_bins, with_quartiles))
        else:
            values = frame[column].to_numpy(dtype=float)
            descriptors.append(_entry(name, values, assigned, n_bins, with_quartiles))
    return {
        "record_type": "session_descriptors",
        "bin_edges": prior["bin_edges"],
        "unit": prior["unit"],
        "occupancy_by_Y_bin": [int((assigned == b).sum()) for b in range(n_bins)],
        "n_descriptors": len(ordered),
        "descriptors": descriptors,
    }


def _values(pool: pd.DataFrame, nodes: list[Node], cache: DescriptorCache | None) -> pd.DataFrame:
    """All columns at once; if that fails, column by column, dropping the ones that fail."""
    if not nodes:
        return pd.DataFrame(index=range(len(pool)))
    try:
        return compute(pool["Drug"], pool["Drug_ID"], nodes, cache)
    except Exception as exc:
        logger.warning("Session summary: computing the descriptors together failed (%s); trying them one by one",
                       exc)
    frames = []
    for node in nodes:
        try:
            frames.append(compute(pool["Drug"], pool["Drug_ID"], [node], cache))
        except Exception as exc:
            logger.warning("Session summary: descriptor %r failed (%s); leaving it out", node.column, exc)
    if not frames:
        return pd.DataFrame(index=range(len(pool)))
    combined = pd.concat(frames, axis=1)
    return combined.loc[:, ~combined.columns.duplicated()]


def _entry(name: str, values: np.ndarray, assigned: np.ndarray, n_bins: int, with_quartiles: bool) -> dict[str, Any]:
    """Whole-population scalars, then per-bin mean (and quartiles for a two-class target)."""
    q1: list[float | None] = []
    means: list[float | None] = []
    q3: list[float | None] = []
    for b in range(n_bins):
        in_bin = values[assigned == b]
        finite = in_bin[~np.isnan(in_bin)]
        if finite.size == 0:
            q1.append(None)
            means.append(None)
            q3.append(None)
            continue
        quartile_1, quartile_3 = np.nanquantile(finite, [0.25, 0.75])
        q1.append(round_sf(float(quartile_1)))
        means.append(round_sf(float(np.nanmean(finite))))
        q3.append(round_sf(float(quartile_3)))

    entry: dict[str, Any] = {"descriptor": name, **_population(values)}
    if with_quartiles:
        entry["Q1_by_Y_bin"] = q1
    entry["mean_by_Y_bin"] = means
    if with_quartiles:
        entry["Q3_by_Y_bin"] = q3
    return entry


def _population(values: np.ndarray) -> dict[str, Any]:
    """n_distinct, min, p10, p90 and max over all molecules; integral columns keep exact integers."""
    finite = values[~np.isnan(values)]
    if finite.size == 0:
        return {"n_distinct": 0, "min": None, "p10": None, "p90": None, "max": None}
    integral = bool(np.all(finite == np.round(finite)))
    p10, p90 = np.nanquantile(finite, [0.1, 0.9], method="nearest" if integral else "linear")
    return {
        "n_distinct": int(np.unique(finite).size),
        "min": round_sf_or_int(float(finite.min()), integral),
        "p10": round_sf_or_int(float(p10), integral),
        "p90": round_sf_or_int(float(p90), integral),
        "max": round_sf_or_int(float(finite.max()), integral),
    }
