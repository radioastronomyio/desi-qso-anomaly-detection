#!/usr/bin/env python3
# Script Name  : test_local.py
# Description  : Predeclared DESI N4 and C1 synthetic boundary tests
# Repository   : desi-qso-anomaly-detection
# Author       : Sol (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Run only after the fixture pin is committed.
"""Native-response, Wilson, localization and readback regression fixtures."""

from dataclasses import replace

import numpy as np
import pytest

from .local_native import (
    PLACEMENTS,
    RESPONSES,
    Native,
    Response,
    eligibility,
    expected_information,
    geometry,
    line_measurement,
    protection,
    statistics,
    wilson,
)
from .local_study import (
    _aggregate,
    _fit,
    _lower_bound,
    _percentiles,
    _rest_overlay,
    _strengths,
    _tape,
    _verdict,
)
from .local_verify import _condition, verify_calibration

PTS = dict.fromkeys(("S", "T", "E", "D", "R"), 0.5)
COUNTS = dict.fromkeys(PTS, 1000)


@pytest.mark.parametrize(
    ("n", "r", "false", "bypasses", "ordinary", "expected"),
    [
        (0, 0, 0, 0, True, False),
        (199, 199, 0, 0, True, False),
        (200, 99, 0, 0, True, False),
        (200, 100, 0, 0, True, True),
        (200, 100, 1, 0, True, False),
        (300, 150, 1, 0, True, True),
        (300, 150, 2, 0, True, False),
        (300, 300, 0, 1, True, False),
        (300, 300, 0, 0, False, False),
    ],
)
def test_independent_wilson_gate(n, r, false, bypasses, ordinary, expected):
    assert eligibility(n, r, false, bypasses, ordinary) is expected
    assert _condition(n, r, false, bypasses, ordinary) is expected


def test_wilson_upper_endpoint():
    assert wilson(0, 200)[1] == pytest.approx(0.018845326377266575)
    assert wilson(1, 200)[1] == pytest.approx(0.027773704397892935)
    assert wilson(1, 300)[1] == pytest.approx(0.01863669369453168, abs=0.000005)
    assert wilson(2, 300)[1] > 0.02
    assert wilson(0, 0) is None


def test_strength_partition_and_protection():
    tape = _tape()
    targets = _strengths(tape, 0)
    assert targets.shape == (5, 12, 50)
    assert len(tape.records) == 9
    for b in range(0, 12, 4):
        third = targets[:, b : b + 4, :]
        assert ((third >= 2) & (third < 5)).sum() == 750
        assert ((third >= 6) & (third < 8)).sum() == 250
    assert protection(5, 5) == "protected"
    assert protection(5, 4.999) == "unprotected"
    assert protection(-8, 7) == "unprotected"
    assert protection(5, np.nan) == "unsupported"


def _native(n=50):
    return Native(
        np.ones((1, 2, n)),
        np.ones((1, 2, n)),
        np.zeros((1, 2, n), int),
        np.ones((1, 2, 125)),
        np.ones((1, 2, 125)),
        np.zeros((1, 2, 125), int),
    )


def test_native_response_and_offset():
    i = Response("B", RESPONSES[0], 1.0)
    j = Response("R", RESPONSES[1], 1.0)
    edges = np.arange(-2.5, 3.5)
    a, b = i.native(0.0, edges), j.native(0.0, edges)
    assert a.sum() == b.sum() == 1.0
    assert a[2] - b[2] == 0.25
    assert ((a - b) ** 2 / 2).mean() == 3 / 320
    assert ((b - a) ** 2 / 2).mean() == 3 / 320
    assert not ((a - i.native(0.0, edges)) ** 2).any()
    shifted = np.arange(-2.75, 3.26)
    x, y = i.native(0.0, shifted), j.native(0.0, shifted)
    assert x.sum() == y.sum() == 1.0
    assert x[2:4].tolist() == [7 / 16, 5 / 16]
    assert not np.array_equal(b, y)
    integrated = replace(i, includes_pixels=True)
    np.testing.assert_array_equal(integrated.native(0.0, edges), a)
    assert integrated.native(0.0, shifted) is None
    assert replace(j, mass=()).native(0.0, edges) is None
    assert j.native(0.0, edges[1:]) is None


@pytest.mark.parametrize(("joint", "n"), [(0, 50), (1, 125)])
def test_native_scan_no_mask_compression_and_earliest_tie(joint, n):
    edges, _, kernels = geometry(joint)
    base = _native(n)
    full, windows = statistics(base)
    assert windows.shape == (1, n - 4)
    assert full[0] == 0 and np.argmax(windows[0]) == 0
    assert _rest_overlay(joint, edges)[2].any()
    np.testing.assert_allclose(kernels @ np.diff(edges), [1.0, 1.0], atol=1e-11)
    base.bits[0, 0, n - 1] = 64
    full, windows = statistics(base)
    assert full[0] == 0 and np.isnan(windows).all()
    base.side_bits[0, 1, :63] = 16
    full, windows = statistics(base)
    assert np.isnan(full).all() and np.isnan(windows).all()


