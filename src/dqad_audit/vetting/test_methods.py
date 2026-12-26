#!/usr/bin/env python3
# Script Name  : test_methods.py
# Description  : DESI QSO 04 methods on synthetic spectra
# Repository   : desi-qso-anomaly-detection
# Author       : GPT with Z.ai GLM-5.3-Flash for radioastronomyio
# Created      : 2026-12-25
# Usage        : See the local README for the synthetic test command.
"""Independent synthetic controls. No spectrum files or network needed."""

from fractions import Fraction
import math
import pytest
from . import d4screen as d, d4shapes as t
from .insertion import Replacement, key


def test_replacements():
    rows = [
        dict(
            uid=f"{i}",
            V0=i // 3,
            Z=i // 7,
            V3=Fraction(i // 5, 9876),
            B=Fraction(i // 8, 12345),
        )
        for i in range(1440)
    ]
    for method in ["V0", "V3", "B"]:
        control = Replacement(rows, method)
        for uid in [0, 4, 5, 6, 1338, 1339, 1340, 1341, 1439]:
            r = rows[uid]
            for c in [
                r,
                dict(r, V0=-1, Z=-1, V3=Fraction(-1), B=Fraction(-1)),
                dict(r, V0=3000, Z=3000, V3=Fraction(3), B=Fraction(3)),
                dict(
                    r, V3=r["V3"] + Fraction(1, 2**100), B=r["B"] + Fraction(1, 2**100)
                ),
            ]:
                reranked = sorted(
                    [v for v in rows if v["uid"] != r["uid"]] + [c],
                    key=lambda v: key(v, method),
                )
                actual = reranked.index(c) + 1
                assert control.rank(c) == actual
                for k in [100, 1435]:
                    assert control.enters(c, k) == (actual <= k)


def test_signal():
    assert t.template([0, 1, 2, 3], [True] * 3, [(1, 1.1)], [(1.5, 0.001, 1)]) is None
    assert t.template([0, 1, 2, 3], [True] * 3, [(0, 0.1)], [(1.5, 0.25, 1)]) is None
    assert (
        t.template(
            [0, 1, 2, 3], [True, False, True], [], [(0.5, 0.1, 1), (1.5, 0.1, 0.7)]
        )
        is None
    )
    values, support = t.template(
        [0, 1, 2, 3], [True] * 3, [(0, 1), (2, 3)], [(1.5, 0.125, 1)]
    )
    assert tuple(support) == (1,)
    flux = [2.0, 1.0, 0.5]
    assert tuple(t.inject(flux, values, 0, 3)) == tuple(flux)
    assert math.isclose(t.inject(flux, values, 0.5, 3, True)[1], 1 - 0.5 * values[1])
    wave = list(range(1440, 3561, 4))
    bands = [
        (1480, 1532),
        (1440, 1476),
        (1580, 1616),
        (1888, 1932),
        (1836, 1868),
        (1952, 1984),
        (2788, 2812),
        (2752, 2776),
        (2824, 2848),
        (3000, 3320),
        (1680, 1800),
    ]
    vals, ids = t.template(wave, [True] * 530, bands, plateau=True)
    assert math.isclose(sum(vals) * 4, 384, abs_tol=1e-10)
    assert len(ids) == 101 and max(vals) == 1
    assert t.template(wave, [True] * 530, bands, [(1549.0, 4.0, 1.0)]) is not None
    assert t.template(wave, [True] * 530, bands, [(1500.0, 4.0, 1.0)]) is None


def test_diagnostics():
    def classify(p, *args):
        return d.classify((0, p, dict.fromkeys("STEDR", 1000)), *args)

    values = dict.fromkeys("STEDR", 0.2)
    assert classify(values, True, True, False, False) == "explained"
    for k in values:
        upper = 0.99 if k == "S" else 0.9975
        lower = 0.95 if k == "S" else 0.9875
        assert (
            classify(dict(values, **{k: upper}), False, False, True, True) == "survives"
        )
        for bad in (None, lower, math.nextafter(upper, 0)):
            assert (
                classify(dict(values, **{k: bad}), True, True, False, False)
                == "indeterminate"
            )
    rows = [
        (1.0, f"u{i:05d}", dict(values, R=None if i == 0 else 0.2))
        for i in range(12000)
    ]
    c = d.Calibration(rows[::-1])
    for snr, uid, idx in [
        (0.0, "a", 0),
        (1.0, "u01000x", 1),
        (1.0, "u00999x", 0),
        (3.0, "z", 11),
    ]:
        cell, p, n = c.percentiles(snr, uid, values)
        assert idx == cell and n["T"] == 1000 and p["T"] == 0.5
        assert n["R"] == (999 if idx == 0 else 1000)
        assert p["R"] == (None if idx == 0 else 0.5)
    with pytest.raises(ValueError):
        c.percentiles(2.0, "u00000", values)


def test_prior_key_contract():
    from dqad_audit.full_keys import orders, fraction_key, CHANNELS
    from dqad_audit.full_fit import BANDS
    import pandas as pd

    assert BANDS == [
        (1480, 1532),
        (1440, 1476),
        (1580, 1616),
        (1888, 1932),
        (1836, 1868),
        (1952, 1984),
        (2788, 2812),
        (2752, 2776),
        (2824, 2848),
        (3000, 3320),
        (1680, 1800),
    ]
    ref = []
    exact = []
    for j in range(170):
        r = dict(row_uid=f"fake{j}", target_id=j, Z=j % 5, V0=j % 7)
        for i, c in enumerate(CHANNELS):
            r["n" + c] = 7 + i
            r["u" + c] = (j % 13) % (7 + i)
        v, b = fraction_key([r[k + c] for c in CHANNELS for k in ("u", "n")])
        ref.append(r)
        exact.append(dict(uid=r["row_uid"], V0=r["V0"], Z=r["Z"], V3=v, B=b))
    for name, order in orders(pd.DataFrame(ref)).items():
        assert [k[-1] for k in Replacement(exact, name).keys] == [
            ref[i]["row_uid"] for i in order
        ]


def test_masks_and_scale():
    edges = [0.0, 1.0, 2.0, 3.0]
    with pytest.raises(ValueError):
        t.template([0, 1, 1], [True, True], [], [(1, 0.1, 1)])
    for c in [(-0.01, 0.05, 1), (3, 0.2, 1)]:
        assert t.template(edges, [True] * 3, [], [c]) is None
    assert t.template(edges, [True] * 3, [(1.5, 1.6)], [(1.001, 0.001, 1)]) is None
    x, idx = t.template(edges, [False, True, False], [], [(1.5, 0.1, 1)])
    assert idx == (1,)
    flux = [float("nan"), 1.0, 2.0]
    y = t.inject(flux, x, 0.15, 2.0)
    z = t.inject([v * 7 for v in flux], x, 0.15, 14.0)
    assert math.isnan(y[0]) and y[2] == 2.0 and math.isclose(z[1], 7 * y[1])


def test_insufficient_reference_cannot_clear_a_signal():
    raw = dict.fromkeys("STEDR", 0.1)
    counts = dict.fromkeys("STEDR", 1000)
    for bad in [dict(raw, R=float("nan")), dict(raw, R=-1), dict(raw, R=None)]:
        assert d.classify((0, bad, counts), True, True, False, False) == "indeterminate"
    assert (
        d.classify((0, raw, dict(counts, R=999)), True, True, False, False)
        == "indeterminate"
    )
    assert (
        d.classify(
            (0, dict(raw, S=0.99), dict(counts, R=999)), False, False, True, True
        )
        == "survives"
    )
