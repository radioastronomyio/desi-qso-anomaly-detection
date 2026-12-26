#!/usr/bin/env python3
# Script Name  : test_signals.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
# Script Name  : test_signals.py
# Description  : Independent synthetic controls for signal geometry and amplitudes
# Repository   : desi-qso-anomaly-detection
# Author       : GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : Run pytest on this module with the project src on PYTHONPATH.
"""Spec 04 lines 102-113, using invented hosts and the merged Spec 02 functions."""

from hashlib import sha256
from inspect import signature
from types import SimpleNamespace

import numpy as np
import pytest

from ..full_fit import BANDS, features
from ..full_injections import signal
from . import d4shapes
from . import signals as s

TOY = "toy-signal-placement"
EDGES = np.arange(1440.0, 3561.0, 4.0)
MID = EDGES[:-1] + 2
SUB = EDGES[:-1, None] + (np.arange(32) + 0.5) / 8
GOOD = np.ones(530, dtype=bool)
EM = (0.15, 0.40, 0.80)
TR = (0.10, 0.25, 0.50)
DB = (0.20, 0.45, 0.75)
BB = (0.04, 0.10, 0.20)
REPLICAS = [
    ("new_emission_2250", "emission", "2250", EM),
    ("new_trough_2400", "trough", "2400", TR),
    ("reverse", "slope", "blue", BB),
]


def overlap(windows):
    return np.logical_or.reduce([(EDGES[:-1] < b) & (EDGES[1:] > a) for a, b in windows])


FORBIDDEN = overlap(BANDS)
PRIOR = overlap([(2250 - 36, 2250 + 36), (2400 - 42, 2400 + 42)])


def place(i, host=0, good=GOOD, z=1.625):
    return s.place(s.FAMILIES[i], f"toy-{host:04d}", z, good.copy(), TOY)


def hosts():
    """Deliberately include masked finite values as well as missing values."""
    rng = np.random.default_rng(5105)  # toy hosts, never a study seed
    x = rng.lognormal(0.3, 0.3, (50, 530))
    good = rng.random(x.shape) > 0.04
    good[:, [202, 239]] = True  # at the two old lines
    good[:, [0, 1, 2, 529]] = False
    x[:, :3] = [np.nan, -0.0, 19.25]
    scales = np.nanmedian(np.where(good, x, np.nan), axis=1)
    return x, good, scales


@pytest.mark.parametrize("j", range(3))
def test_replication_50_hosts(j):
    """Vectorized historical reference vs 150 scalar applications per family."""
    profile, family, where, levels = REPLICAS[j]
    old = SimpleNamespace(profile=profile, family=family, position_or_direction=where)
    x, good, scales = hosts()
    plans = [place(8 + j, k, mask) for k, mask in enumerate(good)]
    assert all(p is not None for p in plans)
    for level, amplitude in enumerate(levels):
        expected, supported = signal(x, good, scales, old, amplitude)
        assert supported.all()
        actual = np.stack([s.apply(p, x[k].copy(), good[k].copy(), scales[k], level) for k, p in enumerate(plans)])
        assert actual.shape == expected.shape and actual.dtype == expected.dtype
        assert actual.tobytes() == expected.tobytes()


@pytest.mark.parametrize("i", range(15))
def test_identity_masks_and_geometry_lock(i):
    assert len(set(s.FAMILIES)) == len(s.FAMILIES) == 15
    mask = GOOD.copy()
    mask[[0, 1, 2, 12, 389, 403, 529]] = False
    row = 1.0 + MID / 1700
    row[:3] = [np.nan, -0.0, -48.0]
    scale = np.median(row[mask])
    p = place(i, good=mask)
    assert p is not None
    orig, valid = row.tobytes(), mask.tobytes()
    sham = np.asarray(s.apply(p, row, mask, scale, -1))
    assert sham.shape == row.shape and sham.tobytes() == orig
    output = []
    for level in (2, 0, 1):
        y = np.asarray(s.apply(p, row, mask, scale, level))
        assert y.shape == row.shape and np.isfinite(y[mask]).all()
        assert y[~mask].tobytes() == row[~mask].tobytes()
        assert np.any(y[mask] != row[mask])
        assert (row.tobytes(), mask.tobytes()) == (orig, valid)
        output.append(y.copy())
    repeated = place(i, good=mask)
    for level, expected in zip((1, 0, 2), reversed(output), strict=True):
        got = np.asarray(s.apply(repeated, row.copy(), mask.copy(), scale, level))
        assert got.tobytes() == expected.tobytes()
    if i == 14:
        # A shift cannot import a bad source or wrap across either endpoint.
        for direction in (1, -1):

            def shifted(offset, direction=direction):
                idx = np.arange(530) - direction * offset
                src = np.clip(idx, 0, 529)
                return np.where(mask & (idx == src) & mask[src], row[src], row)

            if all(y.tobytes() == shifted(k).tobytes() for k, y in zip((3, 1, 2), output, strict=True)):
                return
        pytest.fail("redshift must preserve a single direction and valid pairs")
    first = (output[1] - row)[mask]
    amplitudes = (EM, TR, EM, DB, EM, EM if first.sum() > 0 else TR, BB, BB, EM, TR, BB, BB, EM, TR)[i]
    for level, y in zip((2, 0, 1), output, strict=True):
        np.testing.assert_allclose(
            (y - row)[mask],
            first * (amplitudes[level] / amplitudes[0]),
            rtol=0,
            atol=1e-12,
        )


