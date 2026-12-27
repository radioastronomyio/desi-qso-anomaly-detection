#!/usr/bin/env python3
# Script Name  : local_native.py
# Description  : Synthetic native response and local arm-joint measurements
# Repository   : desi-qso-anomaly-detection
# Author       : Sol (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : See dqad_qualification.local_study.
"""No real response mapping is supplied. All kernels and fluxes are invented."""

from dataclasses import dataclass
from math import sqrt

import numpy as np

from dqad_audit.vetting.preparation.measure import ARMS, JOINTS, WAVE_N

WIDTH = 5
PAIR_COUNTS = (50, 125)
SIDE_N = 125
MODEL_VERSION = "invented-piecewise-constant-density-v1"
RESPONSES = ((0, 1 / 4, 1 / 2, 1 / 4, 0), (1 / 8, 1 / 4, 1 / 4, 1 / 4, 1 / 8))
PLACEMENTS = (20, 58)
WILSON_Z = 1.959963984540054


@dataclass(frozen=True)
class Response:
    arm: str
    mass: tuple
    width: float
    version: str = MODEL_VERSION
    includes_pixels: bool = False

    def native(self, centroid, edges):
        """Return unit-area observed flux density, or None if unsupported."""
        mass, edges = np.asarray(self.mass, float), np.asarray(edges, float)
        if (
            self.version != MODEL_VERSION
            or edges.ndim != 1
            or edges.size < 2
            or not np.isfinite(edges).all()
            or np.any(np.diff(edges) <= 0)
            or not np.isfinite([self.width, centroid]).all()
            or self.width <= 0
            or mass.shape != (WIDTH,)
            or not np.isfinite(mass).all()
            or (mass < 0).any()
            or mass.sum() != 1
        ):
            return None
        band = centroid + (np.arange(WIDTH + 1) - WIDTH / 2) * self.width
        active = np.flatnonzero(mass)
        if edges[0] > band[active[0]] or edges[-1] < band[active[-1] + 1]:
            return None
        if self.includes_pixels:
            # An already integrated operator has meaning only on its own grid.
            indices = np.searchsorted(edges, band)
            if (indices >= len(edges)).any() or not np.array_equal(edges[indices], band):
                return None
            density = np.zeros(len(edges) - 1)
            density[indices[:-1]] = mass / self.width
            return density
        lengths = np.maximum(0, np.minimum(edges[1:, None], band[1:]) - np.maximum(edges[:-1, None], band[:-1]))
        return (lengths @ (mass / self.width)) / np.diff(edges)


