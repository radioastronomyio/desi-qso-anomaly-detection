#!/usr/bin/env python3
# Script Name  : test_witness.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Known witnesses: identical rest scores do not identify an instrument failure."""

from dataclasses import replace

import numpy as np
import pytest

from .. import classes, d4screen, screens
from ..signals import WAVE
from . import witness as w
from .controls import Calibration
from .fixtures import basis, digest, encode
from .measure import WAVE_N


def case(n=1000, screen="A1", mode="spike", second=False):
    cut = [{"A1": [dict(bin=0, rule="linear", upper=5.0)]}]
    cal = Calibration(cut, {}, "s", digest(encode(["s", cut, {}])))
    f = 1 + 0.03 * np.sin(WAVE * 0.1 + np.arange(n + 1)[:, None] * 0.007)
    f[0] = 1
    f[0, screens.rest_mask(1.6, [(5760, 5800)])] = 2
    features = [(5760 / 2.6, 5800 / 2.6)]
    if second:
        f[0, 400] = 10
        features.append((3040, 3044))
    if mode == "displaced":
        features = [(2200, 2215)]
    x = np.ones((1, 7927))
    where = (WAVE_N >= 5760) & (WAVE_N < 5800)
    if mode != "erased":
        x[0, :2751][where[:2751]] = 2.0
    if mode in ("genuine", "conflict"):
        x[0, 2751:][where[2751:]] = 2.0 if mode == "genuine" else 1.4
    obj = w._bind(
        [str(i) for i in range(n + 1)],
        0,
        0,
        1,
        cal,
        1.6,
        features,
        screen,
        (x, np.full_like(x, 400.0), np.zeros_like(x, int)),
        (f, np.full_like(f, 400.0), np.zeros_like(f, bool)),
        basis(0, n),
    )
    return obj, cal


def test_local():
    original = None
    for mode in ("spike", "erased", "genuine", "conflict", "displaced"):
        obj, cal = case(mode=mode)
        result = w.resolve(obj, cal, "s")
        if original is None:
            original = result["original"]
        assert original == result["original"]
        row = result["witnesses"][0]
        assert (row["state"] == "explained") == (mode == "spike")
        if mode == "conflict":
            assert row["contradiction"]
    obj, cal = case(second=True)
    assert [r["state"] for r in w.resolve(obj, cal, "s")["witnesses"]] == ["survives", "survives"]


def test_forgery():
    obj, cal = case()
    for changed in (dict(ids=("other", *obj.ids[1:])), dict(threshold="stale"), dict(rotation=1), dict(screen="A2")):
        with pytest.raises(ValueError):
            w.resolve(replace(obj, **changed), cal, "s")
    for key in ("positive_evidence", "complete", "second_feature", "conflict"):
        with pytest.raises(TypeError):
            w.resolve(obj, cal, "s", **{key: True})
    for screen in ("A6", "A7", "K5", "K6"):
        obj, cal = case(screen=screen)
        assert w.resolve(obj, cal, "s")["witnesses"][0]["state"] == "indeterminate"
    obj.native[2][0, 2700] = 8
    with pytest.raises(ValueError):
        w.resolve(obj, cal, "s")


def test_original_support():
    obj, cal = case(n=999)
    assert w.resolve(obj, cal, "s")["witnesses"][0]["state"] == "indeterminate"
    obj, cal = case()
    after = w.diagnostic(obj, np.zeros(530, bool))
    assert after == w.resolve(obj, cal, "s")["original"]
    # Compute the no-op value from the independent, unmasked original scorer.
    from ...full_fit import score

    raw, _ = score(obj.model, *obj.rest)
    for channel, name in zip(d4screen.CHANNELS, ("V0", "T", "E", "D", "R"), strict=True):
        values = raw[name].to_numpy()
        less = np.sum(values[1:] < values[0])
        same = np.sum(values[1:] == values[0])
        assert after[1][channel] == (less + same / 2) / 1000
    assert w.resolve(obj, cal, "s")["references"] == digest(encode(obj.ids[1:]))
    assert all(n == 1000 for n in after[2].values())
    mask = (WAVE >= 1480) & (WAVE < 1532)
    assert w.diagnostic(obj, mask)[1]["T"] is None
    for k in d4screen.CHANNELS:
        for value, status in (
            (d4screen.EXPLAINED_MAX[k], "indeterminate"),
            (d4screen.SURVIVE[k], "survives"),
            (None, "indeterminate"),
        ):
            diag = (0, {**dict.fromkeys(d4screen.CHANNELS, 0.3), k: value}, after[2])
            assert d4screen.classify(diag, True, True, False, False) == status
    for claim in (None, dict(validated=True), dict(z_min=0.05, z_max=6.8, validated=True)):
        assert classes.redshift(claim) == dict(Z1="unknown", Z2="unknown", D4=False)
