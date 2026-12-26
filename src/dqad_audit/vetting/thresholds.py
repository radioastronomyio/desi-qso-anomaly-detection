#!/usr/bin/env python3
# Script Name  : thresholds.py
# Description  : DESI 05 synthetic screen calibration and validation evidence
# Repository   : desi-qso-anomaly-detection
# Author       : GPT (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : threshold_audit(build_corpus()) for internal toy evidence.
"""Measure control rates separately from the uncut own-SNR diagnostics."""

import json
from hashlib import sha256
from math import sqrt
from statistics import NormalDist

import numpy as np

from .d4screen import CHANNELS, MIN_SUPPORT, N_BINS, SURVIVE

# Spec 04 L83-94. The fixed-rule screens receive their measured decisions.
# Each K5 column is one named EW, not another trial of a common statistic.
FIXED = ("A6", "K1", "K2", "K4")
SCREENS = ("A1", "A2", "A3", "A4", "A5", "A6", "A7", "K1", "K2", "K3", "K4", "K5", "K6")
WIDTHS = {"A3": 3, "A4": 2, "K5": 3}
EW_LINES = (1549, 1909, 2800)
MIN_CONTROLS = 200
LOW, HIGH = 0.01, 0.99
Z95 = NormalDist().inv_cdf(0.975)


def wilson(hits, total):
    """Two-sided 95% Wilson score limits. No estimate for empty support."""
    if not 0 <= hits <= total:
        raise ValueError("invalid event counts")
    if not total:
        return None
    center = hits + Z95**2 / 2
    radius = Z95 * sqrt(hits * (1 - hits / total) + Z95**2 / 4)
    scale = total + Z95**2
    return [max(0.0, (center - radius) / scale), min(1.0, (center + radius) / scale)]


def _rate(hits, total):
    hits, total = int(hits), int(total)
    return dict(hits=hits, total=total, fraction=hits / total if total else None, wilson95=wilson(hits, total))


def _digest(data):
    text = json.dumps(data, sort_keys=True, allow_nan=False, separators=(",", ":"))
    return sha256(text.encode()).hexdigest()


def _matrix(screen, scores, size):
    values = np.asarray(scores, dtype=float)
    if values.ndim == 1:
        values = values[:, None]
    if values.ndim != 2 or len(values) != size or not values.shape[1]:
        raise ValueError("unaligned screen statistics")
    if screen in WIDTHS and values.shape[1] != WIDTHS[screen]:
        raise ValueError("incomplete window set")
    if screen == "K5":
        return values
    if screen in FIXED:
        if values.shape[1] != 1 or not np.isin(values[np.isfinite(values)], [0, 1]).all():
            raise ValueError("fixed decisions must be binary or unsupported")
    # A scan contributes one maximum per control. An incomplete scan is
    # unsupported, never a smaller statistic from the surviving positions.
    return np.where(np.isfinite(values).all(axis=1), values.max(axis=1), np.nan)[:, None]


def validate_metrics(screen, development, dev_bins, clean, planted, val_bins):
    """Learn cuts only from development, then flag aligned validation copies.

    Return label-free bin cells and a (hosts, 2) array of clean/planted flags.
    NaN means unsupported. Fixed decisions are supplied by measurement code.
    """
    if screen not in SCREENS:
        raise ValueError("unsupported screen")
    dev_bins, val_bins = np.asarray(dev_bins), np.asarray(val_bins)
    for bins in (dev_bins, val_bins):
        if bins.ndim != 1 or not np.isin(bins, np.arange(N_BINS)).all():
            raise ValueError("invalid SNR bin")
    # Compare like scans. Never calibrate more or fewer trials than tested.
    widths = {a.shape[1] if a.ndim == 2 else 1 for a in map(np.asarray, (development, clean, planted))}
    if len(widths) != 1:
        raise ValueError("incomplete window set")
    ref = _matrix(screen, development, len(dev_bins))
    copies = np.stack([_matrix(screen, x, len(val_bins)) for x in (clean, planted)], axis=1)
    outcomes = np.full(copies.shape, np.nan)
    cells = []
    for b in range(N_BINS):
        in_bin, evaluation = dev_bins == b, val_bins == b
        for j in range(ref.shape[1]):
            source = ref[in_bin, j]
            usable = source[np.isfinite(source)]
            cell = dict(bin=b, total=len(source), usable=len(usable), lost=len(source) - len(usable))
            if screen == "K5":
                cell["line"] = EW_LINES[j]
            cells.append(cell)
            values = copies[evaluation, :, j]
            if screen in FIXED:
                cell["rule"] = "fixed"
                flags = values
            elif len(usable) < MIN_SUPPORT:
                cell["rule"] = "inadequate"
                continue
            else:
                lo, hi = np.quantile(usable, [LOW, HIGH], method="linear")
                cell.update(rule="linear", upper=float(hi))
                flags = values > hi
                if screen == "K5":
                    cell["lower"] = float(lo)
                    flags |= values < lo
            outcomes[evaluation, :, j] = np.where(np.isfinite(values), flags, np.nan)
    # A supported positive is evidence. Missing information cannot clear
    # the remaining channels, even when the observed values are all quiet.
    return cells, np.where((outcomes == 1).any(axis=2), 1.0, outcomes.max(axis=2))


