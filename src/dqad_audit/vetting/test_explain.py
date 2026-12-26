#!/usr/bin/env python3
# Script Name  : test_explain.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Feature masking, continuum covariance, frozen references and independent evidence."""

import numpy as np
import pytest

from ..experiment import fit_baseline
from .explain import _curve, _strip, explain
from .projection import project


@pytest.fixture(scope="module")
def batch():
    rng = np.random.default_rng(5562)
    x = 1 + rng.normal(0, 0.025, (1001, 530))
    model = fit_baseline(1 + rng.normal(0, 0.025, (24, 530)), np.ones((24, 530)))
    return model, x, np.ones_like(x), [f"toy-{i}" for i in range(1001)]


def test_noop_uids_and_gain(batch):
    m, x, w, ids = batch
    result = explain(*batch, 3)
    ref, _ = project(m, x, w)
    for name, col in zip("STEDR", ["V0", "T", "E", "D", "R"], strict=True):
        values = ref[col].to_numpy()
        expected = ((values[1:] < values[0]).sum() + 0.5 * (values[1:] == values[0]).sum()) / 1000
        assert result["counts"][name] == 1000
        assert result["percentiles"][name] == expected
    assert result["digest_before"] == result["digest_after"]
    scaled = explain(m, x * 4, w / 16, ids, 3)
    assert scaled["percentiles"] == result["percentiles"]
    with pytest.raises(ValueError):
        explain(m, x, w, [ids[1], *ids[1:]], 3)


def test_arm_joint_and_erasure(batch):
    m, x, w, ids = batch
    y = x.copy()
    y[0, 202] = 10
    y[0, 203] = 8
    assert explain(m, y, w, ids, 2, [202], True)["verdict"] == "survives"
    y[0] = 1.0
    y[0, 202] = 10
    assert explain(m, y, w, ids, 2, [202], True)["verdict"] == "explained"
    assert explain(m, y, w, ids, 2, [202], False)["verdict"] == "indeterminate"
    y[0, 202] = 1.0
    y[0, 10:23] = 0.2
    assert explain(m, y, w, ids, 2, list(range(10, 23)), True)["verdict"] == "indeterminate"
    assert explain(m, y, w, ids, 2, list(range(200)), True)["verdict"] == "indeterminate"
    y[0] = 1.0
    y[0, 202] = 10.0
    y[0, 350] = 8
    assert explain(m, y, w, ids, 2, [202], True, second_feature=True)["verdict"] == "survives"


def test_feature_exclusion_before_fit():
    x = np.ones((2, 530))
    x[0] *= 2
    x[:, 17] = 200.0
    w = np.ones_like(x)
    assert np.allclose(_curve(x[0], w[0], [17], 3), 2)
    res, v = _strip(x, w, [17], 3)
    assert np.allclose(v[:, 0], [4, 1])
    assert np.allclose(res[:, 0], 1)
