#!/usr/bin/env python3
# Script Name  : local_verify.py
# Description  : Independent synthetic N4 and C1 calibration readback
# Repository   : desi-qso-anomaly-detection
# Author       : Sol (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Invoked by dqad_qualification.local_study.
"""Reconstruct significance, scan evidence, dispositions and cell gates."""

import json
from bisect import bisect_left, bisect_right
from collections import Counter
from hashlib import sha256
from math import floor, sqrt

import numpy as np

LOW = (0.95, 0.9875, 0.9875, 0.9875, 0.9875)
HIGH = (0.99, 0.9975, 0.9975, 0.9975, 0.9975)


def _check(condition, reason):
    if not condition:
        raise ValueError(reason)


def _side_data(sample):
    keep = (sample.side_bits == 0) & (sample.side_weight > 0)
    keep &= np.isfinite(sample.side_flux) & np.isfinite(sample.side_weight)
    weights = np.where(keep, sample.side_weight, 0.0)
    totals = weights.sum(axis=-1)
    means = np.divide(
        np.sum(weights * np.where(keep, sample.side_flux, 0.0), axis=-1),
        totals,
        out=np.full_like(totals, np.nan),
        where=totals > 0,
    )
    return totals, means, (keep.sum(axis=-1) >= (keep.shape[-1] + 1) // 2) & (means > 0)


def _spectral_statistics(sample):
    keep = (sample.bits == 0) & np.isfinite(sample.flux) & np.isfinite(sample.weight) & (sample.weight > 0)
    valid = keep[:, 0] & keep[:, 1]
    u, v = np.where(valid[:, None, :], sample.weight, 0.0).transpose(1, 0, 2)
    a, b = np.where(valid[:, None, :], sample.flux, 0.0).transpose(1, 0, 2)
    q = np.divide(u * v * (a - b) ** 2, u + v, out=np.zeros_like(a), where=valid)
    totals, continuum, sides = _side_data(sample)
    half = (q.shape[1] + 1) // 2
    ok = (valid.sum(axis=1) >= half) & sides.all(axis=1)
    full = np.divide(q.sum(axis=1), valid.sum(axis=1), out=np.full(len(q), np.nan), where=ok)
    scans = np.column_stack([np.sum(q[:, i : i + 5], axis=1) / 5 for i in range(q.shape[1] - 4)])
    scans[~(valid.all(axis=1) & ok)] = np.nan
    with np.errstate(divide="ignore", invalid="ignore"):
        step = abs(continuum[:, 0] - continuum[:, 1]) / np.sqrt((1 / totals).sum(axis=1))
    return np.column_stack((full, scans.max(axis=1), np.maximum(full, step))), scans


def _linear_cut(xs):
    xs = sorted(float(x) for x in xs if np.isfinite(x))
    if len(xs) < 1000:
        return [len(xs), None]
    position = 0.99 * (len(xs) - 1)
    low = floor(position)
    cut = xs[low] + (position - low) * (xs[low + 1] - xs[low])
    return [len(xs), cut]


def _gls(sample, kernels, start, sign):
    totals, means, side_ok = _side_data(sample)
    sl = slice(start, start + 5)
    result = np.full((len(sign), 2), np.nan)
    norm = result.copy()
    for i in range(len(sign)):
        for a in range(2):
            f, w, bits = sample.flux[i, a, sl], sample.weight[i, a, sl], sample.bits[i, a, sl]
            if not (
                side_ok[i, a] and np.isfinite(f).all() and np.isfinite(w).all() and (w > 0).all() and (bits == 0).all()
            ):
                continue
            cov = np.diag(1 / w) + 1 / totals[i, a]
            line = kernels[a, sl]
            coeff = np.linalg.solve(cov, line)
            norm[i, a] = sqrt(line @ coeff)
            result[i, a] = sign[i] * (coeff @ (f - means[i, a])) / norm[i, a]
    return result, norm


def _diagnostic(reference, measured):
    by_channel = [sorted(x for x in channel if np.isfinite(x)) for channel in reference.T]
    out = np.full(measured.shape, np.nan)
    for index, target in enumerate(measured):
        for j, (value, refs) in enumerate(zip(target, by_channel, strict=True)):
            if np.isfinite(value) and len(refs) >= 1000:
                out[index, j] = (bisect_left(refs, value) + bisect_right(refs, value)) / (2 * len(refs))
    return out, [len(r) for r in by_channel]


def _condition(n, r, x, bad, ordinary):
    z = 1.959963984540054
    if n < 200 or bad or not ordinary or 2 * r < n:
        return False
    upper = (x + z * z / 2 + z * sqrt(x * (1 - x / n) + z * z / 4)) / (n + z * z)
    return upper <= 0.02


def check_fit(dev, raw, cuts):
    observed, _ = _spectral_statistics(dev)
    # Independent rearrangements may differ in the last bit. They must give
    # identical supports and classifications. The packet digest binds exact bits.
    np.testing.assert_allclose(observed, raw, rtol=3e-15, atol=3e-15)
    independent = [_linear_cut(channel) for channel in observed.T]
    for (n, cut), (other_n, other_cut) in zip(cuts, independent, strict=True):
        _check(n == other_n and (cut is None) == (other_cut is None), "local threshold support mismatch")
        if cut is not None:
            np.testing.assert_allclose(cut, other_cut, rtol=3e-15, atol=3e-15)

    return independent


def check_readback(cuts, references, packet, inputs, kernels, start, sign):
    genuine_sn, genuine_info = _gls(inputs[1][0], kernels, start, sign)
    # The verifier decodes the genuine role and classifies C1-b independently
    # before it consults any scorer outcome or any reported line significance.
    protection = [
        "unsupported" if not np.isfinite(s).all() else ("protected" if (s >= 5).all() else "unprotected")
        for s in genuine_sn
    ]
    for copy_index, ((sample, targets, pcts, counts), (outcomes, stats, sn)) in enumerate(
        zip(inputs, packet, strict=True)
    ):
        source, windows = _spectral_statistics(sample)
        measured, info = (genuine_sn, genuine_info) if copy_index == 1 else _gls(sample, kernels, start, sign)
        independent_pcts, independent_counts = _diagnostic(references, targets)
        np.testing.assert_allclose(source, stats, rtol=3e-15, atol=3e-15)
        np.testing.assert_allclose(measured, sn, rtol=1e-13, atol=1e-13)
        np.testing.assert_array_equal(independent_pcts, pcts)
        _check(list(counts.values()) == independent_counts, "masked reference support mismatch")
        full_cut, local_cut = cuts[0][1], cuts[1][1]
        for i, result in enumerate(outcomes):
            full = full_cut is not None and source[i, 0] > full_cut
            valid_scan = np.isfinite(windows[i]).all()
            peak = int(np.argmax(windows[i])) if valid_scan else None
            scan = local_cut is not None and valid_scan and max(windows[i]) > local_cut
            local = bool(scan and windows[i, start] > local_cut)
            significance = measured[i]
            supported = (
                full_cut is not None and local_cut is not None and valid_scan and np.isfinite(significance).all()
            )
            line = bool(supported and (significance >= 5).all())
            disagree = False
            if supported:
                amp1, amp2 = significance / info[i]
                sigma1, sigma2 = 1 / info[i]
                disagree = max(significance) >= 5 and abs(amp1 - amp2) >= 5 * sqrt(sigma1**2 + sigma2**2)
            positive = bool(full and local and disagree)
            percentile = independent_pcts[i]
            verdict = "indeterminate"
            if np.any(percentile >= HIGH):
                verdict = "survives"
            elif positive and not line and np.all(percentile < LOW):
                verdict = "explained"
            expected = dict(
                supported=bool(supported),
                global_high=bool(full),
                scan_high=bool(scan),
                localized=local,
                peak=peak,
                independent=bool(disagree),
                conflict=line,
                positive=positive,
                verdict=verdict,
            )
            _check(expected == result, "local explanation readback disagreement")
    return protection


def _hash(record):
    return sha256(json.dumps(record, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()).hexdigest()


def verify_calibration(seal, expected_sha256=None):
    """Check the complete evidence packet and reconstruct every cell decision."""
    digest = _hash({k: v for k, v in seal.items() if k != "sha256"})
    _check(digest == seal["sha256"] and expected_sha256 in (None, digest), "local calibration seal mismatch")
    _check(seal["real_route_available"] is False and seal["reader_calls"] == 0, "invalid calibration boundary")
    _check(seal["recipe_sha256"] == _hash(seal["recipes"]), "native response recipe mismatch")
    expected_keys = {(j, k, b) for j in range(2) for k in range(5) for b in range(12)}
    cuts = {(x["joint"], x["fold"], x["bin"]): x for x in seal["limits"]}
    _check(set(cuts) == expected_keys and len(seal["limits"]) == len(cuts), "invalid own-SNR calibration membership")
    rows = seal["matches"]
    ids = {(r["joint"], r["uid"]) for r in rows}
    _check(len(ids) == len(rows) == 6000, "invalid matched triplet membership")
    _check(
        all((r["joint"], r["fold"], r["bin"]) in cuts and r["third"] == r["bin"] // 4 for r in rows),
        "validation own-SNR mapping changed",
    )
    for (j, k, b), entry in cuts.items():
        _check(entry["development_fold"] == (k + 1) % 5 and entry["third"] == b // 4, "local screen rotation mismatch")
        group = [r for r in rows if (r["joint"], r["fold"], r["bin"]) == (j, k, b)]
        uids = [f"fiction:{k}:{50 * (b + 12 * k) + i}" for i in range(50)]
        _check([r["uid"] for r in group] == uids and entry["validation_ids"] == _hash(uids), "switched validation UID")
    _check(
        seal["cut_commitment"]
        == _hash([{k: v for k, v in entry.items() if k != "validation_ids"} for entry in seal["limits"]]),
        "stale cut commitment",
    )
    _check(len(seal["cells"]) == 6, "missing joint/third decisions")
    for key, cell in zip(((j, t) for j in range(2) for t in range(3)), seal["cells"], strict=True):
        _check(key == (cell["joint"], cell["third"]), "local cell identity mismatch")
        group = [r for r in rows if (r["joint"], r["third"]) == key]
        weights = Counter(
            "weak" if 2 <= r["strength"] < 5 else "strong" if 6 <= r["strength"] < 8 else "invalid" for r in group
        )
        _check(weights == {"weak": 750, "strong": 250}, "C1-b strength inventory mismatch")
        by_support = Counter()
        recovery = failures = bypassed = ordinary_clean = ordinary_plant = ordinary_recovered = 0
        for row in group:
            a, b = row["genuine_significances"]
            measured = (
                "unsupported" if a is None or b is None else ("protected" if a >= 5 and b >= 5 else "unprotected")
            )
            _check(measured == row["protection"], "measured protection mismatch")
            clean, plant = row["ordinary_flags"]
            ordinary_clean += clean is not None
            ordinary_plant += plant is not None
            ordinary_recovered += plant is True
            outs = row["outcomes"]
            supported = all(v["supported"] for v in outs.values())
            by_support[measured if supported else "unsupported"] += 1
            if supported:
                _check(measured != "unsupported", "undefined genuine measurement accepted")
                if measured == "protected":
                    bypassed += outs["genuine"]["verdict"] == "explained"
                else:
                    artifact = outs["artifact"]
                    recovery += (
                        artifact["positive"] and not artifact["conflict"] and artifact["verdict"] != "indeterminate"
                    )
                    failures += outs["genuine"]["verdict"] == "explained"
        n = by_support["unprotected"]
        ordinary = min(ordinary_clean, ordinary_plant) >= 200 and 2 * ordinary_recovered >= ordinary_plant
        _check(
            (cell["unprotected"], cell["protected"], cell["unsupported"])
            == (n, by_support["protected"], by_support["unsupported"]),
            "mismatched paired support",
        )
        _check(
            cell["artifact_recovery"]["hits"] == recovery
            and cell["false_retirement"]["hits"] == failures
            and cell["bypasses"] == bypassed,
            "mismatched local counters",
        )
        _check(cell["enabled"] == _condition(n, recovery, failures, bypassed, ordinary), "C1 decision mismatch")
    return digest
