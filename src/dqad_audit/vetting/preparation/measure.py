#!/usr/bin/env python3
# Script Name  : measure.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Measurements on actual arrays. Plants perturb pixels, never flags."""

import numpy as np

from ...spectral_loader import WAVE_MAX
from .. import classes, screens
from ..signals import EDGES, WAVE
from .fixtures import check

UNIQUE = 3600 + np.arange(7750) * 0.8
UNIQUE[-1] = WAVE_MAX
WAVE_N = np.r_[UNIQUE[:2751], UNIQUE[2700:5026], UNIQUE[4900:]]
ARMS = (slice(None, 2751), slice(2751, 5077), slice(5077, None))
JOINTS = (screens.A1_BAND, screens.A2_BAND)
WINDOWS = (*screens.SKY_BANDS, *screens.O2_BANDS, (3600, 3800))
TRIAL = (0.5, 0.75, 1.0)
RESOLUTION = 1.6


def native(ids, snr):
    j = np.asarray(ids)[:, None]
    # A small common ripple and a distinct within-arm residual, in flux units.
    base = 1 + 0.012 * np.sin(0.017 * WAVE_N + j * 0.91)
    f = base + 0.017 * np.cos(np.arange(7927) * 0.31 + j * 0.727)
    bits = np.zeros(f.shape, np.int32)
    bits[np.arange(len(ids)), np.asarray(ids) % 7927] = 4
    bits[j[:, 0] % 97 == 0, 2460:2660] = 8
    w = np.broadcast_to(np.asarray(snr, float)[:, None] ** 2, f.shape).copy()
    w[bits != 0] = 0.0
    return f, w, bits


def overlap(f, w, k):
    """Equal wavelengths before stable merge. Require each side independently."""
    lo, hi = JOINTS[k]
    mid = (lo + hi) / 2
    pair = []
    sides = []
    ok = np.ones(len(f), bool)
    for arm, start in zip(ARMS[k : k + 2], (mid - 100, mid), strict=True):
        a = WAVE_N[arm]
        both = (a >= lo) & (a < hi)
        side = (a >= start) & (a < start + 100)
        b = f[:, arm][:, side]
        v = w[:, arm][:, side]
        valid = (v > 0) & np.isfinite(b + v)
        ok &= 2 * valid.sum(axis=1) >= side.sum()
        weight = np.where(valid, v, 0.0)
        total = np.maximum(weight.sum(axis=1), 1e-12)
        sides.append((np.sum(np.where(valid, b, 0.0) * weight, axis=1) / total, 1 / total))
        pair.append((a[both], f[:, arm][:, both], w[:, arm][:, both]))
    (a, x, u), (b, y, v) = pair
    check(np.array_equal(a, b), "pair alignment")
    valid = (u > 0) & (v > 0) & np.isfinite(x + y + u + v)
    ok &= 2 * valid.sum(axis=1) >= len(a)
    power = np.divide((x - y) ** 2 * u * v, u + v, out=np.zeros_like(u), where=valid)
    chi = power.sum(axis=1) / np.maximum(valid.sum(axis=1), 1)
    step = np.abs(sides[1][0] - sides[0][0]) / np.sqrt(sides[1][1] + sides[0][1])
    return np.where(ok[:, None], np.column_stack((chi, step)), np.nan)


def instrument(ids, snr, draw=None):
    f, w, bits = native(ids, snr)
    n = len(f)
    out = {}
    for k, (lo, hi) in enumerate(JOINTS):
        g = f
        if draw is not None:
            g = f.copy()
            a = WAVE_N[ARMS[k]]
            g[:, ARMS[k]][:, (a >= lo) & (a < hi)] += 0.4
        out[f"A{k + 1}"] = overlap(g, w, k)
    residual = f - 1
    power = w * residual**2
    total = power.sum(axis=1)
    shares = []
    for lo, hi in WINDOWS:
        region = (WAVE_N >= lo) & (WAVE_N < hi)
        valid = (w[:, region] > 0).sum(axis=1) * 2 >= region.sum()
        part = power[:, region].sum(axis=1)
        if draw is not None:
            changed = ((residual[:, region] + 0.4) ** 2 * w[:, region]).sum(axis=1)
        else:
            changed = part
        shares.append(np.where(valid, changed / (total - part + changed), np.nan))
    out.update(A3=np.column_stack(shares[:3]), A4=np.column_stack(shares[3:5]), A5=shares[5])
    peak = np.argmax(power[:, :2751], axis=1)
    if draw is not None:
        bits = bits.copy()
        bits[np.arange(n), np.minimum(peak + 1, 2750)] = 2
    near = np.clip(peak[:, None] + np.arange(-2, 3), 0, 2750)
    out["A6"] = ((bits != 0) | (w == 0))[np.arange(n)[:, None], near].any(axis=1).astype(float)
    # A numerical width is available only for these invented native controls.
    out["K4"] = np.full(n, np.nan)
    for j, idx in enumerate(ids):
        if idx % 19 == 0:
            continue
        if draw is not None:
            z = TRIAL[int(draw[j] % 3)]
            for center in classes.K4_LINES:
                loc = np.argmin(abs(WAVE_N - center * (1 + z)))
                f[j, loc] -= 0.65
        # Each of the four minima is off the native seams on this test grid.
        a = WAVE_N[:2751]
        states = [classes.lower_z(a, f[j, :2751], w[j, :2751], z, 1.5, RESOLUTION) for z in TRIAL]
        if "positive" in states:
            out["K4"][j] = 1
        elif all(state == "negative" for state in states):
            out["K4"][j] = 0
    return out


