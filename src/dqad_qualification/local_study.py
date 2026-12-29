#!/usr/bin/env python3
# Script Name  : local_study.py
# Description  : Invented DESI N4 and C1 calibration and blind readback
# Repository   : desi-qso-anomaly-detection
# Author       : Sol (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Call exercise() under the frozen synthetic harness.
"""Five rotations, 12 own-SNR bins, and all six joint/third decisions."""

from bisect import bisect_right
from hashlib import sha256

import numpy as np
from scipy.special import ndtri

from dqad_audit.spectral_loader import validate_audit_contract
from dqad_audit.vetting.d4screen import CHANNELS, SURVIVE, classify
from dqad_audit.vetting.explain import _strip
from dqad_audit.vetting.preparation.fixtures import basis, encode
from dqad_audit.vetting.preparation.measure import WAVE_N
from dqad_audit.vetting.projection import project
from dqad_audit.vetting.signals import EDGES, WAVE
from dqad_audit.vetting.thresholds import summarize_pairs

from .claim import BINDINGS, PurposeStream, _material
from .local_native import (
    MODEL_VERSION,
    PLACEMENTS,
    RESPONSES,
    SIDE_N,
    WIDTH,
    Native,
    eligibility,
    expected_information,
    geometry,
    line_measurement,
    side_statistics,
    statistics,
    usable,
    wilson,
)
from .local_verify import check_fit, check_readback, verify_calibration

N_REFERENCE = 1004
# 5 × (4 × 50 per third) = exactly 1,000 distinct validation hosts per third.
N_VALIDATION = 50
RECIPE = {
    "fixture_tape": "07 PurposeStream / invented-local-N4",
    "rotation_count": 5,
    "bins": 12,
    "reference_per_bin": N_REFERENCE,
    "validation_per_bin": N_VALIDATION,
    "z": 1.5,
    "rest_continuum_degree": 3,
    "native_continuum": "independent weighted constant on each adjacent 100 Angstrom side",
    "native_units": "vacuum Angstrom and synthetic flux density",
    "width_pairs": WIDTH,
    "placements": list(PLACEMENTS),
    "response": MODEL_VERSION,
    "response_masses": [list(response) for response in RESPONSES],
    "response_width": 0.8,
    "native_mask": "preserve bits; any nonzero bit excludes",
    "strength": [[2, 5], [6, 8]],
    "strength_split": "exact 3:1 per joint by separate purpose ordering over each original third",
    "sign": "fair separate purpose-separated stream",
    "quantile": "linear .99; strict exceedance",
    "one_arm": "left or right from separate stream; target 18 sigma weak route 0.5 sigma",
    "location": "frozen five nominal pairs; mislocalized artifact offset eleven pairs",
    "independent": "sign-aligned arm >=5 sigma and amplitude disagreement >=5 sigma",
    "contradiction": "both sign-aligned arms >=5 sigma",
    "diagnostic": "04 frozen bin, same excluded rest bins, independent cubic continuum",
    "fixture_perturbations": {
        "gap_every": 37,
        "side_loss_every": 113,
        "mislocalization_every": 41,
        "second_feature_every": 43,
        "disabled_bin": [0, 2, 5],
        "weak_cell": [1, 2],
    },
}
COLS = ("V0", "T", "E", "D", "R")
COPIES = ("clean", "genuine", "artifact")


def _sha(obj):
    return sha256(encode(obj)).hexdigest()


def _tape():
    claim = {"alias": "invented-local-N4", **{field: _sha(["invented-local-N4", field, RECIPE]) for field in BINDINGS}}
    return PurposeStream(claim, _material(claim))


def _words(tape, purpose, context, shape):
    label = ":".join(str(part) for part in context)
    count = int(np.prod(shape))
    return tape.take_array(purpose, label, ["invented-local-N4", *context, list(shape)], count).reshape(shape)


def _uniform(tape, purpose, context, shape):
    return ((_words(tape, purpose, context, shape) >> 12).astype(float) + 0.5) / 2**52


