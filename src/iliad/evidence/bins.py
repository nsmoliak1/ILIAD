"""Target bins: quantile bins for a continuous target, one bin per class otherwise."""

from __future__ import annotations

import numpy as np

PROFILE_BINS = 5


def assign(y: np.ndarray, edges: np.ndarray) -> np.ndarray:
    """0-based bin index of each y under `edges`; edges[0] == edges[1] marks a peeled point mass as bin 0."""
    if edges[0] == edges[1]:
        return np.where(y <= edges[0], 0, np.digitize(y, edges[2:-1]) + 1).astype(int)
    return np.digitize(y, edges[1:-1]).astype(int)


def quantile_bins(y: np.ndarray, n_bins: int = PROFILE_BINS) -> tuple[np.ndarray, np.ndarray]:
    """(bin index, edges) over y's quantiles; a low point mass (e.g. a detection floor) gets its own bin 0."""
    edges = np.quantile(y, np.linspace(0.0, 1.0, n_bins + 1))
    if n_bins >= 2 and edges[0] == edges[1]:
        mass = edges[0]
        above = y[y > mass]
        if above.size >= n_bins - 1:
            interior = np.quantile(above, np.linspace(0.0, 1.0, n_bins)[1:-1])
            edges = np.concatenate([[mass, mass], interior, [float(above.max())]])
    return assign(y, edges), edges


def target_bins(y: np.ndarray, is_regression: bool) -> tuple[np.ndarray, int]:
    """(bin index, number of bins) along the target axis."""
    y = np.asarray(y, dtype=float)
    if is_regression:
        return quantile_bins(y)[0], PROFILE_BINS
    return y.astype(int), 2