def _counts(flags):
    """Both marginal support and jointly usable pairs, without decision rules."""
    flags = np.asarray(flags, dtype=float)
    if flags.ndim != 2 or flags.shape[1] != 2 or not np.isin(flags[np.isfinite(flags)], [0, 1]).all():
        raise ValueError("invalid paired flags")
    supported = np.isfinite(flags)
    paired = flags[supported.all(axis=1)]
    clean, planted = (flags[supported[:, i], i] for i in (0, 1))
    return dict(
        attempted=len(flags),
        paired=len(paired),
        lost_clean=int((~supported[:, 0]).sum()),
        lost_planted=int((~supported[:, 1]).sum()),
        false_alarm=_rate(clean.sum(), len(clean)),
        sensitivity=_rate(planted.sum(), len(planted)),
        paired_false_alarm=_rate(paired[:, 0].sum(), len(paired)),
        paired_sensitivity=_rate(paired[:, 1].sum(), len(paired)),
    )


def summarize_pairs(flags):
    """Apply L94 once per third, across held-out folds. Never pool thirds."""
    counts = _counts(flags)
    ordinary, planted = counts["false_alarm"], counts["sensitivity"]
    adequate = min(ordinary["total"], planted["total"]) >= MIN_CONTROLS
    reliable = adequate and 2 * planted["hits"] >= planted["total"]
    return dict(
        **counts,
        inadequate=not adequate,
        supported_negatives="negative" if reliable else "indeterminate",
        unsupported="indeterminate",
    )


def _own_snr(calibration, controls):
    """Spec 04 L67-70. Uncut calibration mid-CDFs, including tied mass."""
    p = np.full((len(controls), len(CHANNELS)), np.nan)
    for b in range(N_BINS):
        ref = calibration.loc[calibration.snr_bin == b]
        take = controls.snr_bin.to_numpy() == b
        for j, field in enumerate(("V0", "T", "E", "D", "R")):
            x = ref[field].to_numpy()
            x = np.sort(x[np.isfinite(x)])
            y = controls[field].to_numpy()[take]
            if len(x) >= MIN_SUPPORT:
                mid = (x.searchsorted(y) + x.searchsorted(y, side="right")) / (2 * len(x))
                p[take, j] = np.where(np.isfinite(y), mid, np.nan)
    support = np.isfinite(p)
    hits = p >= [SURVIVE[c] for c in CHANNELS]
    labels = np.array(["".join(c for c, ok in zip(CHANNELS, row) if ok) or "none" for row in support])
    out = []
    for third in range(3):
        selected = controls.group.to_numpy() == third
        for label in np.unique(labels[selected]):
            mask = selected & (labels == label)
            rates = {c: _rate(hits[mask, j].sum(), support[mask, j].sum()) for j, c in enumerate(CHANNELS)}
            rates["joint"] = _rate(hits[mask].any(axis=1).sum(), support[mask].any(axis=1).sum())
            out.append(dict(third=third, support=str(label), total=int(mask.sum()), rates=rates))
    return out


def _toy_metrics(screen, fold, dev, val):
    """Invented statistic arrays exercise plumbing, not spectral sensitivity."""
    seed = int(_digest(["toy", "calibration", screen, fold])[:16], 16)
    rng = np.random.default_rng(seed)
    width = WIDTHS.get(screen, 1)
    development = rng.standard_normal((len(dev), width))
    clean = rng.standard_normal((len(val), width))
    planted = clean.copy()
    planted[:, -1] += 4
    if screen == "K5":
        planted[::2, 0] -= 4
    if screen in FIXED:
        development, clean, planted = [(x > 2.5).astype(float) for x in (development, clean, planted)]
    # Exercise support accounting without changing any frozen role or bin.
    development[::101] = np.nan
    planted[::131] = np.nan
    return development, clean, planted