def test_curvature_template_and_colour():
    bands = [(MID >= a) & (MID < b) for a, b in BANDS[9:]]
    left, right = bands
    u = (MID - 2500) / 1060
    slope = ((u[left] ** 2).mean() - (u[right] ** 2).mean()) / (u[left].mean() - u[right].mean())
    ref = u * (u - slope)
    ref -= ref.mean()
    ref /= np.abs(ref).max()
    p = place(7)
    shape = np.asarray(p.shape)
    assert shape.shape == (530,)
    assert abs(shape[left].mean() - shape[right].mean()) <= 1e-12
    assert abs(shape.mean()) <= 1e-12 and abs(abs(shape).max() - 1) <= 1e-12
    np.testing.assert_allclose(abs(shape), abs(ref), rtol=0, atol=1e-12)

    # Equal unweighted means do not guarantee zero colour change on a sloped host.
    def colour(row):
        return features(row[None, :], np.ones((1, 530)), np.ones(1))["R"][0]

    for k, row in enumerate([np.ones(530), 1.0 + 0.25 * u]):
        y = s.apply(p, row.copy(), GOOD.copy(), np.median(row), 2)
        delta = (y / row - 1) / BB[2]
        np.testing.assert_allclose(delta, ref * np.sign(delta @ ref), rtol=0, atol=1e-12)
        assert bool(abs(colour(y) - colour(row)) > 1e-12) == bool(k)


def test_nuisance_observed_bins_and_sine():
    # Nonintegral boundaries distinguish 32-point quadrature from sampling centres.
    z = 1.614
    obs = SUB * (1 + z)
    row = 3.1 + 0.2 * (MID - 2500) / 1060
    for i, templates, amplitude in [
        (11, [(obs >= t).mean(axis=1) for t in (5780, 7570)], BB[1]),
        (12, [np.exp(-0.5 * ((obs - c) / 4) ** 2).mean(axis=1) for c in (5577.5, 6301.5, 6365)], EM[1]),
        (13, [((obs >= a) & (obs < b)).mean(axis=1) for a, b in [(6860, 6950), (7580, 7700)]], TR[1]),
    ]:
        p = place(i, z=z)
        y = s.apply(p, row.copy(), GOOD.copy(), 3.1, 1)
        change = (y - row) / (3.1 * amplitude) if i == 12 else (y / row - 1) / amplitude
        signs = (-1,) if i == 13 else (-1, 1)
        assert any(np.allclose(change, sign * t, rtol=0, atol=1e-12) for t in templates for sign in signs), s.FAMILIES[
            i
        ]
    angles = SUB * (2 * np.pi / 240)
    basis = np.column_stack([f(angles).mean(axis=1) for f in (np.sin, np.cos)])
    y = s.apply(place(6), row.copy(), GOOD.copy(), 3.1, 0)
    delta = (y / row - 1) / BB[0]
    coef = np.linalg.lstsq(basis, delta, rcond=None)[0]
    assert abs(np.linalg.norm(coef) - 1.0) <= 1e-12
    np.testing.assert_allclose(basis @ coef, delta, rtol=0, atol=1e-12)


def test_primary_placement_histogram_and_score_order():
    """Hash the placement itself, never the potentially changing score."""

    def panel(hosts, levels):
        digests = {}
        histogram = np.zeros((6, 530), dtype=int)
        for k in hosts:
            for i in range(6):
                p = place(i, k)
                assert p is not None
                indices = np.array(sorted(p.touched), dtype=int)
                assert len(indices) == len(set(indices)) > 0
                assert indices[0] >= 0 and indices[-1] < len(GOOD)
                assert not FORBIDDEN[indices].any()
                assert bool(p.outside) == (not PRIOR[indices].any())
                histogram[i, indices] += 1

                def fingerprint(p=p):
                    h = sha256(np.asarray(sorted(p.touched), dtype="<i8").tobytes())
                    h.update(np.asarray(p.shape, dtype="<f8").tobytes())
                    h.update(bytes([int(p.outside)]))
                    return h.digest()

                digests[k, i] = fingerprint()
                for level in levels:
                    flux = 1.2 + 0.1 * np.cos(MID / 200 + k)
                    y = s.apply(p, flux.copy(), GOOD.copy(), np.median(flux), level)
                    assert np.isfinite(np.mean((flux - y) ** 2))
                    assert fingerprint() == digests[k, i]
        return histogram, sha256(b"".join(digests[k] for k in sorted(digests))).digest()

    first, digest = panel(range(32), [0, 1, 2])
    second, reordered = panel(reversed(range(32)), [2, 1, 0])
    assert digest == reordered and np.array_equal(first, second)
    assert not first[:, FORBIDDEN].any()
    assert np.all(np.count_nonzero(first, axis=1) > 0)
    assert np.count_nonzero(first[4]) == 101
    assert not np.array_equal(first[0], first[1])  # labelled family substreams


