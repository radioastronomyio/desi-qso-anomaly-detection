#!/usr/bin/env python3
# Script Name  : projection.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Spec 04 line 69. Reject deficient rows before scoring, mask weak channels separately.

Ranking uses the unmodified merged channel values on projectable rows.
A missing band makes its diagnostic unsupported but never erases another
channel's positive evidence. Failed projections stay indeterminate.
"""

import numpy as np
import pandas as pd

from ..experiment import normalize
from ..full_fit import BANDS, score

WAVE = np.arange(1442, 3560, 4)
BAND_SIZES = np.array([int(((WAVE >= lo) & (WAVE < hi)).sum()) for lo, hi in BANDS])
CHANNELS = ("V0", "T", "E", "D", "R")


def half_supported(count, total):
    """Gate 0 band rule: at least half of a window's bins are supported."""
    return 2 * np.asarray(count) >= total


def project(model, flux, ivar, overlap=None):
    """Score rows that clear Gate 0 through ``full_fit.score``, returning raw
    V0, T, E, D, R values, boolean ``ok``, per-channel ``supported_*`` flags
    and the reconstruction array. Failed rows are indeterminate and stay NaN.
    """
    flux, ivar = np.asarray(flux, float), np.asarray(ivar, float)
    overlap = np.zeros(flux.shape, dtype=bool) if overlap is None else np.asarray(overlap, bool)
    aligned = flux.ndim == 2 and flux.shape == ivar.shape == overlap.shape and flux.shape[1] == WAVE.size
    if not aligned or np.asarray(model.active).size != WAVE.size:
        raise ValueError("projection requires aligned (n, 530) flux, ivar, overlap and model")

    if model.components.shape[0] != 8:
        raise ValueError("expected eight components")
    ivar = np.where(np.isfinite(ivar), ivar, 0.0)
    norm = normalize(flux, ivar)
    counts = np.empty((len(flux), len(BANDS)), dtype=int)
    means = np.full((len(flux), len(BANDS)), np.nan)
    for j, (lo, hi) in enumerate(BANDS):
        use = (WAVE >= lo) & (WAVE < hi)
        valid = (ivar[:, use] > 0) & np.isfinite(flux[:, use])
        n = valid.sum(axis=1)
        counts[:, j] = n
        np.divide(np.where(valid, flux[:, use], 0.0).sum(axis=1), n, out=means[:, j], where=n > 0)

    rank_ok = np.zeros(len(flux), dtype=bool)
    for i in range(len(flux)):
        f, v = norm.flux[i, model.active], norm.ivar[i, model.active]
        good = (v > 0) & np.isfinite(v) & np.isfinite(f)
        if good.sum() > len(model.components):
            design = model.components[:, good].T * np.sqrt(v[good])[:, None]
            rank_ok[i] = np.linalg.lstsq(design, np.zeros(len(design)), rcond=None)[2] == len(model.components)

    band_ok = half_supported(counts, BAND_SIZES)
    means_ok = (means[:, 9] > 0) & (means[:, 10] > 0)
    supported = {
        "V0": norm.included & rank_ok,
        "T": band_ok[:, :3].all(axis=1),
        "E": band_ok[:, 3:6].all(axis=1),
        "D": band_ok[:, 6:9].all(axis=1),
        "R": band_ok[:, 9:11].all(axis=1) & means_ok,
    }
    ok = supported["V0"]
    for c in CHANNELS[1:]:
        supported[c] &= ok
    picked = np.flatnonzero(ok)
    values = {name: np.full(len(flux), np.nan) for name in CHANNELS}
    recon = np.full(flux.shape, np.nan)
    if picked.size:
        scored, reconstruction = score(model, flux[picked], ivar[picked], overlap[picked])
        recon[picked] = reconstruction
        for name in CHANNELS:
            values[name][picked] = scored[name]
    frame = pd.DataFrame({**values, "ok": ok, **{f"supported_{c}": supported[c] for c in CHANNELS}})
    return frame, recon
