#!/usr/bin/env python3
# Script Name  : witness.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Classify independent witnesses on a bound synthetic validation copy only."""

from dataclasses import dataclass, replace

import numpy as np

from .. import d4screen, projection, screens
from .fixtures import check, digest, encode
from .measure import ARMS, JOINTS, WAVE_N, continuum, native, overlap


@dataclass(frozen=True)
class Measurement:
    ids: tuple
    rotation: int
    snr_bin: int
    third: int
    threshold: str
    z: float
    features: tuple
    screen: str
    native: tuple
    rest: tuple
    model: object
    binding: str

    def fingerprint(self):
        raw = [*self.native, *self.rest, self.model.components, self.model.center, self.model.active]
        return digest(
            encode(
                [
                    self.ids,
                    self.rotation,
                    self.snr_bin,
                    self.third,
                    self.threshold,
                    self.z,
                    self.features,
                    self.screen,
                    [(x.dtype.str, x.shape, digest(x.tobytes())) for x in raw],
                ]
            )
        )


def _bind(ids, rotation, snr_bin, third, cal, z, features, screen, observed, rest, model):
    obj = Measurement(
        tuple(ids),
        int(rotation),
        int(snr_bin),
        int(third),
        cal.seal,
        float(z),
        tuple(features),
        screen,
        observed,
        rest,
        model,
        "",
    )
    return replace(obj, binding=obj.fingerprint())


def diagnostic(obj, exclude):
    """Keep row order and original bin unchanged even on loss of support."""
    f, w, merged = obj.rest
    if exclude.any():
        curve, _ = continuum(f, w, np.ones(530), exclude)
        ok = np.isfinite(curve).all(axis=1) & (curve > 0).all(axis=1)
        curve[~ok] = 1
        f = f / curve
        w = w * curve**2
        w[~ok] = 0
        w[:, exclude] = 0
    projected, _ = projection.project(obj.model, f, w, merged)
    counts = {}
    percentiles = {}
    for key, channel in zip(d4screen.CHANNELS, projection.CHANNELS, strict=True):
        values = projected[channel].where(projected["supported_" + channel]).to_numpy()
        target = values[0]
        ref = values[1:][np.isfinite(values[1:])]
        counts[key] = len(ref)
        percentiles[key] = None
        if len(ref) >= 1000 and np.isfinite(target):
            percentiles[key] = float(((ref < target).sum() + 0.5 * (ref == target).sum()) / len(ref))
    return obj.snr_bin, percentiles, counts


def corroboration(obj, cut, feature):
    """Only an independent local arm discrepancy may retire a joint spike."""
    if obj.screen not in ("A1", "A2"):
        return False, False
    k = int(obj.screen[1]) - 1
    lo, hi = JOINTS[k]
    z1 = 1 + obj.z
    a, b = feature
    left, right = max(a * z1, lo), min(b * z1, hi)
    if left >= right or cut.get("rule") != "linear":
        return False, False
    f, w, mask = obj.native
    v = np.where(mask != 0, 0.0, w)
    chi, _ = overlap(f, v, k)[0]
    pairs = []
    for arm in ARMS[k : k + 2]:
        ix = (WAVE_N[arm] >= left) & (WAVE_N[arm] < right)
        pairs.append((f[0, arm][ix], v[0, arm][ix]))
    (x, u), (y, t) = pairs
    ok = (u > 0) & (t > 0) & np.isfinite(x + y + u + t)
    if not len(x) or 2 * ok.sum() < len(x) or not np.isfinite(chi):
        return False, False
    local = (x[ok] - y[ok]) ** 2 / (1 / u[ok] + 1 / t[ok])
    # Both arms showing the line against the known unit continuum contradict
    # an instrumental interpretation even if the amplitudes differ.
    conflict = ((abs(x[ok] - 1) * np.sqrt(u[ok]) >= 5) & (abs(y[ok] - 1) * np.sqrt(t[ok]) >= 5)).any()
    return bool(chi > cut["upper"] and local.mean() > cut["upper"]), bool(conflict)


def resolve(obj, calibration, commitment):
    calibration.verify(commitment)
    check(obj.threshold == calibration.seal and obj.fingerprint() == obj.binding, "corrupt measurement")
    check(
        len(obj.ids) == len(set(obj.ids)) == len(obj.rest[0])
        and 0 <= obj.rotation < 5
        and 0 <= obj.snr_bin < 12
        and 0 <= obj.third < 3
        and obj.features
        and all(1440 <= lo < hi <= 3560 for lo, hi in obj.features),
        "feature binding",
    )
    original = diagnostic(obj, np.zeros(530, bool))
    eligible = d4screen.classify(original, False, False, False, False) == "survives"
    results = []
    for feature in obj.features:
        observed = [tuple(v * (1 + obj.z) for v in feature)]
        mask = screens.rest_mask(obj.z, observed)
        after = diagnostic(obj, mask)
        cut = {}
        if obj.screen in ("A1", "A2"):
            cut = calibration.cuts[obj.rotation][obj.screen][obj.snr_bin]
            check(cut["bin"] == obj.snr_bin, "stale cut")
        positive, conflict = corroboration(obj, cut, feature)
        complete = all(v is not None for v in after[1].values())
        state = d4screen.classify(after, positive and eligible, complete, len(obj.features) > 1, conflict)
        results.append(
            dict(feature=feature, state=state, diagnostic=after, independent=positive, contradiction=conflict)
        )
    return dict(original=original, references=digest(encode(obj.ids[1:])), witnesses=results)


def exercise(p, s, cal):
    # A named synthetic copy of one validation object. Never select a list
    # member or a reserved reader. Recompute all original reference values.
    ix = s.pools["validation"][0]
    row = p.full.loc[ix]
    r = p.rotations[row.fold]
    b = int(r.bins(p.full.loc[[ix]])[0])
    refs = r.calibration.loc[r.calibration.bin == b]
    idx = np.r_[ix, refs.index]
    f, w, m = (p.arrays[key][idx] for key in ("flux", "ivar", "overlap"))
    observed = native(np.array([ix]), [row.snr])
    where = (WAVE_N[:2751] >= 5760) & (WAVE_N[:2751] < 5800)
    observed[0][0, :2751][where] += 0.8
    feature = (5760 / (1 + row.z), 5800 / (1 + row.z))
    f[0, screens.rest_mask(row.z, [JOINTS[0]])] += 0.5
    obj = _bind(
        p.full.row_uid.iloc[idx], row.fold, b, row.group, cal, row.z, [feature], "A1", observed, (f, w, m), r.model
    )
    return resolve(obj, cal, s.commitment)
