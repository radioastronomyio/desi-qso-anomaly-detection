#!/usr/bin/env python3
# Script Name  : test_paired.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Defect controls for whole-file uncertainty, full resort and reader isolation."""

from fractions import Fraction

import numpy as np
import pandas as pd
import pytest

from .boot import interval, summarize
from .paired import RankAudit, ledger
from .receipt import reader, validate


def fixture():
    rows = []
    for h in range(10):
        for f in range(6):
            for level in range(3):
                base = dict(
                    file=h // 2,
                    host=h,
                    third=h % 3,
                    fold=h % 5,
                    family=str(f),
                    primary=True,
                    outside=False,
                    level=level,
                    reason="ok",
                    s_tail=False,
                    V0=2000,
                    sham_V0=2000,
                    V3=2000,
                    B=2000,
                    sham_V3=2000,
                    sham_B=2000,
                )
                rows.append(base)
    return pd.DataFrame(rows)


def test_cell_weight():
    frame = fixture()
    frame.loc[frame.family == "0", "B"] = 100
    # Two positive B entries on each of the first three cells are already in sham.
    frame.loc[(frame.family == "0") & (frame.host < 2), "sham_B"] = 50
    cells = ledger(frame)["cells"]
    assert len(cells) == 18
    assert sum(c["contrast_1435"] for c in cells) == 24
    duplicate = pd.concat([frame, frame.head(1)])
    with pytest.raises(ValueError):
        ledger(duplicate)
    frame.loc[0, "reason"] = "unplaceable"
    with pytest.raises(ValueError):
        ledger(frame)
    frame.loc[0, ["V3", "B", "V0"]] = 0
    assert sum(c["valid"] for c in ledger(frame)["cells"]) == 179


def test_corrupt_rank_and_count(monkeypatch):
    rows = [dict(uid=str(i), Z=1.0, V0=float(i), V3=Fraction(i, 1600), B=Fraction(i, 1200)) for i in range(1500)]
    for s in [7, 9]:
        check = RankAudit(rows, 100, s)
        i = next(iter(check.sample))
        old = check.replacements["B"].rank
        monkeypatch.setattr(check.replacements["B"], "rank", lambda k: 1 + old(k))
        with pytest.raises(ValueError):
            check.attempt(i, rows[12], "ok")
        with pytest.raises(ValueError):
            check.receipt()
    check = RankAudit(rows, 100, 17)
    for i in range(100):
        check.attempt(i, None, "absent support")
    assert check.receipt()["invalid"] == {"absent support": 1}
    with pytest.raises(ValueError):
        check.attempt(0, None, "absent support")


def test_receipt_is_recursive_and_closed():
    import copy

    clean = reader(True)
    assert clean["capability"]["promotion_possible"] == "no"
    for path in [(), ("result",), ("capability",)]:
        bad = copy.deepcopy(clean)
        (bad if not path else bad[path[0]])["mystery"] = {"v": 0}
        with pytest.raises(ValueError):
            validate(bad)
    clean["result"]["status"] = {"status": "complete", "rate": 123}
    with pytest.raises(ValueError):
        validate(clean)


def test_boot_identical_and_draw_threshold():
    same = fixture()
    for result in summarize(same, 83).values():
        assert result["point"] == result["all_attempts"] == 0
        assert result["interval"] == [0.0, 0.0] and result["status"] == "degenerate"
        assert result["support"] == [0.0, 0.0]
        assert result["valid"] == 2000 and result["invalid"] == 0
    draws = np.zeros(2000)
    draws[:101] = np.nan
    assert interval(draws)["status"] == "inconclusive"
    draws[100] = 0
    assert interval(draws)["status"] == "degenerate"
    draws[-200:] = 1
    assert interval(draws)["interval"] == [0.0, 1.0]


def test_boot_cell_contrast_and_missing():
    df = fixture()
    df.loc[df.family.eq("0"), "B"] = 100
    res = summarize(df, 835)
    assert res["1435"]["point"] == pytest.approx(1 / 6)
    df.loc[df.family.eq("0") & df.host.lt(2), "sham_B"] = 50
    expected = 8 / 60
    res = summarize(df, 835)
    assert res["100"]["point"] == pytest.approx(expected)
    assert res["1435"] == res["100"]
    df.loc[df.host.eq(0) & df.family.eq("0"), "reason"] = "unplaceable"
    df.loc[df.reason.ne("ok"), ["V0", "B", "V3"]] = 0
    result = summarize(df, 835)["100"]
    assert result["all_attempts"] == pytest.approx(expected)
    assert result["point"] == pytest.approx(8 / 54)
    assert summarize(df.loc[df.family.ne("1")], 835)["100"]["point"] is None
    assert summarize(df.iloc[0:0], 835)["100"]["status"] == "inconclusive"


def test_boot_file_clusters_are_paired():
    df = fixture()
    df["file"] = df.host // 5
    df.loc[df.file == 0, "B"] = 101
    result = summarize(df, 1)
    assert result["1435"]["point"] == 0.5 and result["100"]["point"] == 0
    assert result["1435"]["interval"] == [0.0, 1.0]
    # The two files have opposite effects only in cells with the same level.
    df.loc[df.family.eq("1"), "V3"] = df.loc[df.family.eq("1"), "B"]
    df.loc[df.family.eq("1"), "B"] = 2000
    df.loc[~df.family.isin(["0", "1"]), "B"] = 2000
    assert summarize(df, 1)["1435"]["interval"] == [0.0, 0.0]