LIMITS = tuple((c - 24, c + 24) for c in classes.EW_LINES) + ((2250, 2650),)
INTERVALS = [(WAVE >= lo) & (WAVE < hi) for lo, hi in LIMITS]
BLUE = [
    (EDGES[:-1] < c * (1 - 3000 / classes.C)) & (EDGES[1:] > c * (1 - 21000 / classes.C)) for c in classes.BLUE_LINES
]
EXCLUDE = np.logical_or.reduce(INTERVALS + BLUE)


def continuum(f, w, template, exclude=EXCLUDE):
    """Vectorized two-parameter log-linear WLS, on the complement only."""
    use = (~exclude) & (w > 0) & (f > 0) & (template > 0) & np.isfinite(f + w + template)
    x = np.log(WAVE / 2500)
    weight = np.where(use, w * f * f, 0)
    y = np.log(np.divide(f, template, out=np.ones_like(f), where=use))
    total = np.maximum(weight.sum(axis=1), 1e-12)
    xm = (weight * x).sum(axis=1) / total
    ym = (weight * y).sum(axis=1) / total
    dx = x - xm[:, None]
    den = (weight * dx**2).sum(axis=1)
    slope = (weight * dx * (y - ym[:, None])).sum(axis=1) / np.maximum(den, 1e-12)
    ok = (use.sum(axis=1) >= max(3, (~exclude).sum() / 2)) & (den > 0) & (abs(slope) <= 5)
    slope[~ok] = np.nan
    curve = template * np.exp(ym[:, None] + slope[:, None] * dx)
    return curve, slope


def known(f, w, template, draw=None):
    curve, slope = continuum(f, w, template)
    if draw is not None:
        _, slope = continuum(f * (WAVE / 2500) ** 1.5, w, template)
    ratio = f / curve
    weight = w * curve**2
    out = {"K3": slope}
    vals = []
    for band, (lo, hi) in zip(INTERVALS, LIMITS, strict=True):
        use = (weight[:, band] > 0) & np.isfinite(ratio[:, band])
        count = use.sum(axis=1)
        # Each EW or excess measurement receives only its own plant.
        local = ratio[:, band]
        if draw is not None:
            sign = 1 if lo == 2250 else np.where((draw % 2) == 0, 1.0, -1.0)[:, None]
            local = local + 0.45 * sign / curve[:, band]
        e = np.where(use, local - 1, 0).sum(axis=1) * (hi - lo) / np.maximum(count, 1)
        vals.append(np.where(count * 2 >= band.sum(), e, np.nan))
    out.update(K5=np.column_stack(vals[:3]), K6=vals[3])
    results = []
    for c, band in zip(classes.BLUE_LINES, BLUE, strict=True):
        isolated = ratio.copy()
        if draw is not None:
            isolated[:, band] *= 0.5
        good = (weight[:, band] > 0) & np.isfinite(ratio[:, band])
        states = np.where(good.all(axis=1), 0.0, np.nan)
        for j in np.flatnonzero(((isolated[:, band] < 0.9) & good).any(axis=1)):
            state = classes.trough(EDGES, isolated[j], weight[j], c)
            states[j] = {"positive": 1.0, "negative": 0.0, "partial positive": 2.0, "unknown": np.nan}[state]
        results.append(states)
    out.update(K1=results[0], K2=np.maximum(results[1], results[2]))
    # Preserve a positive from either line even where the other is unsupported.
    out["K2"] = np.where((results[1] == 1) | (results[2] == 1), 1.0, out["K2"])
    out["K2"] = np.where(((results[1] == 2) | (results[2] == 2)) & (out["K2"] != 1), 2.0, out["K2"])
    return out


def correlation(rows, grids, plant):
    """Leave each object out. No peer comes from an unselected row."""
    result = np.full(len(rows), np.nan)
    for ix in rows.groupby("tile_id").indices.values():
        if len(ix) < 2:
            continue
        p = rows.index.to_numpy()[ix]
        x = grids["flux"][p]
        use = (grids["ivar"][p] > 0).all(axis=0)
        if use.sum() < 3:
            continue
        y = x[:, use] - 1
        q = y + 0.8 * np.roll(y, 1, axis=0) if plant else y
        cross = np.corrcoef(q, y)[: len(y), len(y) :]
        np.fill_diagonal(cross, -np.inf)
        result[ix] = cross.max(axis=1)
    return result
