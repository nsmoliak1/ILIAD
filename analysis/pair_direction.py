"""Direction accuracy of each model and of matched-pair analysis on the oral-toxicity pairs, with bootstrap intervals.

Reproduces the percentages the paper reports for the property-based design result: the share of matched molecular
pairs whose predicted change has the measured change's sign, split by whether matched-pair analysis predicts a
direction for the pair's substitution.

Usage:
    python analysis/pair_direction.py [--draws 2000] [--seed 0] [--out <csv>]
"""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PAIRS_CSV = ROOT / "figures" / "fig3_matched_pairs_oral_toxicity" / "direction_pairs.csv"

#* Kramer 2018 p. 10: the rule needs at least this many other pairs carrying the substitution
MIN_RULE_PAIRS = 6
DRAWS = 2000
SEED = 0
INTERVAL = (2.5, 97.5)

ARMS: dict[str, str] = {
    "iliad_boost": "ILIAD-Boost",
    "iliad_linear": "ILIAD-linear",
    "basic_linear": "Basic-linear",
    "lookup": "Matched-pair analysis",
}
#note the rule's column is named the other way round in the per-pair file
CORRECT_COLUMN: dict[str, str] = {arm: f"correct_{arm}" for arm in ARMS} | {"lookup": "lookup_correct"}
#* each difference is reported only where both of its arms have a comparable figure
DIFFERENCES: tuple[tuple[str, str], ...] = (
    ("iliad_linear", "basic_linear"),
    ("iliad_linear", "iliad_boost"),
    ("iliad_boost", "lookup"),
    ("iliad_linear", "lookup"),
    ("basic_linear", "lookup"),
)
SLICES = ("all", "predicted", "not_predicted")
#! the rule scores only the pairs it covers, so its share over every pair would rest on 7,975 of 41,898 and
#! would not compare with a model's: it is reported on the covered slice alone, and so is any difference to it
RULE = "lookup"
RULE_SLICE = "predicted"


def _float(text: str) -> float:
    """A CSV cell as a float, with the empty cell as NaN."""
    return float(text) if text not in ("", "nan", "NA") else float("nan")


def load(path: Path) -> tuple[dict[str, np.ndarray], np.ndarray, np.ndarray]:
    """Per-arm correctness (NaN where the arm gives no direction), each pair's rule transformation, and the slice."""
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    correct = {arm: np.array([_float(r[CORRECT_COLUMN[arm]]) for r in rows]) for arm in ARMS}
    #* the rule is keyed on its transformation, so that is the unit a draw resamples, not the raw substitution
    transformation = np.array([r["rule_t"] for r in rows])
    pool = np.array([_float(r["n_pool_pairs"]) for r in rows])
    median = np.array([_float(r["rule_median"]) for r in rows])
    #! the rule covers a pair only when its fold-excluded median is finite and non-zero: 8 pairs reach MIN_RULE_PAIRS
    #! with a median of exactly zero, so they predict nothing and belong to the uncovered slice. NaN != 0 is True.
    predicted = (pool >= MIN_RULE_PAIRS) & np.isfinite(median) & (median != 0.0)
    #! the rule has no comparable figure off its covered slice, so those 8 pairs must not score it either
    correct["lookup"] = np.where(predicted, correct["lookup"], np.nan)
    return correct, transformation, predicted


def _clusters(transformation: np.ndarray) -> np.ndarray:
    """Transformation of each pair as an integer label; a bootstrap draw resamples these, not the pairs."""
    index: dict[str, int] = defaultdict(lambda: len(index))
    return np.array([index[t] for t in transformation], dtype=np.int64)


def _by_cluster(values: np.ndarray, cluster: np.ndarray, n_clusters: int) -> tuple[np.ndarray, np.ndarray]:
    """Per cluster: the number of pairs the arm scored, and how many of those it got right."""
    scored = np.isfinite(values)
    counts = np.bincount(cluster[scored], minlength=n_clusters).astype(float)
    hits = np.bincount(cluster[scored], weights=values[scored], minlength=n_clusters)
    return hits, counts


def _share(hits: np.ndarray, counts: np.ndarray, idx: np.ndarray | None = None) -> float:
    """Percentage correct over the clusters given, or over all of them when `idx` is None."""
    h, c = (hits[idx], counts[idx]) if idx is not None else (hits, counts)
    total = c.sum()
    return 100.0 * h.sum() / total if total else float("nan")


