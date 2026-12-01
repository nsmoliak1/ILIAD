"""Reproduce the numeric columns of Table 2 (ablation rows) from the TDC board snapshot and per-endpoint scores."""

from __future__ import annotations

import argparse
import csv
import math
from collections.abc import Sequence
from pathlib import Path

import pandas as pd
from scipy.stats import wilcoxon

HERE = Path(__file__).resolve().parent
BOARD_CSV = HERE / "data" / "tdc_admet_leaderboard.csv"
PER_ENDPOINT_CSV = HERE.parent / "figures" / "table2_ablations" / "per_endpoint.csv"

GENERALIST_MIN_BOARDS = 21
GENERALIST_COHORT = (
    "AttentiveFP",
    "AttrMasking",
    "Basic ML",
    "CFA",
    "CNN (DeepPurpose)",
    "Chemprop",
    "Chemprop-RDKit",
    "ContextPred",
    "DeepMol (AutoML)",
    "Euclia ML model",
    "GCN",
    "MapLight",
    "MapLight + GNN",
    "MiniMol",
    "Morgan + MLP (DeepPurpose)",
    "NeuralFP",
    "RDKit2D + MLP (DeepPurpose)",
)
EXCLUDED = ("bioavailability_ma",)  # ranks 5-20 on the published table duplicate another endpoint's

ARMS = (
    ("iliad", "ILIAD-linear"),
    ("one_shot", "Without iteration"),
    ("bare_one_shot", "Without iteration or prompt package"),
    ("basic_linear", "Basic-linear"),
    ("lasso_val", "Lasso regression, validation-tuned"),
    ("lasso_test", "Lasso regression, test-tuned"),
)
REFERENCE_ARM = "iliad"
HOLM_FAMILY = tuple(arm for arm, _ in ARMS if arm != REFERENCE_ARM)
N_ENDPOINTS = 21


def rank_alone(score: float, others: Sequence[float], lower_is_better: bool) -> int:
    """Return 1 plus the number of entries in others strictly better than score."""
    #! every comparison with NaN is False, so a missing score would rank first
    if not math.isfinite(score):
        raise ValueError(f"cannot rank a non-finite score: {score!r}")
    if lower_is_better:
        return 1 + sum(o < score for o in others)
    return 1 + sum(o > score for o in others)


def parse_flag(text: object) -> bool:
    """Return True or False for the text 'True' or 'False' in any case; raise ValueError on anything else."""
    lowered = str(text).strip().lower()
    if lowered not in ("true", "false"):
        raise ValueError(f"lower_is_better must be True or False, found {text!r}")
    return lowered == "true"


def load_cohort_board(path: Path) -> dict[str, dict[str, float]]:
    """Return {endpoint: {method: published mean}} for the generalist cohort."""
    board = pd.read_csv(path)
    boards_entered = board.groupby("method")["dataset"].nunique()
    found = set(boards_entered[boards_entered >= GENERALIST_MIN_BOARDS].index)
    if found != set(GENERALIST_COHORT):
        differing = sorted(found ^ set(GENERALIST_COHORT))
        raise ValueError(f"generalist methods on the board differ from the fixed list: {differing}")
    board = board[board["method"].isin(GENERALIST_COHORT)]
    repeated = board[board.duplicated(["dataset", "method"], keep=False)]
    if not repeated.empty:
        pairs = sorted({(str(d), str(m)) for d, m in zip(repeated["dataset"], repeated["method"], strict=True)})
        raise ValueError(f"duplicate (dataset, method) rows on the board: {pairs}")
    out: dict[str, dict[str, float]] = {}
    for dataset, group in board.groupby("dataset"):
        out[str(dataset)] = dict(zip(group["method"], group["mean"].astype(float), strict=True))
    return out


def load_per_endpoint(path: Path) -> pd.DataFrame:
    """Return the per-endpoint score table with lower_is_better as bool."""
    frame = pd.read_csv(path)
    frame["lower_is_better"] = [parse_flag(v) for v in frame["lower_is_better"]]
    if set(EXCLUDED) & set(frame["endpoint"]):
        raise ValueError("excluded endpoint present in per_endpoint.csv")
    if len(frame) != N_ENDPOINTS:
        raise ValueError(f"expected {N_ENDPOINTS} endpoints, found {len(frame)}")
    return frame


def mean_rank(frame: pd.DataFrame, board: dict[str, dict[str, float]], arm: str) -> float:
    """Return the arm's mean rank_alone over the endpoints against the cohort's scores."""
    ranks = [
        rank_alone(row[f"{arm}_score"], list(board[row["endpoint"]].values()), row["lower_is_better"])
        for _, row in frame.iterrows()
    ]
    return sum(ranks) / len(ranks)


