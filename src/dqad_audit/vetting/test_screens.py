#!/usr/bin/env python3
# Script Name  : test_screens.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Matched positive/negative controls on invented native spectra."""

import numpy as np
import pytest

from .classes import BLUE_LINES, K4_LINES, C, k_metrics, lower_z, redshift, trough


@pytest.mark.parametrize("line", BLUE_LINES)
def test_absorption(line):
    edges = line * (1 - np.arange(21000, 2999, -1) / C)
    x = np.ones(len(edges) - 1)
    w = x * 1.0e4
    x[100:2099] = 0.85
    assert trough(edges, x, w, line) == "negative"
    x[2099] = 0.85
    assert trough(edges, x, w, line) == "positive"
    assert trough(edges, x, w / 1.0e5, line) == "negative"
    w[10] = 0
    assert trough(edges, x, w, line) == "partial positive"
    w[2050] = 0
    assert trough(edges, x, w, line) == "unknown"


def test_line_support():
    wave = np.arange(5100.0, 5700.0, 0.5)
    x = np.ones_like(wave)
    w = x * 400.0
    assert lower_z(wave, x, w, 1.0, 1.6, 2.0) == "negative"
    for line in K4_LINES[:2]:
        x[wave == line * 2] = 0.6
    assert lower_z(wave, x, w, 1.0, 1.6, 2.0) == "unknown"
    x[wave == 2 * K4_LINES[-1]] = 0.6
    assert lower_z(wave, x, w, 1.0, 1.6, 2.0) == "positive"
    assert lower_z(wave, x, w, 1.0, 0.9, 2.0) == "unknown"
    for stub in [None, {"validated": False}, {"validated": True}]:
        assert redshift(stub) == {"Z1": "unknown", "Z2": "unknown", "D4": False}


def test_continuum_exclusion():
    wave = np.arange(1442.0, 3560.0, 4)
    x = (wave / 2500) ** 0.7
    a = np.ones_like(x)
    y = x.copy()
    for line in [1549.0, 1909.0, 2800.0]:
        y[np.abs(wave - line) < 12] *= 1.5
    y[(wave >= 2250) & (wave < 2650)] *= 1.3
    slope, ew, iron = k_metrics(wave, y, a, a)
    assert abs(slope - 0.7) < 1.0e-12
    assert np.all(ew > 10) and abs(iron - 120) < 1.0e-10
    _, zero, no_iron = k_metrics(wave, x, a, a)
    assert abs(no_iron) < 1.0e-10 and np.max(abs(zero)) < 1.0e-10


def test_native_before_merge():
    from .screens import A1_BAND, A2_BAND, loo_correlation, mask_proximity, pair_stats, rest_mask

    for band in [A1_BAND, A2_BAND]:
        mid = sum(band) / 2
        w = np.arange(mid - 100, mid + 100) + 0.5
        y = np.exp(-(((w - mid) / 3) ** 2))
        iv = np.ones_like(y) * 4
        clean = pair_stats((w, y, iv), (w, y, iv), band)
        assert clean["chi2_stat"] == 0 and abs(clean["step_stat"]) < 1.0e-10
        step = pair_stats((w, y, iv), (w, y + 1, iv), band)
        assert step["chi2_stat"] == pytest.approx(2.0) and step["step_stat"] > 5
        assert step["arm_counts"] == [band[1] - band[0]] * 2
        assert pair_stats((w, y, iv), (w + 0.2, y, iv), band)["status"] == "inadequate"
        iv[:51] = 0
        assert pair_stats((w, y, iv), (w, y, iv), band)["status"] == "inadequate"
        mask = rest_mask(1.6, [band])
        assert 0 < mask.sum() < 12
        assert mask_proximity(w, w == w[110], iv, w[108])["can_veto"] is False
        out = loo_correlation("x", 1, y, [("x", 1, y), ("b", 2, y)])
        assert out["n"] == 0 and not out["can_veto"]
