"""chemistry_prior: how often each RDKit fragment class occurs in each target bin of train_val."""

from __future__ import annotations

from typing import Any

import pandas as pd

from iliad.descriptors import parser
from iliad.descriptors.backends import rdkit
from iliad.descriptors.cache import DescriptorCache
from iliad.descriptors.compute import compute
from iliad.endpoints import Endpoint
from iliad.evidence import bins
from iliad.rounding import round_sf


def build(endpoint: Endpoint, pool: pd.DataFrame, cache: DescriptorCache | None) -> dict[str, Any]:
    """The record; values are already rounded for the LLM."""
    names = rdkit.FRAGMENT_NAMES
    counts = compute(pool["Drug"], pool["Drug_ID"], [parser.parse(name) for name in names], cache)
    present = counts.fillna(0).to_numpy() >= 1
    y = pool["Y"].to_numpy(dtype=float)

    if endpoint.is_regression:
        assigned, edges = bins.quantile_bins(y)
        n_bins = bins.PROFILE_BINS
        bin_edges: list[Any] = [round_sf(float(e)) for e in edges]
    else:
        assigned, n_bins = y.astype(int), 2
        bin_edges = list(range(n_bins))

    fragments = []
    for j, name in enumerate(names):
        by_bin = [int(present[assigned == b, j].sum()) for b in range(n_bins)]
        if any(by_bin):
            fragments.append({"fragment": name, "count_by_Y_bin": by_bin})
    return {
        "record_type": "chemistry_prior",
        "bin_edges": bin_edges,
        "unit": endpoint.unit,
        "occupancy_by_Y_bin": [int((assigned == b).sum()) for b in range(n_bins)],
        "n_fragments": len(fragments),
        "fragments": fragments,
    }
