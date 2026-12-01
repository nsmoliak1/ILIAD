"""GLM fitting, evidence and portable serialisation; target transforms."""

import numpy as np

from iliad.endpoints import get
from iliad.models.glm import GLM
from iliad.targets import TargetTransform, catboost_transform, glm_transform


def _data(seed=0, n=80):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 3))
    X[::7, 1] = np.nan
    y = 2.0 * np.nan_to_num(X[:, 0]) - X[:, 2] + rng.normal(scale=0.1, size=n)
    return X, y


def test_glm_json_round_trip_predicts_identically():
    X, y = _data()
    model = GLM(True, TargetTransform()).fit(X, y)
    restored = GLM.from_dict(model.to_dict(["a", "b", "c"]))
    np.testing.assert_allclose(restored.predict(X), model.predict(X), rtol=0, atol=1e-12)


def test_glm_adds_an_indicator_for_columns_missing_in_train():
    X, y = _data()
    model = GLM(True, TargetTransform()).fit(X, y)
    assert model.indicator_columns == [1]
    assert len(model.coef) == 4


def test_glm_evidence_reports_authored_columns_only():
    X, y = _data()
    evidence = GLM(True, TargetTransform()).fit(X, y).evidence(["a", "b", "c"])
    assert set(evidence["coef"]) == {"a", "b", "c"}
    assert evidence["coef"]["a"] > 0 > evidence["coef"]["c"]


def test_classification_glm_predicts_probabilities():
    X, y = _data()
    model = GLM(False, TargetTransform()).fit(X, (y > 0).astype(float))
    p = model.predict(X)
    assert ((p >= 0) & (p <= 1)).all()


def test_target_transform_rules():
    ppbr, caco2, vdss = get("ppbr_az"), get("caco2_wang"), get("vdss_lombardo")
    assert glm_transform(ppbr, np.array([10.0, 90.0])).kind == "logit"
    assert glm_transform(caco2, np.array([-7.0, -4.0])).kind == "none"
    assert glm_transform(vdss, np.array([0.1, 20.0])).kind == "log10"
    assert catboost_transform(vdss, np.array([0.1, 5.0])).kind == "none"
    assert catboost_transform(vdss, np.array([0.1, 50.0])).kind == "log10"
    t = TargetTransform("logit", (0.0, 100.0))
    np.testing.assert_allclose(t.inverse(t.forward(np.array([5.0, 50.0, 95.0]))), [5.0, 50.0, 95.0])


def test_every_fold_fits_on_one_train_val_wide_scale():
    import pandas as pd

    from iliad.cv import fit_card

    smiles = ["CCO", "CCCO", "CCCCO", "c1ccccc1", "CCN", "CCCN", "CCOC", "CCCl", "OCCO", "CC(C)O"]
    pool = pd.DataFrame({"Drug_ID": [f"d{i}" for i in range(10)], "Drug": smiles,
                         "Y": [-0.3, 0.6, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 7.0]})
    folds = [(pool.iloc[1:], pool.iloc[:1]), (pool.iloc[:8], pool.iloc[8:])]
    assert glm_transform(get("ld50_zhu"), folds[0][0]["Y"].to_numpy()).kind == "log10"
    fit = fit_card("H", ["MolWt"], get("ld50_zhu"), folds, None)
    assert [m.transform.kind for m in fit.models] == ["none", "none"]
