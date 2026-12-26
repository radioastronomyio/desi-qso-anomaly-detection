#!/usr/bin/env python3
# Script Name  : literal_audit.py
# Description  : Check replacement ranks by removing the host and sorting all keys.
# Repository   : desi-qso-anomaly-detection
# Author       : GPT (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : Build LiteralResort once per method, then check each sampled attempt.
"""Spec 04 Gate 2, exact entry rules 1 and 2. No sampling or file access."""

from bisect import bisect_right
from numbers import Integral

import numpy as np

from .insertion import Replacement, key


def _ordinal(values, value):
    """Existing values have odd codes. A new value occupies an even gap."""
    stop = bisect_right(values, value)
    return 2 * stop - int(stop > 0 and values[stop - 1] == value)


class LiteralResort:
    """Independent full resort of the exact keys in a frozen Replacement pool.

    Compress the leading score and the entire tie-break tuple *separately*.
    Each has at most N distinct values and one new value per audit, so odd
    codes and their gaps fit in 32 bits for N < 2**31. The leading code in
    the high word makes uint64 order exactly lexicographic. No Fraction is
    rounded. Neither word by itself gives the replacement rank.
    """

    def __init__(self, replacement: Replacement):
        self.method = replacement.method
        originals = replacement.keys
        size = len(originals)
        if not 0 < size < 2**31:
            raise ValueError("unsupported audit pool size")

        # Build the removal index independently of Replacement.indices. Each
        # suffix contains the UID, so even identical scores have unique tails.
        self._positions = {item[-1]: i for i, item in enumerate(originals)}
        if len(self._positions) != size:
            raise ValueError("duplicate audit host")
        tails = [item[1:] for item in originals]
        order = sorted(range(size), key=tails.__getitem__)
        self._tails = [tails[i] for i in order]
        self._packed = np.empty(size, dtype=np.uint64)
        self._packed[order] = np.arange(1, 2 * size, 2, dtype=np.uint64)

        # Replacement supplies sorted keys. Record one leading code per tie.
        self._primary = []
        high = np.empty(size, dtype=np.uint64)
        for i, item in enumerate(originals):
            if self._primary and item[0] < self._primary[-1]:
                raise ValueError("unsorted primary score")
            if not self._primary or item[0] != self._primary[-1]:
                self._primary.append(item[0])
            high[i] = 2 * len(self._primary) - 1
        self._packed |= high << 32
        self._packed.setflags(write=False)

    def rank(self, changed: dict) -> int:
        """Return the one-based rank from N-1 originals and the changed row."""
        candidate = key(changed, self.method)
        index = self._positions.get(candidate[-1])
        if index is None:
            raise ValueError("unknown audit host")
        high = _ordinal(self._primary, candidate[0])
        low = _ordinal(self._tails, candidate[1:])
        code = np.uint64((high << 32) | low)

        # Always remove, append, and sort the entire pool, even for shams.
        # No threshold comparison or count of preceding originals is reused.
        pool = np.empty_like(self._packed)
        pool[:index] = self._packed[:index]
        pool[index:-1] = self._packed[index + 1 :]
        pool[-1] = code
        # Stable sorting exploits the ordered prefix left by the removal.
        pool.sort(kind="stable")
        matches = np.flatnonzero(pool == code)
        if matches.size != 1:
            raise ValueError("replacement must appear exactly once")
        return int(matches[0]) + 1

    def check(self, changed: dict, rank: int, entered100: bool, entered1435: bool) -> int:
        """Stop on any disagreement, including a wrong rank far from both cuts."""
        expected = self.rank(changed)
        if isinstance(rank, bool) or not isinstance(rank, Integral) or rank != expected:
            raise ValueError("literal rank mismatch")
        for cut, entered in ((100, entered100), (1435, entered1435)):
            if not isinstance(entered, (bool, np.bool_)) or entered != (expected <= cut):
                raise ValueError(f"literal entry mismatch at {cut}")
        return expected
