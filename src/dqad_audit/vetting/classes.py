#!/usr/bin/env python3
# Script Name  : classes.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Synthetic class metrics (Spec 04 lines 86-94), rest vacuum Angstrom unless noted."""

import numpy as np

C = 299792.458
BLUE_LINES = (1549.0, 1857.0, 2800.0)
EW_LINES = (1549.0, 1909.0, 2800.0)
K4_LINES = (2796.0, 2803.0, 2586.0, 2600.0)
RANGE = (3000.0, 21000.0)
SLOPE_BOUNDS = (-5.0, 5.0)
Z_SEARCH = (0.05, 6.8)


def trough(edges, ratio, weight, center):
    """K1/K2. Integrate contiguous pixel widths clipped to the velocity interval.

    Inputs are the original-weight continuum ratio and its propagated weights.
    Separately preserve lack of coverage and positive partial segments.
    """
    if center not in BLUE_LINES or len(edges) != len(ratio) + 1 or np.any(np.diff(edges) <= 0):
        raise ValueError("expected increasing wavelength edges around a blue line")
    v = C * (1 - np.asarray(edges) / center)
    lengths = np.maximum(0, np.minimum(v[:-1], RANGE[1]) - np.maximum(v[1:], RANGE[0]))
    in_band = lengths > 0
    good = in_band & np.isfinite(ratio) & np.isfinite(weight) & (weight > 0)
    full = bool(v[0] >= RANGE[1] - 1e-8 and v[-1] <= RANGE[0] + 1e-8 and np.all(good[in_band]))
    low = good & (ratio < 0.9)
    cuts = np.flatnonzero(np.diff(np.r_[False, low, False]))
    for a, b in cuts.reshape(-1, 2):
        # These windows use the weighted mean deficit and its standard error.
        sig = np.sum((1 - ratio[a:b]) * weight[a:b]) / np.sqrt(np.sum(weight[a:b]))
        if lengths[a:b].sum() >= 2000 - 1e-8 and sig >= 5:
            return "positive" if full else "partial positive"
    return "negative" if full else "unknown"


def power_law(wave, flux, ivar, template, exclude):
    """K3. Fit log(flux/template) against log(wave/2500), no tested pixels."""
    keep = (~exclude) & (ivar > 0) & (flux > 0) & (template > 0) & np.isfinite(wave + flux + ivar + template)
    if keep.sum() < max(3, np.count_nonzero(~exclude) / 2):
        return None, np.nan
    design = np.column_stack([np.ones(keep.sum()), np.log(wave[keep] / 2500)])
    weight = np.sqrt(ivar[keep]) * flux[keep]
    beta, _, rank, _ = np.linalg.lstsq(
        design * weight[:, None], np.log(flux[keep] / template[keep]) * weight, rcond=None
    )
    if rank != 2 or not SLOPE_BOUNDS[0] <= beta[1] <= SLOPE_BOUNDS[1]:
        return None, np.nan
    return template * np.exp(beta[0]) * (wave / 2500) ** beta[1], beta[1]


def lower_z(wave, x, w, trial, source_z, resolution):
    """K4. Native observed pixels. Search a supplied lower-z hypothesis.

    Resolution is the local instrumental width in observed Angstrom. Equal
    minima resolve toward shorter wavelength on the increasing input grid.
    """
    if not 0 <= trial < source_z or resolution <= 0 or np.any(np.diff(wave) <= 0):
        return "unknown"
    hits = []
    for center in K4_LINES:
        ix = np.flatnonzero((np.abs(wave - center * (1 + trial)) <= resolution) & (w > 0) & np.isfinite(x + w))
        if not len(ix):
            hits.append(None)
            continue
        j = ix[np.argmin(x[ix])]
        supported = 0 < j < len(wave) - 1 and w[j - 1] > 0 and w[j + 1] > 0
        dip = supported and x[j] < x[j - 1] and x[j] < x[j + 1] and (1 - x[j]) * np.sqrt(w[j]) >= 3
        hits.append(int(j) if dip else -1 if supported else None)
    if None in hits[:2]:
        return "unknown"
    if min(hits[:2]) < 0:
        return "negative"
    if hits[0] == hits[1] or abs(wave[hits[0]] - wave[hits[1]]) < resolution:
        return "unknown"
    return "positive" if any(t is not None and t >= 0 for t in hits[2:]) else "unknown"


def k_metrics(wave, flux, ivar, ordinary_median):
    """K3, K5 and K6. Exclude all test regions together and use half-open bands."""
    limits = [(v - 24, v + 24) for v in EW_LINES] + [(2250.0, 2650.0)]
    regions = np.array([(lo <= wave) & (wave < hi) for lo, hi in limits])
    exclusions = regions.any(axis=0)
    for line in BLUE_LINES:
        velocities = C * (1 - wave / line)
        exclusions |= (velocities >= RANGE[0]) & (velocities <= RANGE[1])
    curve, slope = power_law(wave, flux, ivar, ordinary_median, exclusions)
    values = np.full(4, np.nan)
    if curve is not None:
        for j, band in enumerate(regions):
            use = band & (ivar > 0) & np.isfinite(flux + ivar + curve) & (curve > 0)
            if use.any() and 2 * use.sum() >= band.sum():
                values[j] = np.mean(flux[use] / curve[use] - 1) * (limits[j][1] - limits[j][0])
    return slope, values[:3], values[3]


def redshift(template=None):
    """No independently validated template digest or trials grid is frozen.

    Never trust a caller's assertion of validation. Both tests are deferred.
    """
    return {"Z1": "unknown", "Z2": "unknown", "D4": False}
