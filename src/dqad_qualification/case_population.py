#!/usr/bin/env python3
# Script Name  : case_population.py
# Description  : Invented DESI QSO 07 scoring populations and committed inputs
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Imported by the offline qualification runner.
"""Construct a continuum with exactly controlled residual and CDF channels."""

from hashlib import sha256

import numpy as np

from dqad_audit import full_fit
from dqad_audit.experiment import Baseline
from dqad_audit.vetting import projection, signals
from dqad_audit.vetting.preparation import schedule
from dqad_audit.vetting.preparation.fixtures import check

METHODS = ("V0", "V3", "B")
CUTS = (100, 1435)
N_BACKGROUND = 1600
N_HOST = 224
N_INVALID_HOST = 11
N2_INDEX_DIGEST = "65fa7e4474ff9baf3f5b89a5892a6628613e2ba383c342dba6e9243c36da8eee"
FILES = [f"invented-file-{i}" for i in range(4)]
FAMILIES = signals.FAMILIES[:6]
CDF_FIELDS = tuple(q + c for c in "VTEDR" for q in "un")
KEY_FIELDS = ("V0", "Z", *CDF_FIELDS)
EXPECTED_BANDS = (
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
)
EXTRA_FOOTPRINTS = ((2214, 2286), (2358, 2442))
T_PIXEL = 10  # 1482 A, in the first T band and in the model's fitted subspace.
DESIGN_PIXELS = (T_PIXEL, 200, 201, 202, 203, 204, 205, 206)
RESIDUAL = 270  # 2522 A, orthogonal to the design and outside all exclusions.
LOW = 1 / 64
UP = 5 / 8


def amplitude(i):
    """Strictly descending dyadic amplitudes at one-based background positions."""
    return (8192 - 2 * np.asarray(i)) / 16384


def between(i):
    return (8193 - 2 * np.asarray(i)) / 16384


def limits(windows):
    return np.logical_or.reduce([(signals.EDGES[:-1] < hi) & (signals.EDGES[1:] > lo) for lo, hi in windows])


def discovery(namespace, n_host):
    n = N_BACKGROUND + n_host
    uids = np.asarray([f"{namespace}-{i:04}" for i in range(n)])
    recipes = np.column_stack((np.full(n, LOW), np.zeros(n), np.full(n, RESIDUAL)))
    recipes[:N_BACKGROUND, 0] = amplitude(np.arange(1, N_BACKGROUND + 1))
    # Choose identities from a fixed two-UID set by the frozen digest rule.
    # This creates the known first position of the exact B tie at 95.
    if namespace == "n1":
        pair = [94, N_BACKGROUND + 10]
        before, after = sorted(uids[pair], key=lambda uid: (sha256(uid.encode()).hexdigest(), uid))
        uids[pair] = [after, before]
        host = recipes[N_BACKGROUND:]
        host[0, 1], host[1, 1], host[11, 1] = 1, -1, -1
        host[11:15, 0] = between(np.asarray([1100, 1150, 1200, 1250]))
        host[18::4, 1], host[19::4, 1] = 1, -1
    elif namespace == "n2":
        recipes[N_BACKGROUND:, 0] += np.arange(n_host) / 16384
    return uids, recipes


