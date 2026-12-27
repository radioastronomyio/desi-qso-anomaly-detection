#!/usr/bin/env python3
# Script Name  : case_oracles.py
# Description  : Independent DESI QSO 07 scoring population oracles
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Imported by the offline qualification verifier.
"""Recount each pair and reconstruct the exact ranking independently."""

from bisect import bisect_left
from collections import Counter
from fractions import Fraction
from hashlib import sha256

import numpy as np

from dqad_audit import full_keys
from dqad_audit.vetting.preparation.fixtures import check

from .case_population import CUTS, FAMILIES, KEY_FIELDS, METHODS, N_HOST


def rank_keys(uid, v0, z, *counts):
    v, t, e, d, r = (Fraction(int(u), int(n)) for u, n in zip(counts[::2], counts[1::2], strict=True))
    b = v + t / 4 + e / 8 + d / 8 + max(0, 2 * r - 1) / 4
    tail = -v0, sha256(uid.encode()).hexdigest(), uid
    return tail, (-v, -z, *tail), (-b, -v, -z, *tail)


class Oracle:
    def __init__(self, original, original_orders):
        self.frame = original.reset_index(drop=True).copy()
        self.frame["target_id"] = np.arange(len(original))
        self.fields = list(KEY_FIELDS)
        self.source = self.frame.loc[:, self.fields].copy()
        keys = [rank_keys(*r) for r in original.loc[:, ["row_uid", *KEY_FIELDS]].itertuples(index=False, name=None)]
        self.key_lists = tuple(tuple(sorted(k)) for k in zip(*keys, strict=True))
        self.original_keys = keys
        computed = full_keys.orders(self.frame)
        for i, name in enumerate(METHODS):
            order = computed[name]
            check(np.array_equal(order, original_orders[name]), "population original order")
            check(tuple(keys[p][i] for p in order) == self.key_lists[i], "population original exact order")
        self.restore = None

    def sham(self, pos):
        return tuple(
            1 + bisect_left(keys, key) for keys, key in zip(self.key_lists, self.original_keys[pos], strict=True)
        )

    def trial(self, pos, changed, audited):
        uid, *values = changed
        check(uid == self.frame.row_uid.iloc[pos], "host identity")
        new = rank_keys(*changed)
        ranks = tuple(
            1 + bisect_left(keys, nxt) - (old < nxt)
            for keys, old, nxt in zip(self.key_lists, self.original_keys[pos], new, strict=True)
        )
        if audited:
            if self.restore is not None:
                self.frame.loc[self.restore, self.fields] = self.source.loc[self.restore, self.fields].to_numpy()
            self.frame.loc[pos, self.fields] = values
            self.restore = pos
            removed_then_appended = np.r_[0:pos, pos + 1 : len(self.frame), pos]
            sorted_orders = full_keys.orders(self.frame.take(removed_then_appended))
            reconstructed = tuple(
                int(np.flatnonzero(sorted_orders[name] == len(self.frame) - 1).item()) + 1 for name in METHODS
            )
            check(ranks == reconstructed, "full_keys literal resort")
        return ranks


def enters(rank, cutoff):
    return int(0 < rank <= cutoff)


def totals(row, acc):
    ok = row.reason == "ok"
    acc["attempted"] += 1
    acc["valid"] += int(ok)
    acc["s_tail"] += int(ok and row.s_tail)
    for cutoff in CUTS:
        net = {}
        for method in METHODS:
            v = enters(row._asdict()[method], cutoff) if ok else 0
            s = enters(row._asdict()["sham_" + method], cutoff) if ok else 0
            acc[f"{method}_{cutoff}"] += v
            acc[f"sham_{method}_{cutoff}"] += s
            acc[f"net_{method}_{cutoff}"] += v - s
            net[method] = v - s
        acc[f"contrast_{cutoff}"] += net["B"] - net["V3"]


def contrast(row, cutoff):
    return enters(row.B, cutoff) - enters(row.sham_B, cutoff) - enters(row.V3, cutoff) + enters(row.sham_V3, cutoff)