@pytest.mark.parametrize("direction", (1.0, -1.0))
def test_same_line_flux_set_from_variance_then_measured_with_correct_sign(direction):
    _, _, kernels = geometry(0)
    base = _native()
    start = PLACEMENTS[0]
    expected = expected_information(base.weight, base.side_weight, kernels, start)
    amp = 4.999 / expected.min()
    planted = base.with_flux(base.flux + direction * amp * kernels)
    sn, info = line_measurement(planted, kernels, start, np.array([direction]))
    np.testing.assert_allclose(info, expected)
    np.testing.assert_allclose(sn, expected * amp)
    assert sn.min() == pytest.approx(4.999)
    assert protection(*sn[0]) == "unprotected"
    np.testing.assert_array_equal(base.bits, planted.bits)
    np.testing.assert_array_equal(base.weight, planted.weight)


def test_cut_support_and_localization_contradiction_and_second_feature():
    data = np.tile(np.arange(1000.0)[:, None], (1, 3))
    data[0, 1] = np.nan
    cuts = _fit(data)
    assert cuts == [[1000, 989.01], [999, None], [1000, 989.01]]
    windows = np.array([1.0, 3.0, 1.0, 8.0])
    sn = np.array([12.0, 0.0])
    info = np.ones(2)
    cut = [[1000, 2.0], [1000, 2.0]]

    def verdict(full, start, snr=sn, pct=PTS, counts=COUNTS, second=False, limits=cut):
        return _verdict(full, windows, snr, info, limits, 3, pct, counts, start, second)

    assert verdict(2.0, 1)["verdict"] == "indeterminate"
    distant = verdict(3.0, 0)
    assert distant["peak"] == 3 and distant["scan_high"] and not distant["localized"]
    assert distant["verdict"] == "indeterminate"
    assert verdict(3.0, 1)["verdict"] == "explained"
    contradictory = verdict(3.0, 1, np.array([12.0, 5.0]))
    # Unit errors in each arm give a combined error of sqrt(2).
    # Retain the original pair. Its 7/sqrt(2) discrepancy is below five.
    assert 7 / np.sqrt(2) < 5 < 8 / np.sqrt(2)
    assert contradictory["conflict"] and not contradictory["positive"]
    assert contradictory["verdict"] == "indeterminate"
    # A simultaneous discrepancy and a protected shared line still veto retirement.
    contradictory = verdict(3.0, 1, np.array([13.0, 5.0]))
    assert contradictory["conflict"] and contradictory["positive"]
    assert contradictory["verdict"] == "indeterminate"
    assert verdict(3.0, 1, pct={**PTS, "R": 0.998}, second=True)["verdict"] == "survives"
    assert verdict(3.0, 1, pct={**PTS, "S": 0.95})["verdict"] == "indeterminate"
    assert verdict(3.0, 1, counts={**COUNTS, "R": 999})["verdict"] == "indeterminate"
    assert not verdict(3.0, 1, limits=cuts[:2])["supported"]


def test_own_snr_boundaries_and_masked_reference_membership():
    assert _lower_bound(4, 2) == (18.8, "reference:0:2:0000")
    reference = np.tile(np.linspace(0, 1, 1000)[:, None], (1, 5))
    reference[100, 4] = np.nan
    pcts, count = _percentiles(reference, np.full((1, 5), 0.5))
    assert count == {**COUNTS, "R": 999}
    np.testing.assert_allclose(pcts[0, :4], [0.5] * 4)
    assert np.isnan(pcts[0, 4])


def test_protected_triplets_cannot_fill_short_denominator():
    rows = []
    for i in range(500):
        unprotected = i < 199
        ordinary = {
            "supported": True,
            "positive": False,
            "verdict": "indeterminate",
            "conflict": False,
            "global_high": False,
            "scan_high": False,
            "localized": False,
        }
        rows.append(
            {
                "protection": "unprotected" if unprotected else "protected",
                "outcomes": {
                    "clean": ordinary,
                    "genuine": ordinary,
                    "artifact": {**ordinary, "positive": True, "verdict": "explained"},
                },
                "ordinary_flags": [False, True],
                "file": f"fake-{i // 8}",
                "fold": 0,
                "bin": 0,
            }
        )
    result = _aggregate(0, 0, rows, [])
    assert (result["unprotected"], result["protected"], result["artifact_recovery"]["hits"]) == (199, 301, 199)
    assert result["enabled"] is False


def test_stale_calibration_commitment():
    with pytest.raises(ValueError, match="local calibration seal mismatch"):
        verify_calibration({"sha256": "0" * 64}, "1" * 64)