def estimate(correct: dict[str, np.ndarray], transformation: np.ndarray, keep: np.ndarray,
             draws: int, seed: int, rule_comparable: bool) -> dict[str, dict[str, float]]:
    """Each arm's percentage and each difference's, with a percentile interval from `draws` cluster resamples."""
    cluster = _clusters(transformation[keep])
    n_clusters = int(cluster.max()) + 1 if cluster.size else 0
    kept = {arm: values[keep] for arm, values in correct.items()}
    if not rule_comparable:
        kept = {arm: values for arm, values in kept.items() if arm != RULE}
    if n_clusters == 0:
        return {}

    agg = {arm: _by_cluster(values, cluster, n_clusters) for arm, values in kept.items()}
    paired = {}
    for first, second in DIFFERENCES:
        if not rule_comparable and RULE in (first, second):
            continue
        both = np.isfinite(kept[first]) & np.isfinite(kept[second])
        if not both.any():
            continue
        masked_first = np.where(both, kept[first], np.nan)
        masked_second = np.where(both, kept[second], np.nan)
        paired[(first, second)] = (_by_cluster(masked_first, cluster, n_clusters),
                                   _by_cluster(masked_second, cluster, n_clusters))

    out: dict[str, dict[str, float]] = {}
    for arm, (hits, counts) in agg.items():
        if counts.sum():
            out[ARMS[arm]] = {"point": _share(hits, counts), "n": int(counts.sum())}
    for (first, second), ((h1, c1), (h2, c2)) in paired.items():
        label = f"{ARMS[first]} - {ARMS[second]}"
        out[label] = {"point": _share(h1, c1) - _share(h2, c2), "n": int(c1.sum())}

    #* one draw serves every arm and every difference, so a paired difference uses the same draws as its two arms
    rng = np.random.default_rng(seed)
    samples: dict[str, list[float]] = defaultdict(list)
    for _ in range(draws):
        idx = rng.integers(0, n_clusters, n_clusters)
        for arm, (hits, counts) in agg.items():
            if counts.sum():
                samples[ARMS[arm]].append(_share(hits, counts, idx))
        for (first, second), ((h1, c1), (h2, c2)) in paired.items():
            samples[f"{ARMS[first]} - {ARMS[second]}"].append(_share(h1, c1, idx) - _share(h2, c2, idx))

    for label, drawn in samples.items():
        lo, hi = np.percentile(np.asarray(drawn), INTERVAL)
        out[label]["lo"] = float(lo)
        out[label]["hi"] = float(hi)
    return out


def run(path: Path, draws: int, seed: int) -> dict[str, dict[str, dict[str, float]]]:
    """Every arm and difference, for all pairs and for each side of the rule's coverage."""
    correct, transformation, predicted = load(path)
    keeps = {"all": np.ones(predicted.shape, dtype=bool), "predicted": predicted,
             "not_predicted": ~predicted}
    return {name: estimate(correct, transformation, keep, draws, seed, name == RULE_SLICE)
            for name, keep in keeps.items()}


def _cell(entry: dict[str, float] | None, signed: bool = False) -> str:
    """One table cell: the percentage with its interval, or `---` where the arm has no comparable figure."""
    if entry is None:
        return "---"
    fmt = "+.1f" if signed else ".1f"
    if "lo" not in entry:
        return f"{entry['point']:{fmt}}"
    return f"{entry['point']:{fmt}} [{entry['lo']:{fmt}}, {entry['hi']:{fmt}}]"


def main() -> None:
    """Print the direction table and optionally write it as a CSV."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pairs", type=Path, default=PAIRS_CSV, help="per-pair scored file")
    parser.add_argument("--draws", type=int, default=DRAWS, help="bootstrap draws")
    parser.add_argument("--seed", type=int, default=SEED, help="bootstrap seed")
    parser.add_argument("--out", type=Path, help="write the table here as CSV")
    args = parser.parse_args()
    if args.draws < 0:
        parser.error("--draws must be 0 or more; 0 prints the point estimates with no interval")

    table = run(args.pairs, args.draws, args.seed)
    arm_labels = [ARMS[a] for a in ARMS]
    diff_labels = [f"{ARMS[f]} - {ARMS[s]}" for f, s in DIFFERENCES]
    counts = {name: table[name].get(ARMS["iliad_linear"], {}).get("n", 0) for name in SLICES}
    width = max(len(label) for label in arm_labels + diff_labels) + 2

    interval = " [95% interval]" if args.draws else ""
    print(f"Direction correct, %{interval}   draws={args.draws} seed={args.seed}")
    print(f"{'':{width}}{'All pairs':>24}{'Predicted':>24}{'Not predicted':>24}")
    header = "".join(f"{'n=' + str(counts[name]):>24}" for name in SLICES)
    print(f"{'':{width}}{header}")
    for label in arm_labels:
        cells = "".join(f"{_cell(table[name].get(label)):>24}" for name in SLICES)
        print(f"{label:{width}}{cells}")
    print(f"\n{'Paired difference, percentage points' + interval:{width}}")
    for label in diff_labels:
        cells = "".join(f"{_cell(table[name].get(label), signed=True):>24}" for name in SLICES)
        print(f"{label:{width}}{cells}")

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["row", "slice", "n", "percent", "interval_low", "interval_high"])
            for name in SLICES:
                for label in arm_labels + diff_labels:
                    entry = table[name].get(label)
                    if entry:
                        low, high = (f"{entry[k]:.6f}" if k in entry else "" for k in ("lo", "hi"))
                        writer.writerow([label, name, entry["n"], f"{entry['point']:.6f}", low, high])
        print(f"\nwrote {args.out}")


if __name__ == "__main__":
    main()
