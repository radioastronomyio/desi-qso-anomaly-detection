#!/usr/bin/env python3
# Script Name  : boot.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Paired net-entry bootstrap statistics for the DESI QSO 05 v0.4 gate 5.6 audit.

The primary outcome is the paired net entry at cutoff 1435 for method B minus
method V3, where the net entry of a method is its real entry indicator minus
its sham entry indicator and an entry means a 1-based rank at or below the
cutoff; the secondary cutoff is 100.  Statistics are formed over the 18
family-by-strength cells on primary attempts with identical valid host pairs,
averaged equally across cells, alongside an all-attempt sensitivity point
estimate that scores missing placements as zero entries.  Uncertainty comes
from 2000 deterministic whole-file bootstrap draws: vectorized multinomial
chunks over files keep every outcome and method of a host together and feed
all cells and both cutoffs jointly.  Results are JSON-safe and raw draws are
never returned.
"""

import numpy as np
import pandas as pd

__all__ = ["interval", "summarize"]

N_DRAWS = 2000
MAX_CHUNK = 250
K_PRIMARY = 1435
K_SECONDARY = 100
N_CELLS = 18
VALID_DRAW_FLOOR = 1900
PAIRED_RANKS = ("V3", "B", "sham_V3", "sham_B")


def _entry(ranks, cutoff):
    r = np.asarray(ranks)
    return ((r > 0) & (r <= cutoff)).astype(np.float64)


def _net_entry(rows, cutoff):
    b = _entry(rows["B"].to_numpy(), cutoff) - _entry(rows["sham_B"].to_numpy(), cutoff)
    v = _entry(rows["V3"].to_numpy(), cutoff) - _entry(rows["sham_V3"].to_numpy(), cutoff)
    return b - v


def interval(draws):
    """Retain finite support so a degenerate interval can be checked independently."""
    a = np.asarray(draws, dtype=float).ravel()
    fin = a[np.isfinite(a)]
    n = len(fin)
    result = dict(
        valid=n,
        invalid=len(a) - n,
        interval=None,
        status="inconclusive",
        support=[float(fin.min()), float(fin.max())] if n else None,
    )
    if n >= VALID_DRAW_FLOOR:
        low, high = np.percentile(fin, [2.5, 97.5]).tolist()
        result.update(interval=[low, high], status="degenerate" if low == high else "complete")
    return result


def summarize(frame, seed):
    """Paired file draws. Cell counts and failure reasons live in paired.ledger."""
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("expected DataFrame")
    rows = frame.loc[frame.primary]
    empty = {
        str(k): dict(point=None, all_attempts=None, **interval(np.full(N_DRAWS, np.nan)))
        for k in (K_PRIMARY, K_SECONDARY)
    }
    if rows.empty or rows.family.nunique() != 6 or set(rows.level) != {0, 1, 2}:
        return empty
    if rows.file.isna().any() or rows.family.isna().any() or rows.groupby("host").file.nunique().gt(1).any():
        raise ValueError("invalid host/file grouping")
    keys = pd.MultiIndex.from_arrays([rows["family"].astype(str), rows["level"].astype(int)])
    uniq = keys.unique().sort_values()
    if len(uniq) != N_CELLS:
        return empty
    flat = np.asarray(uniq.get_indexer(keys), dtype=np.int64)
    file_codes, file_uniques = pd.factorize(rows["file"], sort=True)
    n_files = int(len(file_uniques))

    placed = np.ones((len(rows), len(PAIRED_RANKS)), dtype=bool)
    for j, col in enumerate(PAIRED_RANKS):
        placed[:, j] = rows[col].to_numpy() > 0
    valid = rows["reason"].astype(str).eq("ok").to_numpy() & placed.all(axis=1)

    d1 = _net_entry(rows, K_PRIMARY)
    d2 = _net_entry(rows, K_SECONDARY)
    idx = file_codes * N_CELLS + flat
    size = n_files * N_CELLS
    vidx = idx[valid]
    den = np.bincount(vidx, minlength=size).astype(np.float64).reshape(n_files, N_CELLS)
    num1 = np.bincount(vidx, weights=d1[valid], minlength=size).reshape(n_files, N_CELLS)
    num2 = np.bincount(vidx, weights=d2[valid], minlength=size).reshape(n_files, N_CELLS)
    den_all = np.bincount(idx, minlength=size).astype(np.float64).reshape(n_files, N_CELLS)

    # A missed placement cannot lose the sham's slot. Its net effect is zero.
    td, tda = den.sum(axis=0), den_all.sum(axis=0)
    if not td.all():
        return empty
    t1, t2 = num1.sum(axis=0), num2.sum(axis=0)
    rng = np.random.default_rng(seed)
    p = np.full(n_files, 1.0 / n_files)
    step = max(1, min(MAX_CHUNK, 4000000 // n_files))
    con1 = np.full(N_DRAWS, np.nan)
    con2 = np.full(N_DRAWS, np.nan)
    for start in range(0, N_DRAWS, step):
        stop = min(start + step, N_DRAWS)
        counts = rng.multinomial(n_files, p, size=stop - start).astype(np.float64)
        dboot = counts @ den
        ok = (dboot > 0).all(axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            m1 = counts @ num1 / dboot
            m2 = counts @ num2 / dboot
        m1[~ok] = np.nan
        m2[~ok] = np.nan
        con1[start:stop] = m1.mean(axis=1)
        con2[start:stop] = m2.mean(axis=1)
    return {
        str(k): dict(point=float((net / td).mean()), all_attempts=float((net / tda).mean()), **interval(draws))
        for k, net, draws in [(K_PRIMARY, t1, con1), (K_SECONDARY, t2, con2)]
    }