def _native(tape, joint, k, b, role, n, width):
    # Ordered raw SNR strata. The two arm weights deliberately differ.
    base_snr = 16 + 1.4 * b
    side_snr = base_snr * np.array([1.0, 0.88])[None, :, None]
    w = np.broadcast_to(side_snr**2, (n, 2, width)).copy()
    sw = np.broadcast_to(side_snr**2, (n, 2, SIDE_N)).copy()
    f = 1.0 + ndtri(_uniform(tape, "controls", ("native-pairs", joint, k, b, role), w.shape)) / np.sqrt(w)
    sf = 1.0 + ndtri(_uniform(tape, "controls", ("native-sides", joint, k, b, role), sw.shape)) / np.sqrt(sw)
    bits, sbits = np.zeros(w.shape, np.int32), np.zeros(sw.shape, np.int32)
    if role == "reference" and (joint, k, b) == (0, 2, 5):
        bits[:5, 0, 0] = 16  # 999 complete scans, all 1,004 full means.
    if role == "validation":
        idx = np.arange(n) + N_VALIDATION * (b + 12 * k)
        bits[idx % 37 == 0, 0, 0] = 16
        sbits[idx % 113 == 0, 1, :65] = 32
    return Native(f, w, bits, sf, sw, sbits)


def _statistics_and_step(sample):
    full, windows = statistics(sample)
    c, cv, _ = side_statistics(sample)
    step = np.where(np.isfinite(full), abs(c[:, 0] - c[:, 1]) / np.sqrt(cv.sum(axis=1)), np.nan)
    return np.column_stack([full, windows.max(axis=1), np.maximum(full, step)]), windows


def _fit(stats):
    cuts = []
    for column in stats.T:
        supported = column[np.isfinite(column)]
        cuts.append(
            [
                int(supported.size),
                float(np.quantile(supported, 0.99, method="linear")) if supported.size >= 1000 else None,
            ]
        )
    return cuts


def _strengths(tape, joint):
    result = np.empty((5, 12, N_VALIDATION))
    for third in range(3):
        order = np.argsort(_words(tape, "plants", ("weak-line-stratum", joint, third), (1000,)), kind="stable")
        strength = np.empty(len(order))
        strength[order[:750]] = 2 + 3 * _uniform(tape, "plants", ("weak-line-strength", joint, third), (750,))
        strength[order[750:]] = 6 + 2 * _uniform(tape, "plants", ("strong-line-strength", joint, third), (250,))
        result[:, 4 * third : 4 * (third + 1), :] = strength.reshape(5, 4, N_VALIDATION)
    return result


def _rest_overlay(joint, edges):
    rest_edges = EDGES * (1 + RECIPE["z"])
    widths = np.diff(rest_edges)
    lengths = np.maximum(0, np.minimum(rest_edges[1:, None], edges[1:]) - np.maximum(rest_edges[:-1, None], edges[:-1]))
    full = np.isclose(lengths.sum(axis=1), widths, rtol=0, atol=1e-10)
    first = PLACEMENTS[joint]
    exc = lengths[:, first : first + WIDTH].sum(axis=1) > 0
    if not full[exc].all():
        raise ValueError("target feature has no full rest-bin coverage")
    return full, lengths[full] / widths[full, None], exc


def _rest_base(tape, n, joint, k, b, role):
    x = (WAVE - WAVE.mean()) / np.ptp(WAVE)
    snr = 55 + 5 * b
    context = (joint, k, b, role)
    slope = -0.12 + 0.24 * _uniform(tape, "controls", ("rest-slope", *context), (n, 1))
    ripple = 0.005 + 0.015 * _uniform(tape, "controls", ("rest-ripple", *context), (n, 1))
    flux = 1 + slope * x + ripple * np.sin(WAVE / 12)
    flux += ndtri(_uniform(tape, "controls", ("rest-noise", *context), flux.shape)) / snr
    ivar = np.full(flux.shape, float(snr**2))
    if role == "validation":
        idx = np.arange(n) + N_VALIDATION * (b + 12 * k)
        # A resolved second feature, present in every matched copy.
        flux[np.ix_(idx % 43 == 0, (WAVE > 2480) & (WAVE < 2530))] += 0.8
    return flux, ivar


def _rest(sample, base, overlay):
    flux, ivar = (array.copy() for array in base)
    full, coef, _ = overlay
    good = usable(sample.flux, sample.weight, sample.bits)
    wt = np.where(good, sample.weight, 0.0)
    total = wt.sum(axis=1)
    coadd = (np.where(good, sample.flux, 0.0) * wt).sum(axis=1) / np.maximum(total, 1e-300)
    flux[:, full] = coadd @ coef.T
    covered = (total > 0) @ coef.T
    variances = (np.divide(1.0, total, out=np.zeros_like(total), where=total > 0)) @ (coef**2).T
    ivar[:, full] = np.divide(
        1.0, variances, out=np.zeros_like(variances), where=(covered > 1 - 1e-10) & (variances > 0)
    )
    return flux, ivar, np.broadcast_to(full, flux.shape)


