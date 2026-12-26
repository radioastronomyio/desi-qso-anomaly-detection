#!/usr/bin/env python3
# Script Name  : insertion.py
# Description  : DESI QSO 04 methods on synthetic spectra
# Repository   : desi-qso-anomaly-detection
# Author       : GPT with Z.ai GLM-5.3-Flash for radioastronomyio
# Created      : 2026-12-25
# Usage        : See the local README for the synthetic test command.
"""Exact rank under replacement of one synthetic host, with unchanged tie keys."""

from bisect import bisect_left
from fractions import Fraction
from hashlib import sha256
from math import isfinite


def key(row, method):
    uid = row["uid"]
    if (
        not isinstance(uid, str)
        or not uid
        or any(not isfinite(row[k]) for k in ("Z", "V0"))
    ):
        raise ValueError("invalid ranking record")
    if method not in ("V0", "V3", "B"):
        raise ValueError("unknown method")
    prefix = []
    for channel in {"V0": (), "V3": ("V3",), "B": ("B", "V3")}[method]:
        v = row[channel]
        if not isinstance(v, Fraction):
            raise TypeError("exact fractions required")
        prefix.append(-v)
    if method != "V0":
        prefix.append(-row["Z"])
    return (*prefix, -row["V0"], sha256(uid.encode()).hexdigest(), uid)


class Replacement:
    def __init__(self, rows, method):
        self.method = method
        self.keys = sorted(key(row, method) for row in rows)
        self.indices = {k[-1]: i for i, k in enumerate(self.keys)}
        if not self.keys or len(self.keys) != len(self.indices):
            raise ValueError("empty or duplicate host")

    def rank(self, changed):
        candidate = key(changed, self.method)
        i = self.indices[changed["uid"]]
        return 1 + bisect_left(self.keys, candidate) - int(self.keys[i] < candidate)

    def enters(self, changed, k):
        if type(k) != int or not 0 < k < len(self.keys):
            raise ValueError("cut")
        i = self.indices[changed["uid"]]
        # Removing an original top-k occupant advances the old k+1 to the boundary.
        return key(changed, self.method) < self.keys[k if i < k else k - 1]
