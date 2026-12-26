#!/usr/bin/env python3
# Script Name  : trial_run.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Exercise all ordered cells against the bound discovery frame."""

import numpy as np
import pandas as pd

from ... import full_fit, full_keys
from .. import boot, paired, signals
from ..insertion import Replacement
from ..literal_audit import LiteralResort
from .fixtures import check
from .schedule import attempt, freeze

METHODS = ("V0", "V3", "B")
CUTS = (1435, 100)
COLUMNS = ["row_uid", "V0", "Z", *(q + c for c in "VTEDR" for q in "un")]


def records(frame):
    for uid, x, z, *counts in frame[COLUMNS].itertuples(index=False, name=None):
        v, b = full_keys.fraction_key(counts)
        yield dict(uid=uid, V0=x, Z=z, V3=v, B=b)


class Ranking:
    def __init__(self, disc, audit):
        order = full_keys.orders(disc)
        raw = list(records(disc))
        self.methods = {m: Replacement(raw, m) for m in METHODS}
        self.oracles = {m: LiteralResort(r) for m, r in self.methods.items()}
        self.audited = frozenset(int(i) for i in audit)
        check(len(self.audited) == 2592 and min(self.audited) >= 0 and max(self.audited) < 259200, "audit indices")
        self.count = 0
        self.missed = {}
        for m, r in self.methods.items():
            check([k[-1] for k in r.keys] == disc.row_uid.to_numpy()[order[m]].tolist(), "original rank order")

    def one(self, index, row, reason):
        checked = index in self.audited
        if row is None:
            check(reason != "ok", "absent rank")
            if checked:
                self.missed[reason] = self.missed.get(reason, 0) + 1
            return (0, 0, 0)
        check(reason == "ok", "invalid outcome")
        ranks = []
        for m, r in self.methods.items():
            pos = r.rank(row)
            if checked:
                self.oracles[m].check(row, pos, r.enters(row, 100), r.enters(row, 1435))
            ranks.append(pos)
        self.count += int(checked)
        return tuple(ranks)


def rescore(p, hosts, x, w, m):
    rows = [None] * len(x)
    tail = np.zeros(len(x), bool)
    color = np.full(len(x), np.nan)
    for k in range(5):
        pos = np.flatnonzero(hosts.fold.to_numpy() == k)
        if not len(pos):
            continue
        r = p.rotations[k]
        fit, _ = full_fit.score(r.model, x[pos], w[pos], m[pos])
        ok = np.isfinite(fit.V0.to_numpy())
        pos = pos[ok]
        if not len(pos):
            continue
        h = hosts.iloc[pos]
        fit = fit.loc[ok].assign(group=h.group.to_numpy(), row_uid=h.row_uid.to_numpy())
        rated = full_fit.annotate(fit, r.payload)
        color[pos] = rated.R.to_numpy() - h.R.to_numpy()
        for j, value in zip(pos, records(rated), strict=True):
            rows[j] = value
        bins = r.bins(h)
        for b in np.unique(bins):
            ref = r.calibration.loc[r.calibration.bin == b, "V0"].dropna().to_numpy()
            check(len(ref) >= 1000, "uncut S")
            sel = bins == b
            u, n = full_keys.cdf(np.sort(ref), rated.V0.to_numpy()[sel])
            tail[pos[sel]] = u / n >= 0.99
    return rows, tail, color


def contrast(b, v, sb, sv, cut):
    check(all((a > 0).all() for a in (b, v, sb, sv)), "rank zero")
    return (b <= cut).astype(int) - (sb <= cut) - (v <= cut) + (sv <= cut)


def secondary(cell, cut):
    check(cell.groupby("host").file.nunique().le(1).all(), "host provenance")
    sub = cell.loc[cell.outside & (cell.reason == "ok")].drop_duplicates("host")
    n = len(sub)
    files = sub.file.nunique()
    if n < 200 or files < 2:
        value = "insufficient support"
    else:
        value = float(contrast(sub.B, sub.V3, sub.sham_B, sub.sham_V3, cut).mean())
    return dict(hosts=n, files=files, estimate=value)