def _masked(sample, rest_base, overlay, model):
    f, w, overlap = _rest(sample, rest_base, overlay)
    masked_f, masked_w = _strip(f, w, overlay[2], deg=RECIPE["rest_continuum_degree"])
    data, _ = project(model, masked_f, masked_w, overlap)
    return np.column_stack([np.where(data[f"supported_{col}"], data[col], np.nan) for col in COLS])


def _percentiles(ref, targets):
    pcts = []
    counts = {}
    for j, label in enumerate(CHANNELS):
        x = np.sort(ref[np.isfinite(ref[:, j]), j])
        y = targets[:, j]
        counts[label] = len(x)
        if len(x) < 1000:
            pcts.append(np.full(len(y), np.nan))
        else:
            pcts.append(
                np.where(np.isfinite(y), (x.searchsorted(y) + x.searchsorted(y, side="right")) / (2 * len(x)), np.nan)
            )
    return np.column_stack(pcts), counts


def _verdict(full, windows, sn, information, cuts, b, pct, counts, start, second):
    a, g = (x[1] for x in cuts[:2])
    global_high = a is not None and np.isfinite(full) and full > a
    max_high = g is not None and np.isfinite(windows).all() and windows.max() > g
    local_high = max_high and windows[start] > g
    supported = a is not None and g is not None and np.isfinite(windows).all() and np.isfinite(sn).all()
    conflict = bool(supported and min(sn) >= 5)
    disagreement = (
        (abs(sn[0] / information[0] - sn[1] / information[1]) / np.sqrt((1 / information**2).sum()))
        if supported
        else 0.0
    )
    independent = bool(supported and max(sn) >= 5 and disagreement >= 5)
    positive = bool(global_high and local_high and independent)
    complete = all(value is not None for value in pct.values())
    verdict = classify((b, pct, counts), positive, complete, second, conflict)
    return {
        "supported": bool(supported),
        "global_high": bool(global_high),
        "scan_high": bool(max_high),
        "localized": bool(local_high),
        "peak": int(np.argmax(windows)) if np.isfinite(windows).all() else None,
        "independent": independent,
        "conflict": conflict,
        "positive": positive,
        "verdict": verdict,
    }


def _json_finite(values):
    return [float(x) if np.isfinite(x) else None for x in values]


def _reference_ids(k, b):
    return [f"reference:{(k + 1) % 5}:{b}:{i:04}" for i in range(N_REFERENCE)]


def _lower_bound(k, b):
    return 16.0 + 1.4 * b, _reference_ids(k, b)[0]


def _train(tape, joint, k, b, edges, centroid):
    dev = _native(tape, joint, k, b, "reference", N_REFERENCE, len(edges) - 1)
    ds, _ = _statistics_and_step(dev)
    cuts = _fit(ds)
    check_fit(dev, ds, cuts)
    model = basis(k, N_REFERENCE)
    overlay = _rest_overlay(joint, edges)
    grid = _rest_base(tape, N_REFERENCE, joint, k, b, "reference")
    references = _masked(dev, grid, overlay, model)
    actual = [r for r in _reference_ids(k, b)]
    limit = dict(
        joint=joint,
        fold=k,
        development_fold=(k + 1) % 5,
        bin=b,
        third=b // 4,
        lower_bound=list(_lower_bound(k, b)),
        cuts=cuts,
        reference_count=len(references),
        reference_ids=_sha(actual),
        development_files=(len(actual) + 7) // 8,
        statistics_sha256=sha256(ds.tobytes()).hexdigest(),
        masked_reference_sha256=sha256(references.tobytes()).hexdigest(),
        centroid=float(centroid),
    )
    return limit, references