def _rotation(corpus, k, rotation, excluded):
    d = corpus.discovery
    cal = rotation.calibration
    dev, val = rotation.development, rotation.validation
    expected = np.setdiff1d(rotation.cal, excluded)
    held = np.intersect1d(rotation.evaluation, corpus.validation)
    if not np.array_equal(dev, expected) or not np.array_equal(val, held):
        raise ValueError("development or validation selection changed")
    if not np.array_equal(cal.index.to_numpy(), rotation.cal):
        raise ValueError("calibration index mismatch")
    eligible = corpus.eligible
    reference = eligible.iloc[rotation.cal]
    keys = ["row_uid", "target_id", "tile_id", "snr"]
    if (
        not reference[keys].equals(cal[keys])
        or not eligible.iloc[val][keys].equals(d.iloc[val][keys])
        or not (reference.fold == (k + 1) % 5).all()
        or not (cal.model_digest == rotation.model_digest).all()
        or not (d.iloc[val].model_digest == rotation.model_digest).all()
        or not (d.iloc[val].fold == k).all()
    ):
        raise ValueError("wrong calibration or evaluation fold")
    if set(reference.tile_id) & set(eligible.iloc[rotation.evaluation].tile_id):
        raise ValueError("same file in calibration and evaluation")
    return cal.loc[dev], d.iloc[val]


def threshold_audit(corpus, metrics=None):
    """Return internal aggregates for toy controls only. No files or row exports.

    Use after the toy corpus identity, role and bin validation.
    An optional callable metrics(screen, fold, development_ids, validation_ids)
    supplies development, clean and planted arrays in the given index order.
    Each array is one scalar or one full scan per row. A3 and A4 take three
    and two bands respectively. K5 expects three EW columns in EW_LINES order.
    K1, K2, K4 and A6 receive 0/1/NaN measurement decisions.
    """
    d = corpus.discovery
    controls = np.r_[corpus.reader, corpus.validation]
    blocked = np.flatnonzero(d.history | d.prior | (d.reason != "ok"))
    if (
        len(corpus.rotations) != 5
        or len(controls) != 6000
        or len(np.unique(controls)) != 6000
        or not np.array_equal(np.sort(controls), np.sort(corpus.controls))
        or np.intersect1d(controls, np.r_[corpus.hosts, corpus.previous, corpus.union1000, blocked]).size
        or not np.array_equal(np.bincount(d.iloc[corpus.reader].group), [1000] * 3)
        or not np.array_equal(np.bincount(d.iloc[corpus.validation].group), [1000] * 3)
    ):
        raise ValueError("invalid or overlapping held controls")
    excluded = np.r_[controls, corpus.hosts, corpus.previous, corpus.union1000, blocked]
    source = _toy_metrics if metrics is None else metrics
    cells, roles, d1 = [], [], []
    samples = {name: [] for name in SCREENS}
    groups = []
    visited = []
    for k, rotation in enumerate(corpus.rotations):
        dev, val = _rotation(corpus, k, rotation, excluded)
        visited.extend(rotation.validation)
        groups.append(val.group.to_numpy())
        roles.append(
            dict(
                fold=k,
                calibration=len(rotation.cal),
                development=len(dev),
                evaluation=len(rotation.evaluation),
                validation=len(val),
                shared_files=0,
                model_digest=rotation.model_digest,
                excluded=len(rotation.cal) - len(dev),
                own_bin_support=rotation.calibration.groupby("snr_bin")[["V0", "T", "E", "D", "R"]]
                .count()
                .to_numpy()
                .tolist(),
            )
        )
        d1.extend(dict(fold=k, **row) for row in _own_snr(rotation.calibration, val))
        for screen in SCREENS:
            ref, clean, planted = source(screen, k, rotation.development.copy(), rotation.validation.copy())
            cuts, flags = validate_metrics(screen, ref, dev.snr_bin, clean, planted, val.snr_bin)
            cells.append(dict(fold=k, screen=screen, bins=cuts, sha256=_digest(cuts)))
            samples[screen].append(flags)
    if not np.array_equal(np.sort(visited), np.sort(corpus.validation)):
        raise ValueError("incomplete validation rotations")
    thirds = np.concatenate(groups)
    validation = {}
    for screen, blocks in samples.items():
        paired = np.concatenate(blocks)
        validation[screen] = dict(
            descriptive=screen in ("A6", "A7", "K5", "K6"),
            thirds=[dict(third=t, **summarize_pairs(paired[thirds == t])) for t in range(3)],
            folds=[dict(fold=k, **_counts(block)) for k, block in enumerate(blocks)],
        )
    return dict(
        scope="internal toy control audit",
        metrics="invented statistic arrays only" if metrics is None else "supplied synthetic measurements",
        threshold_sha256=_digest(cells),
        thresholds=cells,
        roles=roles,
        d1=d1,
        validation=validation,
        reader_reserved=len(corpus.reader),
        full_reference_reuse=int(
            np.intersect1d(corpus.validation, np.concatenate([r.cal for r in corpus.rotations])).size
        ),
        A8="dropped",
        Z1="unknown",
        Z2="unknown",
        promotion_possible=False,
        thresholds_policy=dict(
            quantile="linear",
            lower=LOW,
            upper=HIGH,
            comparison="strictly outside",
            bin_channels=list(CHANNELS),
            min_references=MIN_SUPPORT,
            min_controls=MIN_CONTROLS,
        ),
    )
