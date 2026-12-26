#!/usr/bin/env python3
# Script Name  : test_measure.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Threshold, separation, wavelength and uncertainty controls with known answers."""

from dataclasses import replace
from statistics import NormalDist
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from scipy.optimize import brentq

from ...spectral_loader import merge_pixels, validate_audit_contract
from .. import thresholds
from . import controls
from . import measure as m
from .schedule import Factory
from .schedule import test_keys as keys


def test_native():
    f, w, b = m.native(np.array([31, 54, 73, 97]), [17] * 4)
    row = dict(wavelength=m.WAVE_N, flux=f[0], ivar=w[0], mask_array=b[0])
    validate_audit_contract(row)
    merged = merge_pixels(*row.values())
    assert len(merged.wavelength) == 7750 and (merged.contributors == 2).sum() == 177
    assert np.all(w[b > 0] == 0) and merged.mask_bits.any()
    assert not np.array_equal(f[0], f[1]) and not np.array_equal(b[0], b[1])
    for k, (lo, hi) in enumerate(m.JOINTS):
        mid = (lo + hi) / 2
        seam = (m.WAVE_N >= lo) & (m.WAVE_N < hi)
        assert ((merged.contributors == 2) & (merged.wavelength >= lo) & (merged.wavelength <= hi)).sum() == (51, 126)[
            k
        ]
        arm = m.ARMS[k]
        mask = seam[arm]
        assert mask.sum() == (50, 125)[k]
        for count in ((24, 25), (62, 63))[k]:
            iv = np.ones_like(w)
            ix = np.flatnonzero(mask)
            iv[:, arm][:, ix[count:]] = 0.0
            result = m.overlap(f, iv, k)
            assert bool(np.isfinite(result).all()) == (count in (25, 63))
        for j, start in enumerate((mid - 100, mid)):
            arm = m.ARMS[k + j]
            a = m.WAVE_N[arm]
            region = (a >= start) & (a < start + 100)
            assert region.sum() == 125
            iv = np.ones_like(w)
            iv[:, arm][:, region] = 0.0
            assert np.isnan(m.overlap(f, iv, k)).all()


def test_actual_plants():
    ids = np.arange(61)
    clean = m.instrument(ids, np.full(61, 20))
    planted = m.instrument(ids, np.full(61, 20), ids)
    assert np.isnan(planted["K4"][0])
    for key in ("A1", "A2", "A3", "A4", "A5", "A6", "K4"):
        assert np.nanmean(planted[key]) > np.nanmean(clean[key])
    f = np.ones((61, 530))
    w = np.full_like(f, 400.0)
    a = m.known(f, w, np.ones(530))
    b = m.known(f, w, np.ones(530), ids)
    for key in ("K1", "K2", "K3", "K5", "K6"):
        assert np.nanmean(abs(b[key])) > np.nanmean(abs(a[key]))
    w[:, 4] = 0
    assert (m.known(f, w, np.ones(530), ids)["K1"] == 2).all()
    f[:, m.EXCLUDE] = 100
    assert np.allclose(m.continuum(f, w, np.ones(530))[0], 1)
    with pytest.raises(ValueError, match="reader"):
        controls.batch(pd.DataFrame(index=[1]), {}, None, [1], None)


def test_separation():
    frame = pd.DataFrame(
        dict(
            history=False,
            prior=False,
            reason="ok",
            fold=np.arange(103000) % 5,
            group=np.arange(103000) % 3,
            row_uid=[f"id{i}" for i in range(103000)],
            target_id=np.arange(103000),
        )
    )
    p = SimpleNamespace(disc=frame, excluded={0, 1}, old={2, 3})
    f = Factory("1" * 64, keys("1" * 64))
    roles = controls.select(p, f)
    assert not set(np.concatenate(list(roles.values()))) & {0, 1, 2, 3}
    for bad in (roles["reader"], np.repeat(roles["validation"][0], 3000)):
        with pytest.raises(ValueError):
            controls.verify_pools(frame, dict(roles, validation=bad))
    bad = frame.assign(fold=0)
    with pytest.raises(ValueError):
        controls.verify_pools(bad, roles)
    with pytest.raises(ValueError):
        controls.ordinary(SimpleNamespace(disc=frame.iloc[:98027], excluded=set(), old=set()))
    frame["group"] = 0
    with pytest.raises(ValueError, match="short third"):
        controls.select(p, Factory("1" * 64, keys("1" * 64)))
    cal = controls.Calibration([], {}, "a", "b")
    with pytest.raises(ValueError):
        replace(cal, cuts=[1]).verify("a")


def test_cuts():
    def compare(name, d, a, b):
        return controls.compare(name, d, np.zeros(len(d)), a, b, np.zeros(len(a)))

    x = np.arange(1000.0)
    y = np.array([989.01, 990])
    cells, flags = compare("A5", x, y, y)
    assert cells[0]["upper"] == 989.01 and flags[:, 0].tolist() == [0, 1]
    assert cells == compare("A5", x, y, y + 100)[0]
    assert np.isnan(compare("A5", x[:-1], y, y)[1]).all()
    matrix = np.repeat(x[:, None], 3, axis=1)
    a = np.array([[np.nan, 0, 10], [10, 10, np.nan], [9.99, 100, 989.01]])
    cuts, flags = compare("K5", matrix, a, a)
    assert cuts[0]["lower"] == 9.99 and flags[0, 0] == 1 and np.isnan(flags[1, 0]) and flags[2, 0] == 0
    assert len(cuts) == 36
    assert np.isnan(compare("A3", matrix, a, a)[1][0]).all()
    assert compare("A3", matrix, a, np.array([[1, 1000, 2]] * 3))[1][0, 1] == 1


def test_support():
    a = np.zeros((200, 2))
    a[:99, 1] = 1
    assert thresholds.summarize_pairs(a)["supported_negatives"] == "indeterminate"
    a[99, 1] = 1
    assert thresholds.summarize_pairs(a)["supported_negatives"] == "negative"
    for j in (0, 1):
        b = a.copy()
        b[-1, j] = np.nan
        assert thresholds.summarize_pairs(b)["inadequate"]
    assert thresholds.wilson(0, 0) is None
    for hits in range(1, 32):

        def score(p):
            return (hits - 32 * p) ** 2 - NormalDist().inv_cdf(0.975) ** 2 * 32 * p * (1 - p)

        lo, hi = thresholds.wilson(hits, 32)
        assert abs(lo - brentq(score, 0, hits / 32, xtol=1e-15)) <= 1e-12
        assert abs(hi - brentq(score, hits / 32, 1, xtol=1e-15)) <= 1e-12


def test_isolated_plants(monkeypatch):
    # The 1549 EW overlaps the K1 test interval, but its sign must never
    # influence the multiplicative trough. No A6 mask reaches K4.
    f = np.ones((2, 530))
    w = np.full_like(f, 400.0)
    a = m.known(f, w, np.ones(530), np.arange(2))
    assert np.array_equal(a["K1"], [1, 1]) and np.allclose(a["K5"][:, 0], [21.6, -21.6])
    captured = []

    def observe(wave, x, w, *args):
        captured.append(w.copy())
        return "unknown"

    monkeypatch.setattr(m.classes, "lower_z", observe)
    m.instrument(np.array([1]), np.array([20]), np.array([1]))
    assert len(captured) == 3 and all((v == 0).sum() == 1 for v in captured)
