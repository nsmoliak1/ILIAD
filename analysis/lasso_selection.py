"""Lasso descriptor selection behind Table 2's two lasso rows.

For one endpoint: the lasso path over the descriptor pool, fitted on all of train_val, gives the descriptor set
active at each penalty. Each distinct set is refitted as ILIAD's own GLM on the five stratified folds of
train_val, and its five fold models are scored on the test set by TDC's evaluator. Two sets are reported --
validation-tuned, the best mean validation score, and test-tuned, the best TDC test score.

Usage:
    python analysis/lasso_selection.py --endpoints caco2_wang [--out-dir analysis/out] [--penalties 100]
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, lasso_path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # config.py is at the repository root, which is not on the path for a script

import config  # noqa: E402
from iliad import cv, data, submission  # noqa: E402
from iliad.descriptors import parser  # noqa: E402
from iliad.descriptors.cache import DescriptorCache  # noqa: E402
from iliad.endpoints import Endpoint, get  # noqa: E402
from iliad.evidence import metrics  # noqa: E402
from iliad.folds import stratified_folds  # noqa: E402
from iliad.models import glm  # noqa: E402
from iliad.targets import TargetTransform, glm_transform  # noqa: E402

POOL_JSON = Path(__file__).resolve().parent / "data" / "lasso_pool.json"
N_PENALTIES = 100
MIN_RATIO = 1e-3
SEED = 1
MAX_ITER = 5000
_ROW = "_row"


def pool_nodes(path: Path = POOL_JSON) -> list[parser.Node]:
    """The descriptors the selection chooses from, parsed; raises when any name is not in the registry."""
    names = sorted(json.loads(path.read_text(encoding="utf-8"))["names"])
    nodes, unknown = parser.parse_card(names)
    if unknown:
        raise ValueError(f"{len(unknown)} of the {len(names)} pool descriptors are not registered: {unknown[:5]}")
    return nodes


def design(X: np.ndarray) -> tuple[np.ndarray, list[int]]:
    """ILIAD's GLM preprocessing on the rows given: missing indicators, median impute, z-score."""
    medians = glm._column_medians(X)
    indicators = [j for j in range(X.shape[1]) if bool((~np.isfinite(X[:, j])).any())]
    fill = np.concatenate([medians, np.zeros(len(indicators))]) if indicators else medians
    matrix = glm._impute(glm._append_indicators(X, indicators), fill)
    sd = matrix.std(axis=0)
    return (matrix - matrix.mean(axis=0)) / np.where(sd > 0, sd, 1.0), indicators


def penalty_grid(matrix: np.ndarray, y: np.ndarray, n_penalties: int) -> np.ndarray:
    """glmnet-style penalties: the smallest penalty leaving every coefficient zero, down to MIN_RATIO of it."""
    lambda_max = float(np.max(np.abs(matrix.T @ (y - y.mean())))) / len(y) or 1.0
    return np.logspace(np.log10(lambda_max), np.log10(lambda_max * MIN_RATIO), n_penalties)


def path_sets(
    matrix: np.ndarray, y: np.ndarray, is_regression: bool, indicators: list[int], n_descriptors: int,
    lambdas: np.ndarray,
) -> list[list[int]]:
    """Descriptor indices active at each penalty; a descriptor counts when its column or its indicator is non-zero."""
    if is_regression:
        _, path, _ = lasso_path(matrix, y - y.mean(), alphas=lambdas)
        coefficients = [path[:, k] for k in range(len(lambdas))]
    else:
        coefficients = []
        not_converged = 0
        for penalty in lambdas:
            #! liblinear's C is the inverse of the total penalty, so the glmnet lambda scales with the row count
            model = LogisticRegression(penalty="l1", solver="liblinear", C=1.0 / (len(y) * penalty),
                                       max_iter=MAX_ITER, random_state=SEED)
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                model.fit(matrix, y.astype(int))
            not_converged += sum("converge" in str(w.message).lower() for w in caught)
            coefficients.append(np.ravel(model.coef_))
        if not_converged:
            print(f"  liblinear raised {not_converged} convergence warnings on the path; "
                  "the sets at those penalties may be unreliable", flush=True)
    sets = []
    #! a coefficient of order 1e-17 counts as active, so whether one is exactly zero is a platform effect and
    #! a descriptor count can move by one. The penalty and the TDC score do not move with it.
    for coefficient in coefficients:
        chosen = {j for j in range(n_descriptors) if coefficient[j] != 0}
        chosen |= {indicators[k] for k in range(len(indicators)) if coefficient[n_descriptors + k] != 0}
        sets.append(sorted(chosen))
    return sets


def candidates(lambdas: np.ndarray, sets: list[list[int]]) -> list[dict]:
    """The non-empty descriptor sets of the path, each at the strongest penalty that selects it."""
    seen: set[frozenset[int]] = set()
    out = []
    for penalty, indices in zip(lambdas, sets, strict=True):
        if indices and frozenset(indices) not in seen:
            seen.add(frozenset(indices))
            out.append({"lambda": float(penalty), "idx": indices})
    if not out:
        raise ValueError(f"no penalty on the grid of {len(lambdas)} selected any descriptor")
    return out


def fold_rows(pool: pd.DataFrame, is_regression: bool) -> list[tuple[np.ndarray, np.ndarray]]:
    """Row positions of each (train, validation) fold within `pool`, from the partition the loop itself uses."""
    folds = stratified_folds(pool.assign(**{_ROW: np.arange(len(pool))}), is_regression)
    return [(train[_ROW].to_numpy(), val[_ROW].to_numpy()) for train, val in folds]


