#!/usr/bin/env python3
# Script Name  : paired.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Spec 04 lines 116-122. Pair each method to its sham before stratifying."""

import hashlib

import numpy as np

from .insertion import Replacement
from .literal_audit import LiteralResort

METHODS = ("V0", "V3", "B")


def audit_indices(n, seed):
    """Fix a score-independent 1% sample of all attempts, including any failures."""
    if n < 100 or n % 100:
        raise ValueError("exact 1% sample required")
    stream = hashlib.sha256(("toy/audit/" + str(seed)).encode()).digest()
    indices = np.sort(np.random.default_rng(int.from_bytes(stream, "big")).choice(n, n // 100, replace=False))
    return frozenset(map(int, indices)), hashlib.sha256(indices.astype("<i8").tobytes()).hexdigest()


class RankAudit:
    """Replace one key at a time. The independent full resort sees every selected valid copy."""

    def __init__(self, rows, n, seed):
        self.sample, self.commitment = audit_indices(n, seed)
        self.n = n
        self.replacements = {m: Replacement(rows, m) for m in METHODS}
        self.oracles = {m: LiteralResort(r) for m, r in self.replacements.items()}
        self.seen = np.zeros(n, dtype=bool)
        self.checked = 0
        self.invalid = {}

    def sham(self, row):
        ranks = {}
        for method, r in self.replacements.items():
            rank = r.rank(row)
            if rank != 1 + r.indices[row["uid"]]:
                raise ValueError("sham rank drift")
            ranks[method] = rank
        return ranks

    def attempt(self, i, changed, reason):
        if i < 0 or i >= self.n or self.seen[i]:
            raise ValueError("duplicate or out of range")
        if (changed is None) != (reason != "ok"):
            raise ValueError("rankability mismatch")
        if changed is None:
            if i in self.sample:
                self.invalid[reason] = self.invalid.get(reason, 0) + 1
            self.seen[i] = True
            return dict.fromkeys(METHODS, 0)
        answer = {}
        for m, r in self.replacements.items():
            rank = r.rank(changed)
            if i in self.sample:
                self.oracles[m].check(changed, rank, r.enters(changed, 100), r.enters(changed, 1435))
            answer[m] = rank
        if i in self.sample:
            self.checked += 1
        self.seen[i] = True
        return answer

    def receipt(self):
        if not self.seen.all() or self.checked + sum(self.invalid.values()) != len(self.sample):
            raise ValueError("incomplete sample")
        return {
            "schedule_sha256": self.commitment,
            "attempted": len(self.sample),
            "valid": self.checked,
            "invalid": self.invalid,
            "full_resorts": 3 * self.checked,
        }


def ledger(frame):
    """Tabulate all attempts once. Failures add zero to the separate complete-frame sensitivity."""
    if frame.duplicated(["host", "family", "level"]).any():
        raise ValueError("duplicate attempt")
    ok = frame.reason.eq("ok")
    for method in METHODS:
        if not (frame[method].gt(0) == ok).all() or not frame["sham_" + method].gt(0).all():
            raise ValueError("rank and support disagree")
    keys = ["fold", "third", "family", "level", "outside", "reason"]
    numbers = {"attempted": np.ones(len(frame), dtype=int), "valid": ok.astype(int), "s_tail": ok & frame.s_tail}
    for cut in [100, 1435]:
        for m in METHODS:
            # Never give entry credit for the zero sentinel.
            post = ok & (frame[m] <= cut)
            sham = ok & (frame["sham_" + m] <= cut)
            numbers[f"{m}_{cut}"] = post
            numbers[f"sham_{m}_{cut}"] = sham
            numbers[f"net_{m}_{cut}"] = post.astype(int) - sham.astype(int)
        numbers[f"contrast_{cut}"] = numbers[f"net_B_{cut}"] - numbers[f"net_V3_{cut}"]
    wide = frame[keys].assign(**numbers)
    rows = wide.groupby(keys, sort=True, observed=True).sum().reset_index()
    cells = wide.groupby(["family", "level"], sort=True, observed=True)[list(numbers)].sum().reset_index()
    for cut in [100, 1435]:
        cells[f"all_sensitivity_{cut}"] = cells[f"contrast_{cut}"] / cells.attempted
    return dict(strata=rows.to_dict("records"), cells=cells.to_dict("records"))
