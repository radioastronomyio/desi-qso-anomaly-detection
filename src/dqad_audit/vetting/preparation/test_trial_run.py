#!/usr/bin/env python3
# Script Name  : test_trial_run.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Synthetic counted contrasts, replacement errors and empty secondary cells."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from ... import full_fit, full_keys
from .. import boot, signals
from . import schedule
from . import trial_run as t
from .fixtures import basis
from .test_schedule import factory, oracle


def sample(n):
    return pd.DataFrame(
        dict(host=np.arange(n), file=["f"] * n, outside=True, reason="ok", B=10, V3=1500, sham_B=1500, sham_V3=1500)
    )


def test_secondary():
    for n in (0, 1, 199, 200):
        x = sample(n)
        assert t.secondary(x, 1435)["estimate"] == "insufficient support"
    x.loc[199, "file"] = "g"
    assert t.secondary(pd.concat([x, x]), 1435) == dict(hosts=200, files=2, estimate=1.0)
    bad = pd.concat([x, x.assign(file="g")])
    with pytest.raises(ValueError):
        t.secondary(bad, 1435)
    x.loc[199, "outside"] = False
    assert t.secondary(x, 100)["hosts"] == 199


def test_fixed():
    # The complete allowed set is the singleton [2250,2650), at every z.
    for z in (1.5, 1.6, 1.749):
        shape, idx, n = schedule.primary("plateau", z, np.ones(530, bool), np.zeros(129))
        assert n == 1 and len(idx) == 101
        for lo, hi in ((2214, 2286), (2358, 2442)):
            assert ((signals.EDGES[list(idx)] < hi) & (signals.EDGES[np.array(idx) + 1] > lo)).any()
        good = np.ones(530, bool)
        good[idx[0]] = False
        assert schedule.primary("plateau", z, good, np.ones(129))[0] is None
    assert schedule.primary("broad", 1.5, np.zeros(530, bool), np.zeros(129)) == (None, (), 64)


def test_paired():
    x = sample(4)
    x["file"] = ["f", "f", "g", "g"]
    rows = pd.concat(
        [x.assign(primary=True, level=i, family=f) for f in signals.FAMILIES[:6] for i in range(3)], ignore_index=True
    )
    draws = schedule.file_draws(factory(), ["f", "g"])
    assert t.bootstrap(rows, ["f", "g"], draws)["100"]["point"] == 1
    rows.loc[0, "sham_B"] = 1
    assert t.bootstrap(rows, ["f", "g"], draws)["1435"]["point"] == pytest.approx(71 / 72)
    rows["B"] = rows.V3
    rows["sham_B"] = rows.sham_V3
    assert t.bootstrap(rows, ["f", "g"], draws)["1435"]["interval"] == [0.0, 0.0]
    with pytest.raises(ValueError):
        t.bootstrap(rows, ["f", "g"], draws[:, :1])
    rows.loc[:3, "reason"] = "unplaceable"
    withheld = t.bootstrap(rows, ["f", "g"], draws)["1435"]
    assert withheld["point"] is None and withheld["interval"] is None
    rows.loc[4, "file"] = "g"
    with pytest.raises(ValueError):
        t.bootstrap(rows, ["f", "g"], draws)
    for n in (1899, 1900):
        assert (boot.interval(np.zeros(n))["interval"] is None) == (n == 1899)


def test_exact():
    # Every score tied in groups of 10. UID digest decides their order.
    n = 1800
    x = np.arange(n) // 10
    df = pd.DataFrame(
        dict(
            row_uid=[f"fixture-{i}" for i in range(n)],
            target_id=np.arange(n),
            V0=x,
            Z=x,
            **{"u" + c: x for c in "VTEDR"},
            **{"n" + c: np.full(n, n) for c in "VTEDR"},
        )
    )
    orders = full_keys.orders(df)
    base = list(t.records(df))
    for override in (None, "alternate-invented-audit"):
        words = oracle("audit", "attempts", list(range(259200)), 259200, override)
        audit = sorted(range(len(words)), key=words.__getitem__)[:2592]
        ranking = t.Ranking(df, audit)
        for m, pool in ranking.methods.items():
            for cut in t.CUTS:
                for i, j in ((cut - 1, cut + 10), (cut, cut - 10), (cut, cut - 1)):
                    idx = orders[m][i]
                    uid = base[idx]["uid"]
                    changed = dict(base[orders[m][j]], uid=uid)
                    frame = df.copy()
                    frame.loc[idx, t.COLUMNS[1:]] = df.loc[orders[m][j], t.COLUMNS[1:]].to_numpy()
                    expected = int(np.flatnonzero(full_keys.orders(frame)[m] == idx)[0]) + 1
                    assert pool.rank(changed) == ranking.oracles[m].rank(changed) == expected
                    assert pool.enters(changed, cut) == (expected <= cut)
        with pytest.MonkeyPatch.context() as patch:
            pool = ranking.methods["B"]
            rank = pool.rank
            patch.setattr(pool, "rank", lambda row: rank(row) + 1)
            with pytest.raises(ValueError, match="literal rank mismatch"):
                ranking.one(audit[0], base[50], "ok")


def test_rescore():
    hosts = pd.DataFrame(dict(group=np.arange(10) % 3, fold=np.arange(10) % 5, row_uid=[f"id{x}" for x in range(10)]))
    grid = np.linspace(0.0, 2.0, 1001)
    refs = {c + str(g): grid for c in "VTEDR" for g in range(3)}
    r = SimpleNamespace(
        model=basis(1, 10),
        payload=refs,
        bins=lambda h: np.zeros(len(h), int),
        calibration=pd.DataFrame(dict(bin=0, V0=grid)),
    )
    x = np.ones((10, 530))
    m = np.zeros_like(x, bool)
    fit, _ = full_fit.score(r.model, x, x, m)
    hosts["R"] = fit.R
    fit = full_fit.annotate(fit.assign(group=hosts.group, row_uid=hosts.row_uid), refs)
    rows, _, delta = t.rescore(SimpleNamespace(rotations=[r] * 5), hosts, x, x, m)
    assert rows == list(t.records(fit)) and (delta == 0).all()