def source():
    check(tuple(full_fit.BANDS) == EXPECTED_BANDS, "N1 protected band drift")
    check(np.array_equal(limits(EXTRA_FOOTPRINTS), signals.PRIOR), "N1 footprint exclusion drift")
    n1_uid, n1_original = discovery("n1", N_HOST)
    n2_uid, n2_original = discovery("n2", N_INVALID_HOST)
    # Controls occupy two disjoint, independently frozen value ranges. The
    # deliberate central V gap makes V3 tie exactly while Z and V0 order it.
    v_ref = np.r_[np.arange(1024, 2048) / 2**25, np.arange(2048, 3072) / 2**20]
    t_ref = np.r_[np.full(1024, -1 / 64), np.full(1024, 1 / 64)]
    nil = np.zeros(2048)
    r_ref = np.r_[np.full(1024, 0.5), np.ones(1024)]
    refs = np.stack([v_ref, t_ref, nil, nil, r_ref])
    active = np.ones(530, dtype=bool)
    components = np.eye(530)[list(DESIGN_PIXELS)]
    ivar = np.ones((3, 530))
    ivar[1] = 0
    ivar[2, DESIGN_PIXELS[-1]] = 0
    overlap = (signals.WAVE >= 1888) & (signals.WAVE < 1932)
    compounds = n1_original[N_BACKGROUND:]
    n1_plant = np.broadcast_to(compounds, (18, *compounds.shape)).copy()
    n1_status = np.zeros((18, N_HOST), dtype="<i4")
    for cell, rows in enumerate(n1_plant):
        family, level = divmod(cell, 3)
        rows[18:, 0] = np.where((np.arange(18, N_HOST) + family + level) % (4 + level) == 0, UP, 1 / 4)
        rows[18:, 2] = RESIDUAL + family
        rows[-2:, 2] = (207, 240)  # 2270 A and 2402 A, both reserved footprints.
        # The first cell lacks enough outside hosts. Other cells have >200.
        if cell == 0:
            rows[-26:-2, 2] = 207
        rows[:3, 0] = (1 / 4, UP, UP)
        rows[4:7, 0] = between(np.arange(99, 102))
        rows[7:10, 0] = between(np.arange(1430, 1433))
        rows[10, 0] = amplitude(95)
        rows[11:13, 0] = LOW
        rows[14, 0] = LOW
        rows[15:18, 0] = between(np.arange(1431, 1434))
    n1_status[0, 20] = 1
    n2_audit_indices = np.arange(0, 259200, 100, dtype="<i4")
    check(sha256(n2_audit_indices.tobytes()).hexdigest() == N2_INDEX_DIGEST, "N2 committed indices")
    n2_plant = n2_original[-N_INVALID_HOST:].copy()
    n2_plant[:, 0] = UP
    n2_plant[1, 1] = -1
    # 259,200 logical attempts, with 2,592 frozen sample addresses. Only the
    # preassigned attempt at each of 0 and 100 receives a failing support mask.
    n2_mask_index = np.zeros(len(n2_audit_indices), dtype="<i4")
    n2_mask_index[:2] = (1, 2)
    n2_host = (n2_audit_indices % N_INVALID_HOST).astype("<i4")
    n2_recipe = n2_plant[n2_host].copy()
    draws = schedule.file_draws(schedule.Factory("7" * 64, schedule.test_keys("7" * 64)), FILES)
    return dict(
        n1_uid=n1_uid,
        n1_original=n1_original,
        n1_plant=n1_plant,
        n1_mask_index=n1_status,
        n2_uid=n2_uid,
        n2_original=n2_original,
        n2_plant=n2_recipe,
        n2_mask_index=n2_mask_index,
        n2_audit_indices=n2_audit_indices,
        n2_host=n2_host,
        files=np.asarray(FILES),
        bootstrap=draws,
        wave=signals.WAVE,
        bands=np.asarray(EXPECTED_BANDS),
        footprints=np.asarray(EXTRA_FOOTPRINTS),
        model_active=active,
        model_components=components,
        model_center=np.ones(530),
        model_singular=np.ones(8),
        model_fill=np.ones(530),
        refs=refs,
        ivar=ivar,
        overlap=overlap,
    )


def spectra(recipes, masks, arrays):
    a, tag, pixel = recipes.T
    flux = np.ones((len(a), 530))
    flux[np.arange(len(a)), pixel.astype(int)] += a
    flux[:, T_PIXEL] -= tag / 2
    ivar = arrays["ivar"][masks]
    return flux, ivar, np.broadcast_to(arrays["overlap"], flux.shape)


def score(recipes, masks, uids, arrays):
    """Project through the reviewed 04 interface, then annotate with exact ranks."""
    flux, ivar, overlap = spectra(recipes, masks, arrays)
    model = Baseline(
        *(arrays["model_" + name] for name in ("active", "center", "components", "fill", "singular")), 2048
    )
    measured, recon = projection.project(model, flux, ivar, overlap)
    seen = measured.ok.to_numpy()
    valid = measured.loc[seen].copy().assign(row_uid=np.asarray(uids)[seen], group=0)
    refs = {c + str(g): r for c, r in zip("VTEDR", arrays["refs"], strict=True) for g in range(3)}
    ranked = full_fit.annotate(valid, refs)
    reasons = np.where(seen, "ok", np.where((ivar > 0).sum(axis=1) < 424, "absent support", "invalid projection"))
    return ranked, reasons, {column: measured[column].to_numpy() for column in measured} | {"reconstruction": recon}
