"""Stratified k-fold partition of train_val."""

from __future__ import annotations

import pandas as pd
from sklearn.model_selection import KFold, StratifiedKFold

N_FOLDS = 5
SPLIT_SEED = 1
_MAX_STRATA_BINS = 5

Fold = tuple[pd.DataFrame, pd.DataFrame]


def stratified_folds(pool: pd.DataFrame, is_regression: bool) -> list[Fold]:
    """N_FOLDS (train, val) frames over `pool`, stratified on class or on target quantile bins."""
    pool = pool.reset_index(drop=True)
    strata = _regression_strata(pool["Y"]) if is_regression else _class_strata(pool["Y"])
    if strata is None:
        splitter: KFold | StratifiedKFold = KFold(n_splits=N_FOLDS, shuffle=True, random_state=SPLIT_SEED)
    else:
        splitter = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=SPLIT_SEED)
    return [
        (pool.iloc[train_idx].reset_index(drop=True), pool.iloc[val_idx].reset_index(drop=True))
        for train_idx, val_idx in splitter.split(pool, strata)
    ]


def _class_strata(y: pd.Series) -> pd.Series:
    labels = y.astype(int)
    smallest = int(labels.value_counts().min())
    if smallest < N_FOLDS:
        raise ValueError(f"Smallest class has {smallest} rows; stratified {N_FOLDS}-fold needs at least {N_FOLDS}.")
    return labels


def _regression_strata(y: pd.Series) -> pd.Series | None:
    """Quantile bins of y, shrinking the bin count until every bin holds a full fold; None if impossible."""
    for n_bins in range(_MAX_STRATA_BINS, 1, -1):
        bins = pd.qcut(y, n_bins, labels=False, duplicates="drop")
        if bins.nunique() >= 2 and int(bins.value_counts().min()) >= N_FOLDS:
            return bins
    return None
