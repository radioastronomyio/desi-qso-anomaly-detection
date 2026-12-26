#!/usr/bin/env python3
# Script Name  : screens.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Gate 1 A1-A7 measurement primitives, synthetic-only DESI QSO 05 v0.4
audit (gate 5.4). Windows frozen
per Spec 04 L77-94; screening bands imply no line ID and a real line
crossing the overlap joint is the A1/A2 negative control. Primitives
report nominal versus usable pixels: pair windows fail closed below half
of the full nominal arm and expected finite gaps are reported, never
filled. Thresholds, K/Z screens and controls are integrator scope; A6
mask proximity and A7 correlation are descriptive only, never a veto."""

import numpy as np

A1_BAND, A2_BAND = (5760.0, 5800.0), (7520.0, 7620.0)  # L83 pair bands, vacuum A
SIDEBAND_AA, MIN_SIDE_FRACTION = 100.0, 0.5  # L83 side width, half support
SKY_BANDS = ((5570.0, 5585.0), (6295.0, 6308.0), (6358.0, 6372.0))  # L84
O2_BANDS = ((6860.0, 6950.0), (7580.0, 7700.0))  # L84
LOWCUT_AA, PEAK_PIX = 3800.0, 2  # L84 A5 cutoff, A6 proximity pixels


def _max_gap(nom, use):
    """Largest run of nominal pixels without usable support."""
    e = np.flatnonzero(np.diff(np.concatenate(([True], use[nom], [True])).astype(np.int8)))
    return int(np.max(e[1::2] - e[0::2])) if e.size else 0


def _short(nom, use):
    """Fail-closed report for a window below half of nominal support."""
    return {
        "status": "inadequate",
        "n_nominal": int(np.sum(nom)),
        "n_usable": int(np.sum(use)),
        "max_gap_px": _max_gap(nom, use),
    }


def pair_stats(arm_a, arm_b, band):
    """Spec 04 L83. Native grids before any stable merge. Each is (wave,flux,ivar)."""
    a, fa, wa = map(np.asarray, arm_a)
    b, fb, wb = map(np.asarray, arm_b)
    if any(len(np.unique(g)) != len(g) or not np.isfinite(g).all() or (np.diff(g) <= 0).any() for g in (a, b)):
        raise ValueError("expected unique increasing native grid per arm")
    mid = sum(band) / 2
    means = []
    for grid, f, w, lo in ((a, fa, wa, mid - SIDEBAND_AA), (b, fb, wb, mid)):
        nom = (grid >= lo) & (grid < lo + SIDEBAND_AA)
        good = nom & np.isfinite(f) & np.isfinite(w) & (w > 0)
        if not nom.any() or good.sum() < MIN_SIDE_FRACTION * nom.sum():
            return _short(nom, good)
        means.append((np.average(f[good], weights=w[good]), 1 / w[good].sum()))
    wave, ia, ib = np.intersect1d(a, b, return_indices=True)
    counts = [np.count_nonzero((g >= band[0]) & (g < band[1])) for g in (a, b)]
    nom = (wave >= band[0]) & (wave < band[1])
    good = (
        nom
        & (wa[ia] > 0)
        & (wb[ib] > 0)
        & np.isfinite(wa[ia])
        & np.isfinite(wb[ib])
        & np.isfinite(fa[ia])
        & np.isfinite(fb[ib])
    )
    result = _short(nom, good)
    result["arm_counts"] = counts
    if not nom.any() or good.sum() < MIN_SIDE_FRACTION * max(counts):
        return result
    u, v = ia[good], ib[good]
    chi = (fa[u] - fb[v]) ** 2 / (1 / wa[u] + 1 / wb[v])
    step = (means[1][0] - means[0][0]) / np.sqrt(means[1][1] + means[0][1])
    return dict(result, status="ok", chi2_stat=float(chi.mean()), step_stat=float(step))


def rest_mask(z, bands):
    """Rest bins intersect a proposed observed half-open interval."""
    lo = np.arange(1440, 3560, 4) * (1 + z)
    return np.logical_or.reduce([(lo < b) & (lo + 4 * (1 + z) > a) for a, b in bands])


def share_stats(lam, resid, iv):
    """A3/A4/A5 primitives (Spec 04 L84): weighted residual power share,
    band sum over total supported sum; a3_stat is the max share over
    SKY_BANDS, a4_stat over O2_BANDS, a5_stat below LOWCUT_AA."""
    lam, resid = np.asarray(lam, float), np.asarray(resid, float)
    ok = np.isfinite(resid) & (iv > 0) & np.isfinite(iv)
    p = np.where(ok, iv * resid * resid, 0.0)
    tot = float(np.sum(p))

    def share(lo, hi):
        region = (lam >= lo) & (lam < hi)
        if tot <= 0 or not region.any() or 2 * (ok & region).sum() < region.sum():
            return np.nan
        return float(p[region].sum() / tot)

    return [share(*b) for b in SKY_BANDS], [share(*b) for b in O2_BANDS], share(0.0, LOWCUT_AA)


def mask_proximity(lam, mask_bits, iv, peak_lam):
    """A6 primitive (Spec 04 L84), separate and descriptive: positive mask
    bits or zero weight within PEAK_PIX native pixels of each peak; never a veto."""
    lam = np.asarray(lam, float)
    if np.any(np.diff(lam) <= 0):
        raise ValueError("expected a native unsplit arm")
    flags = []
    for pk in np.atleast_1d(peak_lam):
        near = np.abs(np.arange(len(lam)) - np.argmin(abs(lam - pk))) <= PEAK_PIX
        flags.append(bool(np.any(np.asarray(mask_bits)[near] > 0) or np.any(np.asarray(iv)[near] == 0)))
    return {"screen": "descriptive", "peak_proximity": flags, "can_veto": False}


def loo_correlation(uid, file_id, resid, peers):
    """A7, Spec 04 L85. Exclude the object itself, even if a second copy exists."""
    scores = []
    for other, src, y in peers:
        if other == uid or src != file_id:
            continue
        good = np.isfinite(resid) & np.isfinite(y)
        if good.sum() < 3 or np.ptp(resid[good]) == 0 or np.ptp(y[good]) == 0:
            continue
        scores.append(np.corrcoef(resid[good], y[good])[0, 1])
    return dict(max_correlation=float(max(scores, default=np.nan)), n=len(scores), can_veto=False)
