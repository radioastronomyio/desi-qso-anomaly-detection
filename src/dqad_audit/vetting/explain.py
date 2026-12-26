#!/usr/bin/env python3
# Script Name  : explain.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Gate 5.3 masked comparison and explanation harness (Spec 04, lines 67-73).

The tested feature is masked before nuisance fitting, with the same rest-bin
exclusion for the target and every reference. A low degree positive continuum
is fitted independently per spectrum with one shared recipe, flux divided by
its own curve and inverse variance multiplied by the curve squared.
Normalization, coefficients and supported channels are recomputed under a
frozen model, SNR bin and reference membership; classify states unchanged, no
SNR recutting. An empty exclusion is the no-op that reproduces the original
diagnostic exactly, every percentile and every count.
"""

import hashlib

import numpy as np

from .d4screen import classify
from .projection import project

REST_BINS = 530
MIN_POSITIVE = 424
MIN_SUPPORT = 1000
CHANNELS = ("S", "T", "E", "D", "R")


def _digest(uids):
    return hashlib.sha256("\n".join(sorted(map(str, uids))).encode()).hexdigest()


def _usable(flux, ivar):
    good = np.isfinite(flux) & np.isfinite(ivar) & (ivar > 0)
    return bool(int(good.sum()) >= MIN_POSITIVE and np.median(flux[good]) > 0)


def _curve(flux, ivar, excluded, deg):
    use = np.isfinite(flux) & np.isfinite(ivar) & (ivar > 0)
    use[excluded] = False
    if int(use.sum()) < MIN_POSITIVE:
        return None
    basis = np.polynomial.polynomial.polyvander(np.arange(REST_BINS) / REST_BINS, deg)
    root = np.sqrt(ivar[use])
    try:
        coef = np.linalg.lstsq(basis[use] * root[:, None], flux[use] * root, rcond=None)[0]
    except np.linalg.LinAlgError:
        return None
    curve = basis @ coef
    return curve if np.all(np.isfinite(curve) & (curve > 0)) else None


def _strip(flux, ivar, excluded, deg):
    out_f, out_i = flux.copy(), ivar.copy()
    for row in range(flux.shape[0]):
        curve = _curve(flux[row], ivar[row], excluded, deg)
        if curve is None:
            out_i[row] = 0.0
            continue
        out_f[row] = flux[row] / curve
        out_i[row] = ivar[row] * curve**2
    out_i[:, excluded] = 0.0
    return out_f, out_i


def explain(
    model,
    flux,
    ivar,
    uids,
    snr_bin,
    feature_bins=(),
    positive_evidence=False,
    second_feature=False,
    conflict=False,
    overlap=None,
    deg=3,
):
    """Mask feature_bins, refit and classify one target (Spec 04 lines 67-73).

    Batch is (n, 530), target first, then >= 1000 frozen-bin references; uids
    aligns with rows; empty feature_bins is the no-op comparison. Returns verdict,
    percentiles, counts, complete, target_ok, localized, digests and reason.
    """
    flux, ivar, uids = (
        np.atleast_2d(np.asarray(flux, float)),
        np.atleast_2d(np.asarray(ivar, float)),
        list(map(str, uids)),
    )
    if flux.ndim != 2 or flux.shape[1] != REST_BINS or ivar.shape != flux.shape or len(uids) != flux.shape[0]:
        raise ValueError("batch must be (n, 530) with matching ivar and uids")
    report = {
        "verdict": "indeterminate",
        "reason": None,
        "complete": False,
        "target_ok": False,
        "localized": None,
        "percentiles": {c: None for c in CHANNELS},
        "counts": {c: 0 for c in CHANNELS},
        "digest_before": _digest(uids[1:]),
        "digest_after": None,
    }
    if flux.shape[0] < 1 + MIN_SUPPORT:
        report["reason"] = "empty reference set"
        return report
    if len(uids) != len(set(uids)) or not 0 <= snr_bin < 12:
        raise ValueError("duplicate id or invalid bin")
    if not _usable(flux[0], ivar[0]):
        report["reason"] = "target unusable before scoring"
        return report
    excluded = np.zeros(REST_BINS, bool)
    bins = np.asarray(feature_bins)
    if bins.dtype.kind == "b":
        if bins.shape != excluded.shape:
            raise ValueError("bad exclusion mask")
        excluded = bins.copy()
    elif bins.size:
        if bins.dtype.kind not in "iu" or np.any((bins < 0) | (bins >= REST_BINS)):
            raise ValueError("invalid indices")
        excluded[bins] = True
    target_curve = _curve(flux[0], ivar[0], excluded, deg) if excluded.any() else np.ones(REST_BINS)
    if target_curve is None or not np.all(np.isfinite(target_curve)) or not np.all(target_curve > 0):
        report["reason"] = "target continuum curve not finite positive"
        return report
    masked_f, masked_i = _strip(flux, ivar, excluded, deg) if excluded.any() else (flux, ivar)
    table, _ = project(model, masked_f, masked_i, overlap=overlap)
    if _digest(uids[1:]) != report["digest_before"] or len(table) != flux.shape[0]:
        report["reason"] = "calibration membership changed"
        return report
    report["digest_after"] = _digest(uids[1:])
    if not bool(table["ok"].iloc[0]):
        report["reason"] = "target projection unsupported"
        return report
    report["target_ok"] = True
    for ch in CHANNELS:
        col = "V0" if ch == "S" else ch
        refs = table[col].to_numpy()[1:]
        sup = np.asarray(table["supported_" + col]).astype(bool)[1:] & np.isfinite(refs)
        target = float(table[col].iloc[0])
        report["counts"][ch] = n_sup = int(sup.sum())
        if table["supported_" + col].iloc[0] and n_sup >= MIN_SUPPORT and np.isfinite(target):
            vals = refs[sup]
            report["percentiles"][ch] = (int((vals < target).sum()) + 0.5 * int((vals == target).sum())) / n_sup
    report["complete"] = all(v is not None for v in report["percentiles"].values())
    verdict = classify(
        (snr_bin, report["percentiles"], report["counts"]),
        bool(positive_evidence),
        report["complete"],
        bool(second_feature),
        bool(conflict),
    )
    if verdict == "explained" and not positive_evidence:
        verdict = "indeterminate"
        report["reason"] = "erasure alone cannot explain"
    report["verdict"] = verdict
    if verdict == "survives":
        report["localized"] = "second anomaly" if second_feature else "original feature"
    return report
