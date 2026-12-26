#!/usr/bin/env python3
# Script Name  : test_literal_audit.py
# Description  : Synthetic controls for the Gate 2 independent resort audit.
# Repository   : desi-qso-anomaly-detection
# Author       : GPT (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : python -m pytest -q src/dqad_audit/vetting/test_literal_audit.py
"""Compare packed resorts to literal tuple sorting on small invented pools."""

import random
from fractions import Fraction
from hashlib import sha256

import numpy as np
import pytest

from .insertion import Replacement
from .literal_audit import LiteralResort

METHODS = ("V0", "V3", "B")


def _toy(i, score):
    fraction = Fraction(score, 4096)
    return dict(uid=f"toy-{i}", V0=float(score), Z=0.0, V3=fraction, B=fraction)


def _reference(rows, changed, method):
    # Independent of insertion.key, rank, enters and the order encoding.
    def order(row):
        end = (-row["V0"], sha256(row["uid"].encode()).digest(), row["uid"])
        if method == "V0":
            return end
        tail = (-row["V3"], -row["Z"], *end)
        return tail if method == "V3" else (-row["B"], *tail)

    pool = [row for row in rows if row["uid"] != changed["uid"]]
    assert len(pool) + 1 == len(rows)
    pool.append(changed)
    pool.sort(key=order)
    return pool.index(changed) + 1


@pytest.mark.parametrize("method", METHODS)
def test_balanced_cutoffs_and_shams(method):
    rows = [_toy(i, 2 * (1440 - i)) for i in range(1440)]
    fast = Replacement(rows, method)
    audit = LiteralResort(fast)

    for target in (1, 99, 100, 101, 1434, 1435, 1436, 1440):
        sham = rows[target - 1]
        assert audit.rank(sham) == fast.rank(sham) == target
        # Move from the back up and from the front down. The new score
        # falls in a different gap depending on which original was removed.
        for host, delta in ((1439, 1), (0, -1)):
            changed = _toy(host, int(sham["V0"]) + delta)
            assert _reference(rows, changed, method) == target
            assert (
                audit.check(changed, fast.rank(changed), fast.enters(changed, 100), fast.enters(changed, 1435))
                == target
            )


@pytest.mark.parametrize("method", METHODS)
def test_exact_ties_and_fraction_gaps(method):
    # All permutations share scores. UID digest must resolve equal tails,
    # and a change below floating-point precision must outrank a tie.
    rows = [_toy(i, 1024) for i in range(18)]
    epsilon = Fraction(1, 2**100)
    assert float(rows[0]["B"] + epsilon) == float(rows[0]["B"])
    rows[0]["Z"] = 1.0
    rows[1]["V0"] += 1
    rows[2]["V3"] -= epsilon
    rows[3]["B"] += epsilon
    fast = Replacement(rows[::-1], method)
    audit = LiteralResort(fast)
    for row in rows:
        for changed in (
            row,
            dict(row, B=row["B"] - epsilon),
            dict(row, V3=row["V3"] + epsilon),
            dict(row, Z=-1.0),
            dict(row, V0=1025.0),
        ):
            expected = _reference(rows, changed, method)
            assert audit.rank(changed) == fast.rank(changed) == expected


@pytest.mark.parametrize("stream", ("toy-audit-A", "toy-audit-B"))
def test_catches_one_based_error_on_independent_draws(stream, monkeypatch):
    rows = [_toy(i, i) for i in range(1500)]
    fast = Replacement(rows, "V3")
    audit = LiteralResort(fast)
    original = fast.rank
    monkeypatch.setattr(fast, "rank", lambda changed: original(changed) + 1)
    for i in random.Random(stream).sample(range(len(rows)), len(rows) // 100):
        changed = _toy(i, 750)
        with pytest.raises(ValueError, match="literal rank mismatch"):
            audit.check(changed, fast.rank(changed), fast.enters(changed, 100), fast.enters(changed, 1435))


def test_rejects_bad_entries_and_unknown_host():
    rows = [_toy(i, i) for i in range(1500)]
    audit = LiteralResort(Replacement(rows, "B"))
    row = rows[-100]
    assert audit.check(row, np.int64(100), np.bool_(True), True) == 100
    with pytest.raises(ValueError, match="entry mismatch at 100$"):
        audit.check(row, 100, False, True)
    with pytest.raises(ValueError, match="entry mismatch at 1435$"):
        audit.check(row, 100, True, False)
    with pytest.raises(ValueError, match="unknown audit host"):
        audit.rank(_toy(1500, 3))
    with pytest.raises(ValueError, match="literal rank mismatch"):
        audit.check(rows[-1], True, True, True)
    with pytest.raises(ValueError, match="entry mismatch at 100$"):
        audit.check(row, 100, 1, True)
