#!/usr/bin/env python3
# Script Name  : test_thresholds.py
# Description  : Synthetic controls for DESI 05 screening calibration
# Repository   : desi-qso-anomaly-detection
# Author       : GPT (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : python -m pytest -q src/dqad_audit/vetting/test_thresholds.py
"""Use toy rows, including unsupported channels, leakage and deficient cells."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from scipy.stats import binomtest

from .thresholds import _own_snr, _rotation, summarize_pairs, validate_metrics, wilson


def test_wilson_against_reference():
    for hits in range(20):
        limits = binomtest(hits, 19).proportion_ci(method="wilson")
        np.testing.assert_allclose(wilson(hits, 19), limits, atol=1e-12, rtol=0)
    assert wilson(0, 0) is None
    with pytest.raises(ValueError):
        wilson(3, 2)


def test_max_per_host_linear_cut_and_inadequate_bin():
    # Exactly one large entry per control. Pooling all positions would
    # underestimate the cutoff. One incomplete scan leaves bin 1 short.
    x = np.arange(1000.0)
    scores = np.zeros((2000, 3))
    scores[np.arange(2000), np.arange(2000) % 3] = np.tile(x, 2)
    scores[-1, 0] = np.nan
    bins = np.arange(2000) // 1000
    clean = np.array([[988.0, 0, 0], [0, 0, 0], [0, np.nan, 0]])
    planted = np.array([[0, 0, 990.0], [0, 0, 2000.0], [0, 0, 2000.0]])
    cuts, flags = validate_metrics("A3", scores, bins, clean, planted, [0, 1, 0])
    assert cuts[0]["upper"] == pytest.approx(989.01)
    assert cuts[1]["usable"] == 999 and cuts[1]["rule"] == "inadequate"
    np.testing.assert_equal(flags, [[0, 1], [np.nan, np.nan], [np.nan, 1]])
    frozen, _ = validate_metrics("A3", scores, bins, planted * 1e6, clean, [0, 1, 0])
    assert frozen == cuts
    with pytest.raises(ValueError, match="incomplete window"):
        validate_metrics("A3", scores[:, :2], bins, clean, planted, [0, 1, 0])


def test_equivalent_widths_both_tails_and_bin_locality():
    x = np.arange(2000.0)
    ref = np.stack([x, x + 20, x - 30], axis=1)
    observations = np.array([[500.0, 20.0, 500.0], [500.0, 500.0, 970.0], [500.0, 500.0, 500.0]])
    cuts, flags = validate_metrics("K5", ref, np.arange(2000) // 1000, observations, observations, [0, 0, 0])
    assert [c["line"] for c in cuts[:3]] == [1549, 1909, 2800]
    assert cuts[0]["lower"] == pytest.approx(9.99)
    assert cuts[3]["lower"] == pytest.approx(1009.99)
    np.testing.assert_equal(flags, [[1, 1], [1, 1], [0, 0]])


def test_fixed_rule_is_not_recalibrated():
    _, flags = validate_metrics("K1", [1, 1], [0, 0], [0], [1], [0])
    np.testing.assert_equal(flags, [[0, 1]])
    with pytest.raises(ValueError, match="binary"):
        validate_metrics("K1", [1], [0], [0.2], [1], [0])


def test_support_and_half_recovery():
    flags = np.zeros((200, 2))
    flags[:100, 1] = 1
    flags[1, 0] = 1
    result = summarize_pairs(flags)
    assert not result["inadequate"] and result["supported_negatives"] == "negative"
    assert result["sensitivity"]["fraction"] == 0.5
    assert result["false_alarm"]["fraction"] == 1 / 200
    short = summarize_pairs(flags[:199])
    assert short["inadequate"] and short["supported_negatives"] == "indeterminate"
    flags[0, 1] = 0
    weak = summarize_pairs(flags)
    assert not weak["inadequate"] and weak["supported_negatives"] == "indeterminate"
    flags[-1, 1] = np.nan
    lost = summarize_pairs(flags)
    assert lost["paired"] == 199 and lost["inadequate"] and lost["lost_planted"] == 1
    assert lost["sensitivity"]["total"] == 199 and lost["false_alarm"]["total"] == 200
    assert lost["paired_sensitivity"]["total"] == lost["paired_false_alarm"]["total"] == 199
    flags[:, 1] = 1
    flags[13, 0] = np.nan
    assert summarize_pairs(flags)["inadequate"]


def test_d1_joint_counts_each_host_once_and_keeps_support():
    # 2,000 references make both mid-CDF cutoffs exactly attainable.
    x = np.arange(2000.0)
    ref = pd.DataFrame(dict(snr_bin=0, V0=x, T=x, E=x, D=x, R=x))
    # 1,979 smaller plus half of two tied scores reaches 0.99 exactly.
    ref.loc[1980, "V0"] = 1979.0
    controls = pd.DataFrame(
        dict(snr_bin=0, group=2, V0=[1979, 10, 0, 10], T=[1994.5, 1994.5, 1994, np.nan], E=1.0, D=1.0, R=1.0)
    )
    result = {cell["support"]: cell for cell in _own_snr(ref, controls)}
    full = result["STEDR"]["rates"]
    assert full["S"]["hits"] == 1 and full["T"]["hits"] == 2
    assert full["joint"]["hits"] == 2 and full["joint"]["total"] == 3
    assert result["SEDR"]["rates"]["T"]["fraction"] is None
    assert result["SEDR"]["rates"]["joint"]["total"] == 1
    assert _own_snr(ref.iloc[:999], controls)[0]["rates"]["joint"]["total"] == 0


def test_rotation_exclusions_and_file_leakage():
    frame = pd.DataFrame(
        dict(
            row_uid=["toy0", "toy1", "toy2"],
            target_id=[0, 1, 2],
            tile_id=["toy-a", "toy-b", "toy-c"],
            snr=2.0,
            fold=[1, 1, 0],
            model_digest="toy-model",
        )
    )
    corpus = SimpleNamespace(eligible=frame, discovery=frame, validation=np.array([2]))
    r = SimpleNamespace(
        calibration=frame.iloc[:2],
        cal=np.array([0, 1]),
        evaluation=np.array([2]),
        validation=np.array([2]),
        development=np.array([0]),
        model_digest="toy-model",
    )
    dev, val = _rotation(corpus, 0, r, [1])
    assert dev.index.tolist() == [0] and val.index.tolist() == [2]
    with pytest.raises(ValueError, match="selection"):
        _rotation(corpus, 0, r, [])
    with pytest.raises(ValueError, match="wrong calibration"):
        _rotation(corpus, 1, r, [1])
    frame.loc[2, "tile_id"] = "toy-a"
    with pytest.raises(ValueError, match="same file"):
        _rotation(corpus, 0, r, [1])
