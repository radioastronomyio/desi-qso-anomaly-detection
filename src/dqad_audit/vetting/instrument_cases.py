#!/usr/bin/env python3
# Script Name  : instrument_cases.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Toy measurement controls, separated from the calibration and evaluation code."""

import numpy as np

from .classes import BLUE_LINES, K4_LINES, C, k_metrics, lower_z, trough


def classes(i):
    rng = np.random.default_rng(6000 + i)
    wave = np.arange(1442.0, 3560.0, 4)
    one = np.ones_like(wave)
    slope = rng.uniform(-0.1, 0.1)
    x = (wave / 2500) ** slope * (1 + rng.normal(0, 0.01, len(wave)))
    y = x * wave / 2500
    for line in (1549, 1909, 2800):
        y[np.abs(wave - line) < 12] *= 1.4
    y[(wave >= 2250) & (wave < 2650)] *= 1.2
    clean = k_metrics(wave, x, one, one)
    planted = k_metrics(wave, y, one, one)
    metrics = dict(zip(("K3", "K5", "K6"), zip(clean, planted, strict=True), strict=True))
    for name, line in [("K1", 1549.0), ("K2", BLUE_LINES[1 + i % 2])]:
        edges = line * (1 - np.arange(21000, 2999, -100) / C)
        flux = np.ones(len(edges) - 1) + rng.normal(0, 0.005, len(edges) - 1)
        plant = flux.copy()
        plant[20:60] -= 0.25
        metrics[name] = tuple(
            int(trough(edges, row, one[: len(row)] * 400, line) == "positive") for row in [flux, plant]
        )
    native = np.arange(5100.0, 5700.0, 0.5)
    flux = np.ones_like(native) + rng.normal(0, 0.003, len(native))
    plant = flux.copy()
    for line in K4_LINES[:3]:
        plant[native == 2 * line] = 0.6
    metrics["K4"] = tuple(
        int(lower_z(native, t, np.ones_like(native) * 400, 1.0, 1.6, 2.0) == "positive") for t in (flux, plant)
    )
    return metrics


def measure_pair(i):
    from .screens import A1_BAND, A2_BAND, loo_correlation, mask_proximity, pair_stats, share_stats

    metrics = classes(i)
    rng = np.random.default_rng(3950 + i)
    for label, band in zip(("A1", "A2"), (A1_BAND, A2_BAND), strict=True):
        mid = sum(band) / 2
        a = np.arange(mid - 100, band[1], 1.0)
        b = np.arange(band[0], mid + 100, 1.0)
        fa, fb = (rng.normal(1, 0.005, len(wave)) for wave in (a, b))
        pairs = [
            pair_stats((a, fa, np.full_like(a, 400.0)), (b, y, np.full_like(b, 400.0)), band) for y in (fb, fb + 0.5)
        ]
        metrics[label] = tuple([p["chi2_stat"], abs(p["step_stat"])] for p in pairs)
    wave = np.arange(3600.0, 8000.0, 1.0)
    r = rng.normal(0, 0.01, len(wave))
    w = np.ones_like(r)
    for j, (label, lo, hi) in enumerate([("A3", 5570, 5585), ("A4", 6860, 6950), ("A5", 3600, 3800)]):
        metrics[label] = tuple(share_stats(wave, v, w)[j] for v in (r, r + ((wave >= lo) & (wave < hi))))
    metrics["A6"] = tuple(
        int(mask_proximity(wave, b, w, 5571.0)["peak_proximity"][0]) for b in [np.zeros_like(w), wave == 5573]
    )
    y = rng.normal(size=len(r))
    metrics["A7"] = tuple(
        loo_correlation("a", 1, r, [("a", 1, r), ("b", 1, v)])["max_correlation"] for v in [y, r + 0.0001 * y]
    )
    return metrics
