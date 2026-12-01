"""TDC ADMET leaderboard rules, each asserted from the submission's own data, folds, models and predictions."""

from __future__ import annotations

import json
import logging
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem.Scaffolds import MurckoScaffold
from tdc import metadata as tdc_metadata
from tdc.benchmark_group import admet_group

from iliad.endpoints import Endpoint
from iliad.evidence import metrics
from iliad.folds import Fold

logger = logging.getLogger(__name__)
RDLogger.DisableLog("rdApp.*")

MIN_RUNS = 5
TEST_FRACTION = 0.20
TEST_FRACTION_TOLERANCE = 0.005
SCORE_TOLERANCE = 1e-3  #! evaluate_many rounds mean and sd to 3 decimals
_TDC_METRIC_NAMES = {"mae": "mae", "spearman": "spearman", "roc-auc": "auroc", "pr-auc": "auprc"}


class ComplianceError(RuntimeError):
    """A leaderboard rule failed; nothing is scored after a failure before scoring."""


@dataclass
class Check:
    """One rule, whether it held (None = not applicable to this run) and the numbers behind the verdict."""

    rule: str
    passed: bool | None
    evidence: str


def before_scoring(
    endpoint: Endpoint,
    group: admet_group,
    pool: pd.DataFrame,
    test: pd.DataFrame,
    folds: list[Fold],
    catboost_rows: int,
    glm_runs: list[np.ndarray],
    catboost_models: list[Any],
    catboost_runs: list[np.ndarray],
    card: dict[str, Any],
    run_root: Path,
    test_read_at: float,
) -> list[Check]:
    """Checks that must hold before anything is sent to TDC's evaluator."""
    test_structures = _canonical(test["Drug"])
    return [
        _loader(endpoint, group, pool, test),
        _held_out(pool, test, test_structures),
        _training_rows(pool, folds, catboost_rows, test_structures),
        _selection_blind(card, run_root, test, pool, test_read_at),
        _runs(glm_runs, catboost_models, catboost_runs, len(test)),
        _no_early_stopping(catboost_models),
        _metric(endpoint),
    ]


def after_scoring(endpoint: Endpoint, test: pd.DataFrame, runs: dict[str, list[np.ndarray]],
                  results: dict[str, list[float]]) -> list[Check]:
    """TDC's reported mean and sd agree with the metric recomputed on each run."""
    y_true = test["Y"].to_numpy(dtype=float)
    parts, passed = [], True
    for name, predictions in runs.items():
        scores = [metrics.score(endpoint.metric, y_true, p) for p in predictions]
        mean, sd = float(np.mean(scores)), float(np.std(scores))
        tdc_mean, tdc_sd = results[name]
        ok = abs(mean - tdc_mean) <= SCORE_TOLERANCE and abs(sd - tdc_sd) <= SCORE_TOLERANCE
        passed &= ok
        parts.append(f"{name} {tdc_mean:.3f} +/- {tdc_sd:.3f}" if ok else
                     f"{name} TDC {tdc_mean:.3f} +/- {tdc_sd:.3f}, recomputed {mean:.3f} +/- {sd:.3f}")
    return [Check("scores", passed, " | ".join(parts))]


