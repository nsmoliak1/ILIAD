"""The whole four-phase loop on a small synthetic endpoint, with replayed cards and no test-set access."""

import json

import numpy as np
import pandas as pd
import pytest

from iliad import data, endpoints
from iliad.layout import RunLayout
from iliad.loop import run_session

_SMILES = [
    "CCO", "CCN", "CCC", "CCCl", "CCBr", "c1ccccc1", "c1ccccc1O", "c1ccccc1N", "CC(=O)O", "CC(=O)N",
    "CCOC", "CCCO", "CCCN", "CCCCO", "c1ccncc1", "c1ccoc1", "c1ccsc1", "CC(C)O", "CC(C)N", "CC(C)C",
    "OCCO", "NCCN", "OCCN", "CC#N", "C=CC", "C=CCO", "CC(=O)C", "CCC(=O)O", "c1ccc(C)cc1", "c1ccc(Cl)cc1",
    "c1ccc(F)cc1", "c1ccc(Br)cc1", "CCOCC", "CCSCC", "CCNCC", "CN(C)C", "CC(C)(C)O", "OC(=O)CCC(=O)O",
    "c1ccc2ccccc2c1", "C1CCCCC1", "C1CCNCC1", "C1CCOCC1", "C1CCCC1", "c1ccc(O)c(O)c1", "NC(=O)c1ccccc1",
    "CC(=O)Oc1ccccc1C(=O)O", "CCCCCC", "CCCCCCO", "CCCCCCN", "O=C(O)c1ccccc1",
]
_CARDS = {
    "explore": [{"hypothesis_id": "SIZE", "hypothesis_note": "size", "descriptors": ["MolWt", "HeavyAtomCount"]},
                {"hypothesis_id": "POLAR", "hypothesis_note": "polarity", "descriptors": ["TPSA", "MolLogP"]}],
    "assemble": [{"hypothesis_id": "BOTH", "hypothesis_note": "both", "descriptors": ["MolWt", "TPSA", "nAcid"]}],
    "refine": [{"hypothesis_id": "RATIO", "hypothesis_note": "ratio",
                "descriptors": ["MolLogP / TPSA", "ErG_D_Ac_near", "Unknown"]}],
    "submit": [{"hypothesis_id": "SUBMIT", "hypothesis_note": "final", "descriptors": ["MolWt", "MolLogP"]}],
}


class _Group:
    """Stands in for TDC's admet_group without any download."""

    def __init__(self):
        rng = np.random.default_rng(0)
        y = rng.normal(size=len(_SMILES)) * 0.5 - 5.0
        self.frame = pd.DataFrame({"Drug_ID": [f"m{i}" for i in range(len(_SMILES))], "Drug": _SMILES, "Y": y})

    def get(self, name):
        return {"name": name, "train_val": self.frame.copy(), "test": self.frame.copy()}


def _replay(phase, package):
    return [json.dumps(card, separators=(",", ":")) for card in _CARDS[phase]]


def test_loop_runs_without_touching_the_test_set(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("the loop read the test set")

    monkeypatch.setattr(data, "test_set", forbidden)
    layout = RunLayout.new(tmp_path, "caco2_wang")
    submitted = run_session(endpoints.get("caco2_wang"), _Group(), None, layout, _replay)

    assert [c["hypothesis_id"] for c in submitted] == ["SUBMIT"]
    submit_tracker = (layout.prompt_package("submit") / "model_tracker.ndjson").read_text(encoding="utf-8")
    records = [json.loads(line) for line in submit_tracker.splitlines()]
    kinds = [r["record_type"] for r in records]
    assert kinds[:2] == ["chemistry_prior", "session_descriptors"]
    card_batches = {r.get("batch") for r in records if r["record_type"] == "hypothesis_card"}
    evidence_batches = {r.get("batch") for r in records if r["record_type"] == "model_card"}
    assert card_batches == {"explore", "assemble", "refine"}
    assert evidence_batches == {"assemble", "refine"}
    assert not any(k.startswith("test") for r in records for k in r)
    refine_card = next(r for r in records if r["record_type"] == "model_card" and r["hypothesis_id"] == "RATIO")
    assert refine_card["unknown_descriptors"] == ["Unknown"]


def test_submission_is_the_only_reader_of_the_test_set():
    import pathlib

    modules = pathlib.Path(data.__file__).parent.rglob("*.py")
    readers = sorted(p.name for p in modules if p.name != "data.py" and "test_set(" in p.read_text(encoding="utf-8"))
    assert readers == ["submission.py"]


@pytest.mark.parametrize("name", ["herg", "caco2_wang", "vdss_lombardo"])
def test_endpoint_metrics(name):
    endpoint = endpoints.get(name)
    assert endpoint.target_metric.split("_", 1)[1] == endpoint.metric_key