def score_set(
    endpoint: Endpoint, transform: TargetTransform, X: np.ndarray, X_test: np.ndarray, y: np.ndarray,
    folds: list[tuple[np.ndarray, np.ndarray]], indices: list[int],
) -> tuple[list[float], list[np.ndarray]]:
    """One descriptor set as the loop fits it: a GLM per fold, scored on that fold's validation rows."""
    scores, runs = [], []
    for train, val in folds:
        model = glm.GLM(endpoint.is_regression, transform).fit(X[train][:, indices], y[train])
        scores.append(float(metrics.score(endpoint.metric, y[val], model.predict(X[val][:, indices]))))
        runs.append(model.predict(X_test[:, indices]))
    return scores, runs


def pick(rows: list[dict], lower_is_better: bool) -> dict[str, dict]:
    """The validation-tuned and test-tuned rows: best mean validation score, and best TDC test score."""
    rows = [row for row in rows if np.all(np.isfinite(row["validation"]))]
    if not rows:
        raise ValueError("no candidate set has a finite validation score on every fold")
    #! a NaN test score wins max() when it comes first, and json.dumps would write a bare NaN
    rows = [row for row in rows if np.isfinite(row["test"][0])]
    if not rows:
        raise ValueError("no candidate set with a finite validation score has a finite TDC test score")
    sign = -1.0 if lower_is_better else 1.0
    best_validation = max(rows, key=lambda row: sign * float(np.mean(row["validation"])))
    best_test = max(rows, key=lambda row: sign * row["test"][0])
    return {
        "validation_tuned": best_validation,
        "test_tuned": best_test,
    }


def select(endpoint: Endpoint, group, cache: DescriptorCache | None, n_penalties: int) -> dict:
    """Run the selection for one endpoint and return the record of its two chosen sets."""
    nodes = pool_nodes()
    print(f"{endpoint.name}: computing {len(nodes)} pool descriptors; the first run on an endpoint computes every "
          "one of them, and later runs read the cache", flush=True)
    pool = data.train_val(group, endpoint)
    test = data.test_set(group, endpoint)
    X_frame = cv._features(pool, nodes, cache)
    columns = list(X_frame.columns)
    X = X_frame.to_numpy(dtype=float)
    X_test = cv._features(test, nodes, cache)[columns].to_numpy(dtype=float)
    y = pool["Y"].to_numpy(dtype=float)

    transform = glm_transform(endpoint, y)
    #* the path is fitted on the scale the GLM is fitted on, which for a classification endpoint is y itself
    target = np.asarray(transform.forward(y), dtype=float)
    matrix, indicators = design(X)
    lambdas = penalty_grid(matrix, target, n_penalties)
    sets = path_sets(matrix, target, endpoint.is_regression, indicators, X.shape[1], lambdas)
    found = candidates(lambdas, sets)
    folds = fold_rows(pool, endpoint.is_regression)
    print(f"{endpoint.name}: {len(columns)} descriptors, {n_penalties} penalties, {len(found)} candidate sets",
          flush=True)

    rows = []
    for k, candidate in enumerate(found, start=1):
        indices = candidate["idx"]
        validation, runs = score_set(endpoint, transform, X, X_test, y, folds, indices)
        mean, sd = submission._evaluate(group, endpoint, runs)
        rows.append({"lambda": candidate["lambda"], "n_descriptors": len(indices),
                     "descriptors": [columns[j] for j in indices], "validation": validation, "test": [mean, sd]})
        print(f"  {k}/{len(found)}  lambda {candidate['lambda']:.6g}  {len(indices):>3} descriptors  "
              f"validation {np.mean(validation):.4f}  test {mean:.3f}", flush=True)

    chosen = pick(rows, endpoint.lower_is_better)
    record = {"endpoint": endpoint.name, "metric": endpoint.metric, "lower_is_better": endpoint.lower_is_better}
    for arm, row in chosen.items():
        record[arm] = {"lambda": row["lambda"], "n_descriptors": row["n_descriptors"],
                       "test_score": row["test"][0], "test_sd": row["test"][1], "descriptors": row["descriptors"]}
    return record


def main() -> None:
    """Select for each endpoint named, write one JSON record each and print the two chosen rows."""
    argument_parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    argument_parser.add_argument("--endpoints", default=config.DATASET, help="comma-separated endpoint names")
    argument_parser.add_argument("--out-dir", type=Path, default=ROOT / "analysis" / "out")
    argument_parser.add_argument("--penalties", type=int, default=N_PENALTIES, help="penalty values on the path")
    args = argument_parser.parse_args()
    if args.penalties < 2:
        argument_parser.error("--penalties must be at least 2: a shorter grid collapses to lambda_max, where no "
                              "descriptor is ever active")
    names = [n.strip() for n in args.endpoints.split(",") if n.strip()]
    if not names:
        argument_parser.error("--endpoints names no endpoint")
    endpoints = [get(name) for name in names]

    if config.THREADS:
        from threadpoolctl import threadpool_limits

        threadpool_limits(limits=config.THREADS)
    group = data.load_group(config.DATA_DIR)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for endpoint in endpoints:
        cache = DescriptorCache(config.CACHE_DIR, endpoint.name) if config.CACHE_DIR else None
        record = select(endpoint, group, cache, args.penalties)
        out = args.out_dir / f"{endpoint.name}.json"
        out.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n")
        for arm in ("validation_tuned", "test_tuned"):
            row = record[arm]
            print(f"{endpoint.name} {arm}: {row['n_descriptors']} descriptors at lambda {row['lambda']!r}, "
                  f"{endpoint.metric_key} {row['test_score']} +/- {row['test_sd']}", flush=True)
        print(f"wrote {out}", flush=True)


if __name__ == "__main__":
    main()