def position_of_18(frame: pd.DataFrame, board: dict[str, dict[str, float]], arm: str, arm_mean_rank: float) -> int:
    """Return the arm's position among the 17 cohort methods, each ranked in a field of 18 that includes the arm."""
    method_means = []
    for method in GENERALIST_COHORT:
        ranks = []
        for _, row in frame.iterrows():
            scores = board[row["endpoint"]]
            if method not in scores:
                continue
            field = [s for m, s in scores.items() if m != method] + [row[f"{arm}_score"]]
            ranks.append(rank_alone(scores[method], field, row["lower_is_better"]))
        method_means.append(sum(ranks) / len(ranks))
    return 1 + sum(m < arm_mean_rank for m in method_means)


def wilcoxon_against_reference(
    frame: pd.DataFrame, board: dict[str, dict[str, float]], arm: str
) -> tuple[float, str]:
    """Return the two-sided Wilcoxon p value and method for the arm against ILIAD-linear, ranked jointly."""
    a_ranks, b_ranks = [], []
    for _, row in frame.iterrows():
        cohort = list(board[row["endpoint"]].values())
        ref, other = row[f"{REFERENCE_ARM}_score"], row[f"{arm}_score"]
        a_ranks.append(rank_alone(ref, [*cohort, other], row["lower_is_better"]))
        b_ranks.append(rank_alone(other, [*cohort, ref], row["lower_is_better"]))
    method = "approx" if any(a == b for a, b in zip(a_ranks, b_ranks, strict=True)) else "exact"
    result = wilcoxon(a_ranks, b_ranks, method=method, alternative="two-sided")
    return float(result.pvalue), method


def holm(p_raw: dict[str, float]) -> dict[str, float]:
    """Return Holm-adjusted p values, monotone non-decreasing and clipped at 1."""
    m = len(p_raw)
    adjusted: dict[str, float] = {}
    running = 0.0
    for i, (arm, p) in enumerate(sorted(p_raw.items(), key=lambda kv: kv[1])):
        running = max(running, (m - i) * p)
        adjusted[arm] = min(running, 1.0)
    return adjusted


def format_p(p: float | None) -> str:
    """Return the table text for a p value."""
    if p is None:
        return "---"
    if p < 0.001:
        return "<0.001"
    return f"{p:.3f}" if p < 0.1 else f"{p:.2f}"


def read_descriptors(path: Path | None) -> dict[str, str]:
    """Return {arm: median descriptor text} from a CSV with columns arm and median_descriptors."""
    if path is None:
        return {}
    with path.open(newline="", encoding="utf-8") as handle:
        return {r["arm"]: r["median_descriptors"] for r in csv.DictReader(handle)}


def compute(frame: pd.DataFrame, board: dict[str, dict[str, float]]) -> list[dict[str, object]]:
    """Return one result record per arm, in ARMS order."""
    missing = set(frame["endpoint"]) - set(board)
    if missing:
        raise ValueError(f"endpoints absent from the board: {sorted(missing)}")
    if set(frame["endpoint"]) & set(EXCLUDED):
        raise ValueError("excluded endpoint present in the per-endpoint scores")
    p_raw: dict[str, float] = {}
    methods: dict[str, str] = {}
    for arm in HOLM_FAMILY:
        p_raw[arm], methods[arm] = wilcoxon_against_reference(frame, board, arm)
    p_holm = holm(p_raw)
    records = []
    for arm, label in ARMS:
        mr = mean_rank(frame, board, arm)
        records.append(
            {
                "row": label,
                "arm": arm,
                "mean_rank": mr,
                "position_of_18": position_of_18(frame, board, arm, mr),
                "p_raw": p_raw.get(arm),
                "wilcoxon_method": methods.get(arm),
                "p_holm_five": p_holm.get(arm),
            }
        )
    return records


def main() -> None:
    """Print the six-row table and optionally write it as CSV."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--descriptors", type=Path, default=None, help="CSV with columns arm, median_descriptors")
    parser.add_argument("--out", type=Path, default=None, help="write the table as CSV to this path")
    args = parser.parse_args()

    frame = load_per_endpoint(PER_ENDPOINT_CSV)
    board = load_cohort_board(BOARD_CSV)
    records = compute(frame, board)
    descriptors = read_descriptors(args.descriptors)
    for rec in records:
        rec["median_descriptors"] = descriptors.get(str(rec["arm"]), "-")

    width = max(len(str(r["row"])) for r in records)
    print(f"{'Row':<{width}}  {'Median desc.':>12}  {'Mean rank':>9}  {'Pos. of 18':>10}  {'Holm p':>7}")
    for rec in records:
        print(
            f"{rec['row']!s:<{width}}  {rec['median_descriptors']!s:>12}  {rec['mean_rank']:>9.2f}  "
            f"{rec['position_of_18']:>10d}  {format_p(rec['p_holm_five']):>7}"  # type: ignore[arg-type]
        )

    if args.out is not None:
        columns = [
            "row",
            "arm",
            "median_descriptors",
            "mean_rank",
            "position_of_18",
            "p_raw",
            "wilcoxon_method",
            "p_holm_five",
        ]
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            for rec in records:
                writer.writerow({c: ("" if rec[c] is None else rec[c]) for c in columns})


if __name__ == "__main__":
    main()