def intercept(monkeypatch, wrapper):
    # Both import styles must see the same independent geometry probe.
    original = d4shapes.template
    for name, value in vars(s).copy().items():
        if value is original:
            monkeypatch.setattr(s, name, wrapper)
    monkeypatch.setattr(d4shapes, "template", wrapper)


def test_proposal_cap_and_invalid_support(monkeypatch):
    for i in range(15):
        assert place(i, good=~GOOD) is None
    for i, bad in [(4, 2250), (4, 2649), (5, 1549)]:
        mask = GOOD.copy()
        mask[(bad - 1440) // 4] = False
        assert place(i, good=mask) is None

    def reject(*args, **kwargs):
        nonlocal attempts
        attempts += 1
        assert attempts <= limit, "placement exceeded the proposal cap"

    intercept(monkeypatch, reject)
    for i in range(6):
        attempts, limit = 0, 1 if i == 4 else 64
        assert place(i) is None
        assert 0 < attempts <= limit


def test_primary_geometry_and_physical_amplitudes(monkeypatch):
    """Reintegrate independently from the continuous parameters before injection."""
    original = d4shapes.template
    proposals = []

    def observe(*args, **kwargs):
        params = signature(original).bind(*args, **kwargs)
        params.apply_defaults()
        d = params.arguments
        if d["lines"] is not None:
            d["lines"] = tuple(d["lines"])
        trial = original(**d)
        if trial is not None:
            proposals.append(d)
        return trial

    intercept(monkeypatch, observe)
    z = 1.625
    row = 2.5 + 0.2 * (MID - 2500) / 1060
    signs = set()
    for k in range(16):
        for i in range(6):
            proposals.clear()
            p = place(i, k, z=z)
            assert p is not None and len(proposals) == 1
            d = proposals[0]
            np.testing.assert_array_equal(d["edges"], EDGES)
            assert set(map(tuple, d["forbidden"])) == set(BANDS)
            assert bool(d["plateau"]) == (i == 4)
            if i == 4:
                expect = np.clip(np.minimum(SUB - 2250, 2650 - SUB) / 16, 0, 1)
                support = overlap([(2250, 2650)])
            else:
                lines = sorted(d["lines"])
                assert len(lines) == (2 if i == 3 else 1)
                c, sigma, height = lines[0]
                assert 1440 <= c < 3560 and height == 1
                lo, hi = [(8, 28), (8, 28), (1.5, 4), (1.6, 1.6), None, (2, 4)][i]
                assert lo <= sigma <= hi
                if i == 3:
                    factor = c / 2796
                    assert 1 / (1 + z) <= factor < 1
                    assert lines[1] == pytest.approx((2803 * factor, 1.6, 0.7), abs=1e-12)
                if i == 5:
                    assert c == 1549
                windows = [(c - 3 * w, c + 3 * w) for c, w, a in lines]
                assert all(1440 <= a < b <= 3560 for a, b in windows)
                support = overlap(windows)
                expect = sum(
                    np.where(abs(SUB - c) <= 3 * w, a * np.exp(-0.5 * ((SUB - c) / w) ** 2), 0) for c, w, a in lines
                )
            np.testing.assert_array_equal(sorted(p.touched), np.flatnonzero(support))
            expected = expect.mean(axis=1)
            np.testing.assert_allclose(abs(np.asarray(p.shape)), expected, atol=1e-12, rtol=0)
            for level in range(3):
                y = s.apply(p, row.copy(), GOOD.copy(), np.median(row), level)
                trough = i in (1, 3) or (i == 5 and y.sum() < row.sum())
                if i == 5:
                    signs.add(trough)
                if trough:
                    ref = row * (1 - expected * (DB if i == 3 else TR)[level])
                else:
                    ref = row + np.median(row) * expected * EM[level]
                np.testing.assert_allclose(y, ref, rtol=0, atol=1e-12)
    assert signs == {False, True}