def cases(frame):
    first = frame.loc[(frame.family == FAMILIES[0]) & (frame.level == 0)].set_index("host")
    check(len(first) == N_HOST, "N1 first cell")
    result = {"entry": {}, "boundary": {}, "replacement": {}}
    for cut in CUTS:
        patterns = {
            label: [bool(first.loc[i, m] <= cut) for m in ("V3", "B")]
            for i, label in enumerate(("B-only", "V3-only", "both", "neither"))
        }
        check(
            list(patterns.values()) == [[False, True], [True, False], [True, True], [False, False]], "N1 four outcomes"
        )
        check(int(first.loc[2, "V0"]) == 1, "N1 V0 audit hit")
        check(all((frame.loc[frame.reason == "ok", m] <= cut).any() for m in METHODS), "N1 absent planted entries")
        result["entry"][str(cut)] = patterns
        for method in METHODS:
            start = 4 if cut == 100 else 15 if method == "B" else 7
            boundary = first.loc[list(range(start, start + 3)), method].tolist()
            check(boundary == [cut - 1, cut, cut + 1], "N1 cutoff boundaries")
            result["boundary"][f"{method}/{cut}"] = boundary
    check(int(first.loc[10, "B"]) == 95, "N1 B digest tie position")
    check((frame[["sham_B", "sham_V3"]] > 1000).all().all(), "N1 original top-1000 selection")
    check(int(first.loc[11, "sham_V3"]) == 1100 and int(first.loc[11, "V3"]) > 1435, "N1 sham displacement")
    check(int(first.loc[13, "V3"]) == int(first.loc[13, "sham_V3"]) == 1202, "N1 unchanged sham")
    check([contrast(first.loc[i], 1435) for i in (0, 1, 11)] == [1, -1, 1], "N1 contrast sign and sham deduction")
    result["replacement"] = {"B_tie": 95, "V3_sham_displaced": 1100, "V3_unchanged": 1202, "V0_audit_top": 1}
    return result


def statistics(frame, arrays):
    """Reconstruct the ledger and all incremental outcomes via integer counts."""
    strata = {}
    cell_counts = {}
    support = {}
    files = arrays["files"].tolist()
    cells = sorted((f, s) for f in FAMILIES for s in range(3))
    cell_index = {cell: i for i, cell in enumerate(cells)}
    file_index = {file: i for i, file in enumerate(files)}
    den = np.zeros((len(files), 18), dtype=np.int64)
    all_den = np.zeros_like(den)
    nums = {cut: np.zeros_like(den) for cut in CUTS}
    host_files = {}
    for row in frame.itertuples(index=False):
        cell = row.family, row.level
        stratum = row.fold, row.third, *cell, row.outside, row.reason
        totals(row, strata.setdefault(stratum, Counter()))
        totals(row, cell_counts.setdefault(cell, Counter()))
        check(host_files.setdefault(row.host, row.file) == row.file, "N1 split host")
        f, c = file_index[row.file], cell_index[cell]
        all_den[f, c] += 1
        if row.reason == "ok":
            den[f, c] += 1
            for cut in CUTS:
                nums[cut][f, c] += contrast(row, cut)
            if row.outside:
                eligible = support.setdefault(cell, {})
                check(row.host not in eligible, "N1 repeated outside pair")
                eligible[row.host] = row
    ledger = dict(strata=[], cells=[])
    fields = ("fold", "third", "family", "level", "outside", "reason")
    for k, counts in sorted(strata.items()):
        ledger["strata"].append(dict(zip(fields, k, strict=True)) | dict(counts))
    for (family, level), counts in sorted(cell_counts.items()):
        rates = {f"all_sensitivity_{cut}": counts[f"contrast_{cut}"] / counts["attempted"] for cut in CUTS}
        ledger["cells"].append(dict(family=family, level=level) | dict(counts) | rates)
    outside = {}
    for family, level in cells:
        rows = tuple(support.get((family, level), {}).values())
        n = len(rows)
        f = len({row.file for row in rows})
        for cut in CUTS:
            v = sum(contrast(row, cut) for row in rows) / n if n >= 200 and f >= 2 else "insufficient support"
            outside[f"{family}/{level}/{cut}"] = dict(hosts=n, files=f, estimate=v)
    resampled = {cut: [] for cut in CUTS}
    for draw in arrays["bootstrap"]:
        chosen_den = den[draw].sum(axis=0)
        for cut in CUTS:
            v = (nums[cut][draw].sum(axis=0) / chosen_den).mean() if chosen_den.all() else np.nan
            resampled[cut].append(v)
    bootstrap = {}
    raw = {}
    for cut in CUTS:
        raw[str(cut)] = np.asarray(resampled[cut])
        n = den.sum(axis=0)
        v = nums[cut].sum(axis=0)
        bootstrap[str(cut)] = dict(
            point=float((v / n).mean()) if n.all() else None,
            all_attempts=float((v / all_den.sum(axis=0)).mean()),
            **interval(raw[str(cut)]),
        )
    return dict(ledger=ledger, outside=outside, outside_pool=None, bootstrap=bootstrap), raw


def interval(draws):
    complete = np.sort(draws[np.isfinite(draws)])
    n = len(complete)
    low, high, status = None, None, "inconclusive"
    if n >= 1900:
        # NumPy linear interpolation uses the right anchor in the upper half.
        def quantile(q):
            index = (n - 1) * q
            floor = int(index)
            a, b = float(complete[floor]), float(complete[floor + 1])
            fraction = index - floor
            return a + (b - a) * fraction if fraction < 0.5 else b - (b - a) * (1 - fraction)

        low, high = quantile(0.025), quantile(0.975)
        status = "degenerate" if low == high else "complete"
    return dict(
        valid=n,
        invalid=len(draws) - n,
        status=status,
        interval=[low, high] if n >= 1900 else None,
        support=[float(complete[0]), float(complete[-1])] if n else None,
    )
