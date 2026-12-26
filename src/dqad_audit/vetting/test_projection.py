#!/usr/bin/env python3
# Script Name  : test_projection.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Synthetic failure cases for rank, invalid masks, and support vs parity."""

import numpy as np
import pytest

from ..experiment import fit_baseline
from ..full_fit import score
from . import projection as pj


def test_no_invalid_row_reaches_batch_scorer(monkeypatch):
    rng = np.random.default_rng(430)
    x = rng.normal(1.0, 0.05, (20, 530))
    w = np.ones_like(x)
    m = fit_baseline(x, w)
    w[1, :107] = 0
    x[2] = -1
    w[3, :107] = np.inf
    x[4, :107] = np.nan
    x[5, :107] = np.inf
    expected = score(m, x[:1], w[:1], np.zeros_like(x[:1], bool))[0]
    from .. import full_fit

    calls = []

    def limited(*args, **kwargs):
        calls.append(len(args[1]))
        assert len(args[1]) <= 1
        return score(*args, **kwargs)

    monkeypatch.setattr(full_fit, "score", limited)
    if getattr(pj, "score", None) is score:
        monkeypatch.setattr(pj, "score", limited)
    frame, _ = pj.project(m, x[:6], w[:6])
    assert list(frame.ok) == [True, False, False, False, False, False]
    assert calls == [1]
    assert frame.V0.iloc[0] == expected.V0.iloc[0]


def test_missing_and_nonpositive_are_separate_from_original_ranking():
    rng = np.random.default_rng(17)
    x = rng.normal(1.0, 0.05, (20, 530))
    w = np.ones_like(x)
    model = fit_baseline(x, w)
    wave = np.arange(1442, 3560, 4)
    x[0, (wave >= 3000) & (wave < 3320)] = -1.0
    w[1, (wave >= 1480) & (wave < 1532)] = 0.0
    orig, _ = score(model, x[:2], w[:2], np.zeros((2, 530), bool))
    result, _ = pj.project(model, x[:2], w[:2])
    assert result.ok.all()
    assert not result.supported_R.iloc[0] and not result.supported_T.iloc[1]
    assert np.isfinite(result.R.iloc[0]) and np.isnan(result["T"].iloc[1])
    for c in ["V0", "T", "E", "D", "R"]:
        np.testing.assert_equal(result[c].values, orig[c].values)


def test_full_integer_edges_and_rank():
    from ..full_fit import BANDS

    rng = np.random.default_rng(18)
    flux = rng.normal(1, 0.03, (30, 530))
    w = np.ones_like(flux)
    model = fit_baseline(flux, w)
    for i, count in enumerate([318, 423, 424, 530]):
        w[i, count:] = 0
    assert pj.project(model, flux[:4], w[:4])[0].ok.tolist() == [False, False, True, True]
    w[:] = 1
    bins = np.arange(1442, 3560, 4)
    for i, (lo, hi) in enumerate(BANDS):
        b = np.flatnonzero((bins >= lo) & (bins < hi))
        n = len(b)
        assert n == [13, 9, 9, 11, 8, 8, 6, 6, 6, 80, 30][i]
        k = (n + 1) // 2
        w[2 * i, b[k - 1 :]] = 0
        w[2 * i + 1, b[k:]] = 0
    result, _ = pj.project(model, flux, w)
    for i, c in enumerate("TTTEEEDDDRR"):
        assert list(result["supported_" + c][2 * i : 2 * i + 2]) == [False, True]
    model.components[4] = model.components[0]
    assert not pj.project(model, flux, w)[0].ok.any()


def test_parity_200():
    from ..experiment import normalize

    rng = np.random.default_rng(140)
    x = rng.normal(1, 0.04, (200, 530))
    w = rng.uniform(1, 10, x.shape)
    m = fit_baseline(x, w)
    norm = normalize(x, w)
    np.testing.assert_allclose(norm.flux, x / np.median(x, axis=1)[:, None], rtol=0, atol=1e-12)
    orig, orecon = score(m, x, w, np.zeros_like(x, bool))
    got, grecon = pj.project(m, x, w)
    np.testing.assert_equal(orecon, grecon)
    for c in ["V0", "T", "E", "D", "R"]:
        np.testing.assert_equal(got[c].values, orig[c].values)


def test_count_control_and_model_contract():
    assert not pj.half_supported(49, 100) and pj.half_supported(50, 100)
    x = np.random.default_rng(19).normal(1, 0.01, (14, 530))
    with pytest.raises(ValueError, match="eight"):
        pj.project(fit_baseline(x, np.ones_like(x), 7), x, np.ones_like(x))