def _validate_bin(tape, entry, ref, strengths, edges, kernels):
    joint, k, b = (entry[key] for key in ("joint", "fold", "bin"))
    start = PLACEMENTS[joint]
    cuts = entry["cuts"]
    overlay = _rest_overlay(joint, edges)
    model = basis(k, N_REFERENCE)
    absolute = np.arange(N_VALIDATION) + N_VALIDATION * (b + 12 * k)
    sign = np.where(_words(tape, "plants", ("physical-line-sign", joint, k, b), (N_VALIDATION,)) & 1, 1.0, -1.0)
    arm = _words(tape, "plants", ("artifact-arm", joint, k, b), (N_VALIDATION,)) & 1
    base = _native(tape, joint, k, b, "validation", N_VALIDATION, len(edges) - 1)
    rest_base = _rest_base(tape, N_VALIDATION, joint, k, b, "validation")
    recipe_information = expected_information(base.weight, base.side_weight, kernels, start)
    intrinsic = strengths / recipe_information.min(axis=1)
    genuine = base.with_flux(base.flux + sign[:, None, None] * intrinsic[:, None, None] * kernels)
    amplitude = 0.5 if (joint, b // 4) == (1, 2) else 18.0
    artifact_flux = base.flux.copy()
    for i, a in enumerate(arm):
        template = np.roll(kernels[a], 11) if absolute[i] % 41 == 0 else kernels[a]
        artifact_flux[i, a] += sign[i] * amplitude / recipe_information[i, a] * template
    artifact = base.with_flux(artifact_flux)
    broad_flux = base.flux.copy()
    broad_flux[:, 0] += 0.4
    broad, _ = _statistics_and_step(base.with_flux(broad_flux))
    ordinary_cut = cuts[2][1]
    _, exc_weights, _ = overlay
    if not np.isfinite(exc_weights).all():
        raise ValueError("nonfinite native-to-rest mapping")

    # Scoring sees the packet order, with its roles sealed separately.
    order = np.argsort(_words(tape, "geometry", ("blind-copy-order", joint, k, b), (len(COPIES),)), kind="stable")
    blind_packet = [(base, genuine, artifact)[i] for i in order]
    packet, independent_inputs = [], []
    for copy in blind_packet:
        st, windows = _statistics_and_step(copy)
        sn, info = line_measurement(copy, kernels, start, sign)
        targets = _masked(copy, rest_base, overlay, model)
        pcts, counts = _percentiles(ref, targets)
        # The independent copy-blind scoring kernel derives second-feature
        # support from retained spectral measurements, never injected labels.
        second = np.any(pcts >= [SURVIVE[name] for name in CHANNELS], axis=1)
        outcomes = []
        for j, pct in enumerate(pcts):
            values = dict(zip(CHANNELS, _json_finite(pct), strict=True))
            outcomes.append(_verdict(st[j, 0], windows[j], sn[j], info[j], cuts, b, values, counts, start, second[j]))
        packet.append((outcomes, st, sn))
        independent_inputs.append((copy, targets, pcts, counts))
    inverse = np.argsort(order)
    packet = [packet[i] for i in inverse]
    independent_inputs = [independent_inputs[i] for i in inverse]
    protection_classes = check_readback(cuts, ref, packet, independent_inputs, kernels, start, sign)
    limits = [_lower_bound(k, own) for own in range(12)]
    rows = []
    for i, number in enumerate(absolute):
        labels = {name: packet[j][0][i] for j, name in enumerate(COPIES)}
        uid = f"fiction:{k}:{number}"
        raw_snr = 16 + 1.4 * b + 0.1
        if max(0, bisect_right(limits, (raw_snr, uid)) - 1) != b:
            raise ValueError("validation raw SNR landed outside its frozen bin")
        out = dict(
            uid=uid,
            raw_snr=raw_snr,
            file=f"validation:{k}:{number // 8}",
            fold=k,
            bin=b,
            third=b // 4,
            sign=int(sign[i]),
            strength=float(strengths[i]),
            intrinsic=float(intrinsic[i]),
            protection=protection_classes[i],
            outcomes=labels,
            genuine_significances=_json_finite(packet[1][2][i]),
            ordinary_flags=[
                bool(x > ordinary_cut) if ordinary_cut is not None and np.isfinite(x) else None
                for x in (packet[0][1][i, 2], broad[i, 2])
            ],
        )
        rows.append(out)
    entry["validation_ids"] = _sha([row["uid"] for row in rows])
    return rows


def _rate(hits, total):
    return {"hits": hits, "total": total, "wilson95": wilson(hits, total)}


def _aggregate(joint, third, rows, limits):
    ordinary = summarize_pairs([r["ordinary_flags"] for r in rows])
    ordinary_ok = ordinary["supported_negatives"] == "negative"
    paired = [r for r in rows if all(c["supported"] for c in r["outcomes"].values())]
    unprotected = [r for r in paired if r["protection"] == "unprotected"]
    protected = [r for r in paired if r["protection"] == "protected"]
    if len(unprotected) + len(protected) != len(paired):
        raise ValueError("inconsistent common support")
    recover = sum(
        r["outcomes"]["artifact"]["positive"]
        and not r["outcomes"]["artifact"]["conflict"]
        and r["outcomes"]["artifact"]["verdict"] != "indeterminate"
        for r in unprotected
    )
    false_retired = sum(r["outcomes"]["genuine"]["verdict"] == "explained" for r in unprotected)
    bypasses = sum(r["outcomes"]["genuine"]["verdict"] == "explained" for r in protected)
    crossings = {
        name: sum(r["outcomes"]["clean"][name] for r in paired)
        for name in ("global_high", "scan_high", "localized", "positive")
    }
    crossings["joint"] = sum(
        r["outcomes"]["clean"]["global_high"] and r["outcomes"]["clean"]["localized"] for r in paired
    )
    return dict(
        joint=joint,
        third=third,
        attempted=len(rows),
        supported=len(paired),
        protected=len(protected),
        unprotected=len(unprotected),
        unsupported=len(rows) - len(paired),
        bypasses=bypasses,
        missing_significance=sum(r["protection"] == "unsupported" for r in rows),
        enabled=eligibility(len(unprotected), recover, false_retired, bypasses, ordinary_ok),
        disabled_bins=[[x["fold"], x["bin"]] for x in limits if any(c[1] is None for c in x["cuts"][:2])],
        artifact_recovery=_rate(recover, len(unprotected)),
        false_retirement=_rate(false_retired, len(unprotected)),
        earlier_genuine_flags=_rate(sum(r["outcomes"]["genuine"]["positive"] for r in unprotected), len(unprotected)),
        all_supported_false_retirement=_rate(false_retired + bypasses, len(paired)),
        clean_crossings={k: _rate(n, len(paired)) for k, n in crossings.items()},
        disposition={
            name: {
                result: sum(r["outcomes"][name]["verdict"] == result for r in paired)
                for result in ("explained", "survives", "indeterminate")
            }
            for name in COPIES
        },
        files_by_fold={str(k): len({r["file"] for r in paired if r["fold"] == k}) for k in range(5)},
        paired_by_fold_bin=[
            [k, b, sum(r["fold"] == k and r["bin"] == b for r in paired)]
            for k in range(5)
            for b in range(4 * third, 4 * third + 4)
        ],
        ordinary=ordinary,
    )


def exercise():
    """Return a sealed JSON evidence packet from the invented experiment."""
    prototype = np.ones_like(WAVE_N)
    validate_audit_contract(
        dict(wavelength=WAVE_N, flux=prototype, ivar=prototype, mask_array=np.zeros(len(WAVE_N), int))
    )
    tape = _tape()
    fitted, rows, cells = [], [], []
    shapes = [geometry(joint) for joint in range(2)]
    for joint, (edges, centroid, _) in enumerate(shapes):
        for k in range(5):
            for b in range(12):
                fitted.append(_train(tape, joint, k, b, edges, centroid))
    cut_commitment = _sha([entry for entry, _ in fitted])
    for joint, (edges, _, kernels) in enumerate(shapes):
        strength = _strengths(tape, joint)
        for entry, references in fitted:
            if entry["joint"] != joint:
                continue
            k, b = entry["fold"], entry["bin"]
            copies = _validate_bin(tape, entry, references, strength[k, b], edges, kernels)
            rows.extend(dict(joint=joint, **r) for r in copies)
    limits = [entry for entry, _ in fitted]
    if cut_commitment != _sha([{k: v for k, v in x.items() if k != "validation_ids"} for x in limits]):
        raise ValueError("cuts changed after validation opened")
    for joint in range(2):
        for third in range(3):
            cells.append(
                _aggregate(
                    joint,
                    third,
                    [r for r in rows if r["joint"] == joint and r["third"] == third],
                    [c for c in limits if c["joint"] == joint and c["third"] == third],
                )
            )
    payload = dict(
        scope="invented calibration only",
        real_route_available=False,
        reader_calls=0,
        recipes=RECIPE,
        recipe_sha256=_sha(RECIPE),
        cut_commitment=cut_commitment,
        tape_commitment=_sha(list(tape.records.values())),
        limits=limits,
        matches=rows,
        cells=cells,
    )
    sealed = dict(payload, sha256=_sha(payload))
    verify_calibration(sealed)
    return sealed
