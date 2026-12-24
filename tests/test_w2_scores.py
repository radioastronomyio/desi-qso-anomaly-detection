"""Checks of the W2 variance models, original path and fitting boundary."""

import numpy as np
import pytest

from dqad_audit import w2_scores as ws
from dqad_audit.experiment import fit_baseline, normalize, score_baseline


def test_projection_formula_and_mutation(monkeypatch):
    r = np.random.default_rng(33)
    x = r.normal(1, 0.15, (90, 60))
    w = r.uniform(10, 100, x.shape)
    w[::2, 2] = 0
    overlap = np.zeros_like(x, bool)
    model = fit_baseline(x[:60], w[:60])
    args = model, x[60:], w[60:], overlap[60:]
    actual = ws.project(*args)[0]
    np.testing.assert_array_equal(actual, score_baseline(*args)["score"])

    def wrong(*args):
        d = score_baseline(*args)
        d["score"] = d["mse"]
        return d

    monkeypatch.setattr(ws, "score_baseline", wrong)
    with pytest.raises(ValueError, match="formula"):
        ws.project(*args)


def test_recover_excess_and_fractional_floors():
    rng = np.random.default_rng(201)
    pred = np.broadcast_to(np.linspace(0.5, 2.0, 20), (12000, 20))
    weight = np.full_like(pred, 400.0)
    v = 1 / weight
    expected = 0.15
    error = rng.normal(size=pred.shape) ** 2 * (v + (expected * pred) ** 2)
    f, s2, count = ws.floors(pred, error, weight, np.ones_like(pred, bool))
    np.testing.assert_allclose(f, expected, rtol=0.1)
    np.testing.assert_allclose(s2, (expected * pred[0]) ** 2, rtol=0.1)
    assert np.all(count == len(pred))
    for bad in (np.zeros_like(error), -error):
        f, s2, _ = ws.floors(pred, bad, weight, weight > 0)
        assert not np.isclose(f, expected, rtol=0.1) and not np.any(s2)


def test_nested_membership_calibration_and_ecdf():
    rng = np.random.default_rng(8)
    x = rng.normal(1, 0.12, (240, 30))
    w = np.full_like(x, 100.0)
    norm = normalize(x, w)
    folds = np.arange(len(x)) % 4
    data = dict(tile=np.arange(len(x)), features=rng.normal(size=(240, 3)), overlap=np.zeros_like(x, bool))
    with pytest.raises(ValueError, match="leakage"):
        ws.fit_partition(data, norm, np.arange(200), np.arange(150, 240))
    model = ws.calibrate(data, norm, folds, 0)
    test = model["test"]
    for j in (1, 2, 3):
        tr = model[f"inner{j}_train"]
        val = model[f"inner{j}_val"]
        assert set(tr).isdisjoint(val) and set(tr).union(val) == set(model["fit"])
    values, _ = ws.apply(model, norm.flux[test], norm.ivar[test], data["overlap"][test], data["features"][test, 0])
    fit = model["fit"]
    truth = score_baseline(
        fit_baseline(norm.flux[fit], norm.ivar[fit]), norm.flux[test], norm.ivar[test], data["overlap"][test]
    )
    np.testing.assert_array_equal(values[0], truth["score"])
    data["features"][test] = 1000
    x[test] += 100
    again = ws.calibrate(data, normalize(x, w), folds, 0)
    for key in model:
        np.testing.assert_array_equal(model[key], again[key])
    np.testing.assert_equal(ws.midcdf([1.0, 2.0, 2.0, 4.0], [0, 2, 5]), [0, 0.5, 1])
