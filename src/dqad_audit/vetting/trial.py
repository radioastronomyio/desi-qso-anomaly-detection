#!/usr/bin/env python3
# Script Name  : trial.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Run the invented challenge in three-dimensional family/host/strength order.

Only toy spectra generated in memory enter the trial. No real row loader or
on-disk study run is used. Entry is a replacement, never an appended key.
"""

from collections import Counter
from hashlib import sha256

import numpy as np
import pandas as pd

from .insertion import key
from .paired import METHODS
from .signals import FAMILIES, apply, place
from .toy_score import scored_rows

N_LEVELS = 3


def exercise(c, host, x, w, models, checks):
    """Reuse the same fixed placement for all strengths, without looking at scores."""
    n = len(host)
    valid = (w > 0) & np.isfinite(x) & np.isfinite(w)
    scale = np.array([np.median(a[b]) for a, b in zip(x, valid, strict=True)])
    uids = host.row_uid.to_numpy()
    redshifts = host.z.to_numpy()
    # Re-score from unchanged arrays. Do not assume that cached ranks agree.
    rows, sham_tail = scored_rows(c, host, x, w, models)
    shams = [checks.sham(r) for r in rows]
    base = {}
    for m in METHODS:
        positions = np.array([r[m] for r in shams])
        np.testing.assert_array_equal(positions, c.ranks[m][c.hosts])
        base["sham_" + m] = positions
        if any(key(r, m) != key(c.rows[h], m) for h, r in zip(c.hosts, rows, strict=True)):
            raise ValueError("altered sham score")
    blocks = []
    placements = {}
    changes = {}
    for f, family in enumerate(FAMILIES):
        # The only inputs to place() are public geometry, support and a toy label.
        plans = [place(family, u, z, ok, 518477) for u, z, ok in zip(uids, redshifts, valid, strict=True)]
        placed = np.array([p is not None for p in plans])
        outside = np.array([p is not None and p.outside for p in plans])
        hist = np.zeros(530, dtype=int)
        for plan in plans:
            if plan is not None:
                hist[list(plan.touched)] += 1
        placements[family] = dict(
            placed=int(placed.sum()),
            outside=int(outside.sum()),
            histogram=hist.tolist(),
            realized_fraction=float(np.mean(hist > 0)),
        )
        keep = np.flatnonzero(placed)
        for level in range(N_LEVELS):
            changed = [None] * n
            tail = np.zeros(n, dtype=bool)
            if len(keep):
                planted = np.stack([apply(plans[i], x[i], valid[i], scale[i], level) for i in keep])
                if not np.array_equal(planted[~valid[keep]], x[keep][~valid[keep]], equal_nan=True):
                    raise ValueError("masked pixels changed")
                if f == 14:
                    changes[str(level)] = dict(
                        paired_changed=int(((planted != x[keep]) & valid[keep]).sum()), support=int(valid[keep].sum())
                    )
                values, tail[keep] = scored_rows(c, host.iloc[keep].reset_index(drop=True), planted, w[keep], models)
                for i, r in zip(keep, values, strict=True):
                    changed[i] = r
            reasons = []
            ranks = []
            for i, r in enumerate(changed):
                reason = (
                    "ok"
                    if r is not None
                    else (
                        "invalid projection"
                        if placed[i]
                        else ("absent support" if not np.any(valid[i]) else "unplaceable")
                    )
                )
                reasons.append(reason)
                rank = checks.attempt((f * N_LEVELS + level) * n + i, r, reason)
                ranks.append(rank)
            blocks.append(
                pd.DataFrame(
                    dict(
                        family=family,
                        primary=f < 6,
                        level=level,
                        host=np.arange(n),
                        fold=host.fold,
                        third=host.group,
                        file=host.tile_id,
                        outside=outside,
                        reason=reasons,
                        s_tail=tail,
                        **base,
                        **{m: [r[m] for r in ranks] for m in METHODS},
                    )
                )
            )
    frame = pd.concat(blocks, ignore_index=True)
    if len(frame) != 259200 or len(shams) != 5760 or len(placements) != 15:
        raise ValueError("incomplete synthetic challenge")
    return frame, dict(
        shams=len(shams),
        sham_tail=int(sham_tail.sum()),
        attempts=len(frame),
        placements=placements,
        shift=changes,
        reason_counts=dict(Counter(frame.reason)),
        audit=checks.receipt(),
        rank_digest=sha256(frame[list(METHODS)].to_numpy(dtype="<i8").tobytes()).hexdigest(),
    )


def physical_checks():
    """Color changes can depend on host shape despite a color-neutral template."""
    from ..full_fit import features

    wave = np.arange(1442.0, 3560.0, 4)
    ok = np.ones(len(wave), bool)
    rows = np.stack([np.ones_like(wave), 1.0 + 0.25 * (wave - 2500.0) / 1060.0])
    plan = place(FAMILIES[7], "toy-colour", 1.6, ok, 518477)

    def colour(data):
        return features(data, np.ones_like(data), np.ones(len(data)))["R"]

    shifted = np.stack([apply(plan, row, ok, np.median(row), 2) for row in rows])
    delta = colour(shifted) - colour(rows)
    if abs(delta[0]) > 1.0e-12 or abs(delta[1]) < 1.0e-12:
        raise ValueError("curve response")
    return dict(constant=float(delta[0]), sloped=float(delta[1]))