def geometry(joint):
    lo, hi = JOINTS[joint]
    left, right = (WAVE_N[arm] for arm in ARMS[joint : joint + 2])
    x, y = (wave[(wave >= lo) & (wave < hi)] for wave in (left, right))
    if len(x) != PAIR_COUNTS[joint] or not np.array_equal(x, y):
        raise ValueError("native pairing changed")
    sides = (left[(left >= lo - 100) & (left < lo)], right[(right >= hi) & (right < hi + 100)])
    if any(len(wave) != SIDE_N for wave in sides):
        raise ValueError("adjacent sideband coverage changed")
    edges = lo + (np.arange(len(x) + 1) - 0.5) * 0.8
    start = PLACEMENTS[joint]
    center = x[start + WIDTH // 2]
    response = [Response(arm, mass, 0.8) for arm, mass in zip(("BR", "RZ")[joint], RESPONSES, strict=True)]
    # Use the same edge construction to avoid a spurious roundoff-only tail.
    kernels = np.stack([r.native(center, center + (np.arange(len(x) + 1) - start - WIDTH / 2) * 0.8) for r in response])
    if np.any(kernels[:, :start]) or np.any(kernels[:, start + WIDTH :]):
        raise ValueError("synthetic profile falls outside the frozen feature")
    return edges, center, kernels


@dataclass(frozen=True)
class Native:
    flux: np.ndarray
    weight: np.ndarray
    bits: np.ndarray
    side_flux: np.ndarray
    side_weight: np.ndarray
    side_bits: np.ndarray

    def with_flux(self, flux):
        return Native(flux, self.weight, self.bits, self.side_flux, self.side_weight, self.side_bits)


def usable(flux, ivar, bits):
    return np.isfinite(flux) & np.isfinite(ivar) & (ivar > 0) & (bits == 0)


def side_statistics(sample):
    good = usable(sample.side_flux, sample.side_weight, sample.side_bits)
    w = np.where(good, sample.side_weight, 0.0)
    total = w.sum(axis=2)
    mean = (np.where(good, sample.side_flux, 0.0) * w).sum(axis=2) / np.maximum(total, 1e-300)
    support = (2 * good.sum(axis=2) >= good.shape[2]) & (mean > 0)
    variance = np.divide(1.0, total, out=np.full_like(total, np.nan), where=total > 0)
    return mean, variance, support


def statistics(sample):
    """Supported full means and uncompressed nominal windows for each host."""
    good = usable(sample.flux, sample.weight, sample.bits).all(axis=1)
    u, v = sample.weight[:, 0], sample.weight[:, 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        q = np.where(good, (sample.flux[:, 0] - sample.flux[:, 1]) ** 2 / (1 / u + 1 / v), 0.0)
    _, _, sides = side_statistics(sample)
    count = good.sum(axis=1)
    eligible = sides.all(axis=1) & (2 * count >= q.shape[1])
    full = np.where(eligible, q.sum(axis=1) / np.maximum(count, 1), np.nan)
    means = np.lib.stride_tricks.sliding_window_view(q, WIDTH, axis=1).mean(axis=-1)
    means = np.where((eligible & good.all(axis=1))[:, None], means, np.nan)
    return full, means


def line_measurement(sample, kernels, start, sign):
    """Weighted amplitude and significance at the frozen location.

    Continuum is independently fitted on each bracketing sideband. Its
    uncertainty contributes a rank-one covariance to the five residuals.
    """
    sl = slice(start, start + WIDTH)
    flux, w, bits = sample.flux[..., sl], sample.weight[..., sl], sample.bits[..., sl]
    c, cv, side_ok = side_statistics(sample)
    good = side_ok & usable(flux, w, bits).all(axis=2)
    k = kernels[None, :, sl]
    residual = flux - c[..., None]
    wi = np.where(good[..., None], w, 0.0)
    correction = np.divide(cv, 1 + cv * wi.sum(axis=-1), out=np.zeros_like(cv), where=good)
    kw = (wi * k).sum(axis=-1)
    info = (wi * k * k).sum(axis=-1) - correction * kw**2
    numerator = (wi * k * residual).sum(axis=-1) - correction * kw * (wi * residual).sum(axis=-1)
    info = np.where(good & (info > 0), info, np.nan)
    return sign[:, None] * numerator / np.sqrt(info), np.sqrt(info)


def wilson(hits, total):
    if not 0 <= hits <= total:
        raise ValueError("invalid Wilson count")
    if total == 0:
        return None
    p, z = hits / total, WILSON_Z
    half = z * sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    center, divisor = p + z * z / (2 * total), 1 + z * z / total
    return [max(0.0, (center - half) / divisor), min(1.0, (center + half) / divisor)]


def protection(a, b):
    if not np.isfinite([a, b]).all():
        return "unsupported"
    return "protected" if min(a, b) >= 5 else "unprotected"


def eligibility(n, recovered, false_retired, bypasses, ordinary):
    interval = wilson(false_retired, n)
    if not 0 <= recovered <= n or bypasses < 0:
        raise ValueError("invalid recovery count")
    return bool(ordinary and n >= 200 and 2 * recovered >= n and interval[1] <= 0.02 and bypasses == 0)


def expected_information(weights, side_weights, kernels, start):
    """Plan a strength from the frozen noise model without inspecting flux."""
    sl = slice(start, start + WIDTH)
    w = weights[..., sl]
    k = kernels[None, :, sl]
    cw = side_weights.sum(axis=-1)
    if not (np.isfinite(w).all() and np.isfinite(cw).all() and (w > 0).all() and (cw > 0).all()):
        raise ValueError("missing invented variance model")
    info = (w * k**2).sum(axis=-1) - ((w * k).sum(axis=-1) ** 2) / (cw + w.sum(axis=-1))
    if not (info > 0).all():
        raise ValueError("unsupported invented response")
    return np.sqrt(info)
