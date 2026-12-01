"""Leaderboard checks fail when their rule is broken."""

import dataclasses

import pandas as pd
import pytest

from iliad import compliance
from iliad.endpoints import ENDPOINTS


def _frame(smiles, ys):
    return pd.DataFrame({"Drug_ID": [f"d{i}" for i in range(len(smiles))], "Drug": smiles, "Y": ys})


POOL = _frame(["c1ccccc1O", "c1ccccc1N", "C1CCCCC1O", "C1CCNCC1", "c1ccncc1"], [1.0, 2.0, 3.0, 4.0, 5.0])
TEST = _frame(["c1ccc2ccccc2c1", "C1CCOC1"], [1.5, 2.5])


def test_held_out_passes_for_disjoint_scaffolds():
    assert compliance._held_out(POOL, TEST, compliance._canonical(TEST["Drug"])).passed


def test_held_out_fails_when_a_test_molecule_is_in_train_val():
    leaked = pd.concat([POOL, TEST.iloc[[0]]], ignore_index=True)
    assert not compliance._held_out(leaked, TEST, compliance._canonical(TEST["Drug"])).passed


def test_training_rows_fails_when_a_fold_drops_a_row():
    folds = [(POOL.iloc[1:], POOL.iloc[:1]), (POOL.iloc[:4], POOL.iloc[4:])]
    test_structures = compliance._canonical(TEST["Drug"])
    assert not compliance._training_rows(POOL, folds, len(POOL), test_structures).passed
    complete = [(POOL.drop(index=[i]), POOL.iloc[[i]]) for i in range(len(POOL))]
    assert compliance._training_rows(POOL, complete, len(POOL), test_structures).passed
    assert not compliance._training_rows(POOL, complete, len(POOL) - 1, test_structures).passed


def test_metric_check_compares_against_tdc_metadata():
    endpoint = ENDPOINTS["herg"]
    assert compliance._metric(endpoint).passed
    assert not compliance._metric(dataclasses.replace(endpoint, metric="mae")).passed


def test_enforce_raises_on_a_failed_check(tmp_path):
    checks = [compliance.Check("ok", True, ""), compliance.Check("broken", False, "")]
    with pytest.raises(compliance.ComplianceError, match="broken"):
        compliance.enforce(checks, tmp_path, ENDPOINTS["herg"])
    assert (tmp_path / "compliance.json").exists()