def enforce(checks: list[Check], out_dir: Path, endpoint: Endpoint) -> None:
    """Log every check, save all of them to compliance.json, and raise if any failed."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "compliance.json"
    existing = json.loads(path.read_text(encoding="utf-8"))["checks"] if path.exists() else []
    payload = {"endpoint": endpoint.name, "checks": existing + [asdict(c) for c in checks]}
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")
    for check in checks:
        status = {True: "ok", False: "FAIL", None: "n/a"}[check.passed]
        log = logger.error if check.passed is False else logger.info
        log("  %-4s %-11s %s", status, check.rule, check.evidence)
    failed = [c.rule for c in checks if c.passed is False]
    if failed:
        raise ComplianceError(f"TDC leaderboard check(s) failed: {'; '.join(failed)}. See {path}")


def _loader(endpoint: Endpoint, group: admet_group, pool: pd.DataFrame, test: pd.DataFrame) -> Check:
    fraction = len(test) / (len(pool) + len(test))
    passed = isinstance(group, admet_group) and abs(fraction - TEST_FRACTION) <= TEST_FRACTION_TOLERANCE
    return Check("split", passed, f"train_val {len(pool)} | test {len(test)} ({fraction:.1%})")


def _held_out(pool: pd.DataFrame, test: pd.DataFrame, test_structures: set[str]) -> Check:
    shared = _canonical(pool["Drug"]) & test_structures
    shared_scaffolds = _scaffolds(pool["Drug"]) & _scaffolds(test["Drug"])
    return Check("overlap", not shared and not shared_scaffolds,
                 f"test molecules in train_val {len(shared)}/{len(test_structures)} | "
                 f"shared scaffolds {len(shared_scaffolds)}")


def _training_rows(pool: pd.DataFrame, folds: list[Fold], catboost_rows: int, test_structures: set[str]) -> Check:
    rows = Counter(_row_keys(pool))
    covered = Counter()
    sound, leaked = True, 0
    for train, val in folds:
        sound &= Counter(_row_keys(train)) + Counter(_row_keys(val)) == rows
        covered += Counter(_row_keys(val))
        leaked += len(_canonical(train["Drug"]) & test_structures)
    sound &= covered == rows and catboost_rows == len(pool) and leaked == 0
    sizes = sorted(len(train) for train, _ in folds)
    return Check("training", sound,
                 f"GLM folds {sizes[0]}-{sizes[-1]} of {len(pool)} | CatBoost {catboost_rows} of {len(pool)} | "
                 f"test molecules {leaked}")


def _selection_blind(card: dict[str, Any], run_root: Path, test: pd.DataFrame, pool: pd.DataFrame,
                     test_read_at: float) -> Check:
    rule = "selection"
    authored = run_root / "3_submit" / "cards.ndjson"
    if not authored.exists():
        return Check(rule, None, "reproduce: no authoring run in this folder")
    rows = [json.loads(line) for line in authored.read_text(encoding="utf-8").splitlines() if line.strip()]
    fixed_at = authored.stat().st_mtime
    texts = [p.read_text(encoding="utf-8", errors="replace") for p in sorted(run_root.glob("*_*/prompt_package/*"))
             + sorted(run_root.glob("*_*/llm/request.json")) if p.is_file()]
    #! prompts carry no molecules at all (train_val hits also 0) -> tripwire only; ordering carries the proof
    test_hits = _mentions(test["Drug"], texts)
    passed = rows == [card] and fixed_at <= test_read_at and test_hits == 0
    return Check(rule, passed,
                 f"SUBMIT fixed {_clock(fixed_at)} | test read {_clock(test_read_at)} | "
                 f"test SMILES in LLM input {test_hits}")


def _runs(glm_runs: list[np.ndarray], catboost_models: list[Any], catboost_runs: list[np.ndarray],
          n_test: int) -> Check:
    seeds = [int(m.get_params()["random_seed"]) for m in catboost_models]
    complete = all(len(r) == n_test and np.all(np.isfinite(r)) for r in glm_runs + catboost_runs)
    passed = (len(glm_runs) >= MIN_RUNS and len(catboost_runs) >= MIN_RUNS and len(set(seeds)) == len(seeds)
              and complete)
    return Check("runs", passed, f"GLM {len(glm_runs)} | CatBoost seeds {' '.join(map(str, seeds))}")


def _no_early_stopping(catboost_models: list[Any]) -> Check:
    stopped = [m.get_best_iteration() for m in catboost_models if m.get_best_iteration() is not None]
    trees = sorted({int(m.tree_count_) for m in catboost_models})
    planned = sorted({int(m.get_all_params()["iterations"]) for m in catboost_models})
    passed = not stopped and trees == planned
    if passed:
        return Check("early stop", passed,
                     f"none: all {'/'.join(map(str, trees))} CatBoost trees grown, no validation set")
    return Check("early stop", passed,
                 f"CatBoost trees {'/'.join(map(str, trees))} of {'/'.join(map(str, planned))} | "
                 f"best iteration set {len(stopped)}")


def _metric(endpoint: Endpoint) -> Check:
    tdc_name = getattr(tdc_metadata, "admet_metrics", {}).get(endpoint.name)
    passed = _TDC_METRIC_NAMES.get(tdc_name) == endpoint.metric
    if passed:
        return Check("metric", passed, f"{endpoint.metric_key}, TDC's metric for {endpoint.name}")
    return Check("metric", passed, f"TDC {tdc_name} | ours {endpoint.metric}")


def _canonical(smiles: pd.Series) -> set[str]:
    mols = (Chem.MolFromSmiles(s) for s in smiles.astype(str))
    return {Chem.MolToSmiles(m) for m in mols if m is not None}


def _scaffolds(smiles: pd.Series) -> set[str]:
    mols = (Chem.MolFromSmiles(s) for s in smiles.astype(str))
    return {MurckoScaffold.MurckoScaffoldSmiles(mol=m) for m in mols if m is not None}


def _row_keys(frame: pd.DataFrame) -> list[tuple[str, str, float]]:
    return list(zip(frame["Drug_ID"].astype(str), frame["Drug"].astype(str), frame["Y"].astype(float), strict=True))


def _mentions(smiles: pd.Series, texts: list[str]) -> int:
    """How many of the SMILES appear as a quoted string in any of the texts."""
    forms = [{json.dumps(s), f'"{s}"'} for s in set(smiles.astype(str))]
    return sum(any(q in text for q in quoted for text in texts) for quoted in forms)


def _clock(timestamp: float) -> str:
    return datetime.fromtimestamp(timestamp).strftime("%H:%M:%S.%f")[:-3]
