#!/usr/bin/env python3
# Script Name  : d4screen.py
# Description  : DESI QSO 04 methods on synthetic spectra
# Repository   : desi-qso-anomaly-detection
# Author       : GPT with Z.ai GLM-5.3-Flash for radioastronomyio
# Created      : 2026-12-25
# Usage        : See the local README for the synthetic test command.
"""Independent numerical diagnostics on supplied calibration rows (fold-local, stdlib only)."""

import bisect
import math

CHANNELS = ("S", "T", "E", "D", "R")
N_BINS, MIN_ROWS, MIN_SUPPORT = 12, 12, 1000
SURVIVE = {"S": 0.99, "T": 0.9975, "E": 0.9975, "D": 0.9975, "R": 0.9975}
EXPLAINED_MAX = {"S": 0.95, "T": 0.9875, "E": 0.9875, "D": 0.9875, "R": 0.9875}


def _finite(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


class Calibration:
    """Reference set built only from supplied rows; ordered by finite snr then uid."""

    def __init__(self, rows):
        ids, kept = set(), []
        for snr, uid, values in rows:
            if uid in ids:
                raise ValueError("duplicate calibration key")
            ids.add(uid)
            if _finite(snr):
                kept.append((float(snr), uid, values))
        if len(kept) < MIN_ROWS:
            raise ValueError("fewer than %d usable rows" % MIN_ROWS)
        kept.sort()
        self._data, self._ids, self._n = kept, ids, len(kept)
        self._bounds = [self._data[self._start(b)][:2] for b in range(N_BINS)]

    def _start(self, b):
        return (b * self._n + N_BINS - 1) // N_BINS

    def _bin_of(self, snr, uid):
        if not _finite(snr):
            raise ValueError("nonfinite target SNR")
        return max(bisect.bisect_right(self._bounds, (snr, uid)) - 1, 0)

    def percentiles(self, snr, uid, values):
        if uid in self._ids:
            raise ValueError("target in calibration")
        b = self._bin_of(snr, uid)
        lo, hi = self._start(b), min(self._start(b + 1), self._n)
        pcts, counts = {}, {}
        for ch in CHANNELS:
            ref = [
                r[2][ch]
                for r in self._data[lo:hi]
                if r[2].get(ch) is not None and _finite(r[2][ch])
            ]
            counts[ch] = len(ref)
            v = values.get(ch)
            if not _finite(v) or counts[ch] < MIN_SUPPORT:
                pcts[ch] = None
            else:
                lower = sum(1 for x in ref if x < v)
                equal = sum(1 for x in ref if x == v)
                pcts[ch] = (lower + 0.5 * equal) / counts[ch]
        return b, pcts, counts


def classify(percentiles, positive_evidence, complete, second_feature, conflict):
    _, raw, counts = percentiles
    pcts = {
        c: raw[c]
        if counts[c] >= MIN_SUPPORT and _finite(raw[c]) and 0 <= raw[c] <= 1
        else None
        for c in CHANNELS
    }
    for ch in CHANNELS:
        if pcts[ch] is not None and pcts[ch] >= SURVIVE[ch]:
            return "survives"
    if (
        positive_evidence
        and complete
        and not second_feature
        and not conflict
        and all(pcts[ch] is not None for ch in CHANNELS)
        and all(pcts[ch] < EXPLAINED_MAX[ch] for ch in CHANNELS)
    ):
        return "explained"
    return "indeterminate"


def test_synthetic():
    for bad in (
        [[float(i), "d", {}] for i in range(12)],
        [(float(i), "u%d" % i, {}) for i in range(11)],
    ):
        try:
            Calibration(bad)
            raise AssertionError("bad calibration accepted")
        except ValueError:
            pass
    rows = [
        (1.0, "u%02d" % i, {c: float(i) for c in CHANNELS}) for i in range(12, 0, -1)
    ]
    rows.append((float("nan"), "n01", {}))
    small = Calibration(rows)
    b, pcts, counts = small.percentiles(1.0, "probe", {"S": 1.0})
    assert b == 0 and counts == {c: 1 for c in CHANNELS}
    assert all(pcts[c] is None for c in CHANNELS)
    assert small.percentiles(1.0, "aaa", {})[0] == 0
    assert small.percentiles(1.0, "u06z", {})[0] == 5
    assert small.percentiles(1.0, "zzz", {})[0] == 11
    assert small.percentiles(2.0, "bbb", {})[0] == 11
    try:
        small.percentiles(float("nan"), "ccc", {})
    except ValueError:
        pass
    else:
        raise AssertionError("invalid SNR accepted")
    for uid in ("u03", "n01"):
        try:
            small.percentiles(0.0, uid, {})
            raise AssertionError("self id accepted")
        except ValueError:
            pass

    def big_rows():
        for i in range(12000):
            yield (
                float(i),
                "c%05d" % i,
                {
                    "S": float(i),
                    "T": None if i == 5000 else float(i),
                    "E": float(i),
                    "D": float("inf") if i == 5002 else float(i),
                    "R": float("inf") if i == 6007 else float(i),
                },
            )

    cal = Calibration(list(big_rows()))
    full = {c: 500.0 for c in CHANNELS}
    b, pcts, counts = cal.percentiles(500.0, "t0", full)
    assert b == 0 and counts["R"] == 1000 and pcts["R"] == 0.5005
    assert all(
        counts[c] == 1000 and abs(pcts[c] - 0.5005) < 1e-12
        for c in CHANNELS
        if c != "R"
    )
    b, pcts, counts = cal.percentiles(5500.0, "t5", {c: 5500.0 for c in CHANNELS})
    assert b == 5 and pcts["T"] is None and counts["T"] == 999
    assert pcts["D"] is None and counts["D"] == 999
    assert counts["S"] == counts["E"] == counts["R"] == 1000
    assert abs(pcts["S"] - 0.5005) < 1e-12
    b, pcts, counts = cal.percentiles(6000.0, "t6", full)
    assert b == 6 and pcts["R"] is None and counts["R"] == 999
    assert cal.percentiles(5000.0, "tb", {})[0] == 5
    assert cal.percentiles(4999.0, "tc", {})[0] == 4
    assert cal.percentiles(-1e12, "tlo", full)[0] == 0
    b, pcts, counts = cal.percentiles(1e12, "thi", full)
    assert b == 11 and pcts["S"] == 0.0 and counts["S"] == 1000
    b, pcts, counts = cal.percentiles(500.0, "tn", {"S": 1.0})
    assert pcts["S"] is not None and counts["T"] == counts["D"] == counts["R"] == 1000
    assert pcts["T"] is None and pcts["D"] is None and pcts["R"] is None
    b, pcts, counts = cal.percentiles(500.0, "tf", dict(full, R=float("inf")))
    assert pcts["R"] is None and counts["R"] == 1000
    try:
        cal.percentiles(3.0, "c00003", {})
        raise AssertionError("calibration id reused as target")
    except ValueError:
        pass

    def pct(**kw):
        base = {c: 0.9 for c in CHANNELS}
        base.update(kw)
        return 0, base, {c: 1000 for c in CHANNELS}

    assert classify(pct(S=0.99), True, True, False, False) == "survives"
    assert classify(pct(S=0.9899), True, True, False, False) == "indeterminate"
    assert classify(pct(R=0.9975), False, False, True, True) == "survives"
    assert classify(pct(S=None, T=0.9976), False, False, False, False) == "survives"
    assert classify(pct(R=0.9974), True, True, False, False) == "indeterminate"
    assert classify(pct(S=0.95), True, True, False, False) == "indeterminate"
    assert classify(pct(T=0.9875), True, True, False, False) == "indeterminate"
    assert classify(pct(R=0.9874), True, True, False, False) == "explained"
    for flags in (
        (False, True, False, False),
        (True, False, False, False),
        (True, True, True, False),
        (True, True, False, True),
    ):
        assert classify(pct(S=0.9499), *flags) == "indeterminate"
    assert classify(pct(E=None), True, True, False, False) == "indeterminate"
    res = cal.percentiles(500.0, "t0", full)
    assert classify(res, True, True, False, False) == "explained"
    assert classify(res, False, True, False, False) == "indeterminate"
    hi = cal.percentiles(500.0, "t0", {c: 1e9 for c in CHANNELS})
    assert hi[1]["S"] == 1.0 and classify(hi, False, False, True, True) == "survives"


if __name__ == "__main__":
    test_synthetic()