def bootstrap(frame, files, draws):
    """One common matrix of file multiplicities across all 18 cells and methods."""
    check(files == sorted(set(frame.file)) and frame.groupby("host").file.nunique().eq(1).all(), "split file")
    n = len(files)
    check(draws.shape == (2000, n) and draws.dtype.kind in "iu" and np.all((draws >= 0) & (draws < n)), "whole files")
    primary = frame.loc[frame.primary]
    check(not primary.duplicated(["family", "level", "host"]).any(), "duplicate host")
    groups = primary.groupby(["family", "level"])
    check(len(groups) == 18 and groups.size().eq(frame.host.nunique()).all(), "partial cells")
    codes = pd.Categorical(primary.file, categories=files).codes.astype(int) * 18 + groups.ngroup().to_numpy()
    valid = primary.reason.eq("ok").to_numpy()
    paired_rows = primary.loc[valid]

    def matrix(mask, weights=None):
        return np.bincount(codes[mask], weights=weights, minlength=n * 18).reshape(n, 18).astype(float)

    counts = np.stack([np.bincount(row, minlength=n) for row in draws]).astype(float)
    den = matrix(valid)
    support = den.sum(axis=0)
    drawn = counts @ den
    total = matrix(np.ones(len(primary), bool)).sum(axis=0)
    result = {}
    for cut in CUTS:
        net = contrast(paired_rows.B, paired_rows.V3, paired_rows.sham_B, paired_rows.sham_V3, cut)
        num = matrix(valid, net.to_numpy())
        rates = np.divide(counts @ num, drawn, where=drawn > 0, out=np.full_like(drawn, np.nan))
        result[str(cut)] = dict(
            point=float((num.sum(axis=0) / support).mean()) if support.all() else None,
            all_attempts=float((num.sum(axis=0) / total).mean()),
            **boot.interval(rates.mean(axis=1)),
        )
    return result


def challenge(p, s, cal, checkpoint):
    s.verify(freeze(p.source.anchor))
    cal.verify(s.commitment)
    ix = s.pools["hosts"]
    hosts = p.disc.loc[ix]
    check(len(hosts) == 5760 and len(p.disc) == 143548, "pool sizes")
    x, w, m = (p.arrays[name][ix] for name in ("flux", "ivar", "overlap"))
    good = (w > 0) & np.isfinite(x)
    scales = hosts["median"].to_numpy()
    ranking = Ranking(p.disc, s.audit)
    original, _, _ = rescore(p, hosts, x, w, m)
    base = {}
    for method, r in ranking.methods.items():
        ranks = np.array([r.rank(a) for a in original])
        check(np.array_equal(ranks, hosts["rank_" + method]), "sham mismatch")
        base["sham_" + method] = ranks
    blocks = []
    hist = {}
    for i, name in enumerate(signals.FAMILIES):
        shapes, touched, signs, tries, outside = s.geometry[name]
        check(tries.max() <= 64 and not (touched & ~good).any(), "placement")
        placed = touched.any(axis=1)
        keep = np.flatnonzero(placed)
        plans = [signals.Plan(name, tuple(np.flatnonzero(touched[j])), shapes[j], outside[j], signs[j]) for j in keep]
        hist[name] = dict(
            histogram=touched.sum(axis=0).tolist(),
            placed=len(keep),
            coverage=float(touched.any(axis=0).mean()),
            changed=[],
            color=[],
        )
        for level in range(3):
            rows = [None] * len(x)
            tail = np.zeros(len(x), bool)
            if len(keep):
                planted = np.stack(
                    [signals.apply(plan, x[j], good[j], scales[j], level) for plan, j in zip(plans, keep, strict=True)]
                )
                check(np.array_equal(planted[~good[keep]], x[keep][~good[keep]]), "masked change")
                scores, tail[keep], response = rescore(p, hosts.iloc[keep], planted, w[keep], m[keep])
                for j, row in zip(keep, scores, strict=True):
                    rows[j] = row
                hist[name]["changed"].append(int(((planted != x[keep]) & good[keep]).sum()))
                hist[name]["color"].append(float(np.nanmean(response)) if np.isfinite(response).any() else None)
            reasons = []
            ranks = []
            for j, row in enumerate(rows):
                reason = (
                    "ok"
                    if row is not None
                    else ("invalid projection" if placed[j] else ("unplaceable" if good[j].any() else "absent support"))
                )
                reasons.append(reason)
                ranks.append(ranking.one(attempt(name, level, j), row, reason))
            values = np.array(ranks)
            blocks.append(
                pd.DataFrame(
                    dict(
                        family=name,
                        level=level,
                        primary=i < 6,
                        host=np.arange(len(ix)),
                        file=hosts.tile_id.to_numpy(),
                        fold=hosts.fold.to_numpy(),
                        third=hosts.group.to_numpy(),
                        outside=outside,
                        reason=reasons,
                        s_tail=tail,
                        **base,
                        **{key: values[:, col] for col, key in enumerate(METHODS)},
                    )
                )
            )
        checkpoint("family", i + 1, 15)
    frame = pd.concat(blocks, ignore_index=True)
    check(len(frame) == 259200 and ranking.count + sum(ranking.missed.values()) == 2592, "audit coverage")
    outside = {
        f"{name}/{level}/{cut}": secondary(cell, cut)
        for (name, level), cell in frame.loc[frame.primary].groupby(["family", "level"])
        for cut in CUTS
    }
    audit = dict(valid=ranking.count, invalid=ranking.missed, attempted=2592, full_resorts=ranking.count * 3)
    return dict(
        audit=audit,
        histogram=hist,
        ledger=paired.ledger(frame),
        outside=outside,
        outside_pool=None,
        bootstrap=bootstrap(frame, s.files, s.bootstrap),
    ), frame
