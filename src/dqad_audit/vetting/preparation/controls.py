#!/usr/bin/env python3
# Script Name  : controls.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Full ordinary development and validation. No measurement on reader controls."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .. import thresholds
from .fixtures import check, digest, encode
from .measure import correlation, instrument, known
from .schedule import freeze


def ordinary(p):
    rows = p.disc
    ok = ~rows.history & ~rows.prior & (rows.reason == "ok") & ~rows.index.isin(p.excluded | p.old)
    pool = rows.loc[ok]
    check(
        len(pool) >= 98028 and pool.row_uid.is_unique and pool.target_id.is_unique, "insufficient ordinary population"
    )
    return pool


def verify_pools(pool, roles):
    check(set(roles) == {"hosts", "reader", "validation"}, "role names")
    ix = np.concatenate(list(roles.values()))
    check(len(ix) == len(set(ix)) == 11760 and np.isin(ix, pool.index).all(), "collision")
    check(len(roles["hosts"]) == 5760, "challenge")
    for name in ("reader", "validation"):
        rows = pool.loc[roles[name]]
        check(
            rows.group.value_counts().to_dict() == {0: 1000, 1: 1000, 2: 1000} and set(rows.fold) == set(range(5)),
            "missing stratum",
        )
    check(pool.loc[ix].row_uid.is_unique and pool.loc[ix].target_id.is_unique, "identity")


def select(p, factory):
    pool = ordinary(p)
    hosts = factory.order("hosts", "objects", pool)[:5760]
    remaining = pool.drop(hosts)
    split = []
    for g in range(3):
        part = remaining.loc[remaining.group == g]
        check(len(part) >= 2000, "short third")
        selected = factory.order("controls", str(g), part)[:2000]
        split.append(factory.order("split", str(g), part.loc[selected]))
    halves = np.array(split)
    result = dict(hosts=hosts, reader=halves[:, :1000].ravel(), validation=halves[:, 1000:].ravel())
    verify_pools(pool, result)
    return result


def development(p, r, k, pool, roles):
    reserved = np.concatenate(list(roles.values()))
    dev = r.calibration.loc[r.calibration.index.isin(pool.index) & ~r.calibration.index.isin(reserved)]
    val = pool.loc[roles["validation"]]
    val = val.loc[val.fold == k]
    check(
        len(dev) > 0
        and len(val) > 0
        and (dev.fold == (k + 1) % 5).all()
        and not set(dev.tile_id) & set(val.tile_id)
        and not np.isin(dev.index, r.payload["eval"]).any(),
        "rotation leakage",
    )
    return dev, val


def batch(rows, arrays, template, reader, checkpoint, plants=None):
    check(not rows.index.isin(reader).any(), "reader measured")
    collected = []
    for start in range(0, len(rows), 192):
        part = rows.iloc[start : start + 192]
        idx = part.index.to_numpy()
        draw = None if plants is None else plants.loc[idx].to_numpy()
        data = instrument(idx, part.snr, draw)
        data.update(known(arrays["flux"][idx], arrays["ivar"][idx], template, draw))
        collected.append(data)
        if start == 0:
            checkpoint("native", len(idx), len(rows))
    result = {key: np.concatenate([block[key] for block in collected]) for key in collected[0]}
    result["A7"] = correlation(rows, arrays, plants is not None)
    return result


def compare(name, dev, dev_bins, clean, plant, val_bins):
    values = tuple(np.where(x == 2, np.nan, x) if name in ("K1", "K2") else x for x in (dev, clean, plant))
    d, c, t = values
    return thresholds.validate_metrics(name, d, dev_bins, c, t, val_bins)


@dataclass(frozen=True)
class Calibration:
    cuts: list
    audit: dict
    schedule: str
    seal: str

    def verify(self, commitment):
        check(
            self.schedule == commitment and digest(encode([commitment, self.cuts, self.audit])) == self.seal,
            "threshold drift",
        )


def validate(p, s, checkpoint):
    s.verify(freeze(p.source.anchor))
    pool = ordinary(p)
    verify_pools(pool, s.pools)
    draws = pd.Series(s.plants, index=s.pools["validation"])
    cuts = []
    flags = []
    thirds = []
    folds = []
    roles = []
    own = []
    partial = []
    for k, r in enumerate(p.rotations):
        dev, val = development(p, r, k, pool, s.pools)
        ix = dev.index.to_numpy()
        template = np.nanmedian(np.where(p.arrays["ivar"][ix] > 0, p.arrays["flux"][ix], np.nan), axis=0)
        check(np.isfinite(template).all() and (template > 0).all(), "ordinary median")
        bins = r.bins(val)
        own.append(thresholds._own_snr(r.calibration.rename(columns={"bin": "snr_bin"}), val.assign(snr_bin=bins)))
        args = (p.arrays, template, s.pools["reader"], checkpoint)
        d = batch(dev, *args)
        clean = batch(val, *args)
        plant = batch(val, *args, draws)
        ready = {"template": digest(template.tobytes())}
        outcomes = {}
        for name in thresholds.SCREENS:
            ready[name], outcomes[name] = compare(name, d[name], dev.bin, clean[name], plant[name], bins)
        cuts.append(ready)
        flags.append(outcomes)
        thirds.extend(val.group)
        folds.extend([k] * len(val))
        roles.append(
            dict(
                fold=k,
                calibration=len(r.calibration),
                development=len(dev),
                validation=len(val),
                development_files=dev.tile_id.nunique(),
                validation_files=val.tile_id.nunique(),
                repeated_files=len(val) - val.tile_id.nunique(),
                other_rotation_references=int(np.isin(s.pools["validation"], r.calibration.index).sum()),
            )
        )
        partial.append({name: [int((m[name] == 2).sum()) for m in (clean, plant)] for name in ("K1", "K2")})
        checkpoint("fold", k + 1, 5)
    check(len(thirds) == 3000 and set(folds) == set(range(5)), "missing evaluation fold")
    rates = {}
    for name in thresholds.SCREENS:
        both = np.concatenate([v[name] for v in flags])
        rates[name] = [thresholds.summarize_pairs(both[np.asarray(thirds) == g]) for g in range(3)]
    audit = dict(
        ordinary=len(pool),
        roles=roles,
        partial_positive=partial,
        validation=rates,
        diagnostic=own,
        reserved_reader=3000,
        reader_calls=0,
    )
    seal = digest(encode([s.commitment, cuts, audit]))
    return Calibration(cuts, audit, s.commitment, seal)
