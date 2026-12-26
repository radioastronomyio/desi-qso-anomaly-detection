#!/usr/bin/env python3
# Script Name  : test_schedule.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Independent encoding and sampling oracle plus runtime mutation probes."""

import hashlib
import json
import struct

import numpy as np
import pandas as pd
import pytest

from .. import explain, paired, signals, thresholds, toy_corpus, trial
from . import guard
from . import schedule as s


def oracle(label, context, pop, n, override=None):
    def raw(v):
        return json.dumps(v, separators=(",", ":")).encode()

    key = override or "INVENTED-06-" + label
    params = [
        "invented-shake256-v1",
        label,
        context,
        hashlib.sha256(raw(pop)).hexdigest(),
        hashlib.sha256(key.encode()).hexdigest(),
        n,
    ]
    return struct.unpack(f"<{n}Q", hashlib.shake_256(raw([key, params])).digest(n * 8))


def factory():
    pin = "a" * 64
    return s.Factory(pin, s.test_keys(pin))


def test_vectors():
    f = factory()
    ids = ["a", "b", "c"]
    vec = oracle("hosts", "vector", ids, 3)
    assert vec == (16432245971311699905, 4636155279104533153, 12038672936419901412)
    assert tuple(f.take("hosts", "vector", ids, 3)) == vec
    order = sorted(
        range(3), key=lambda i: hashlib.sha256(json.dumps([ids[i], vec[i]], separators=(",", ":")).encode()).hexdigest()
    )
    assert s.hash_order(ids, vec).tolist() == order
    assert s.attempt("broad", 0, 0) == 0 and s.attempt("shift", 2, 5759) == 259199
    ranks = oracle("audit", "attempts", list(range(259200)), 259200)
    expected = sorted(range(259200), key=ranks.__getitem__)[:2592]
    assert expected[:8] == [238322, 9834, 92622, 163904, 63088, 79098, 237523, 157518]
    assert s.indices(f).tolist() == expected and len(set(expected)) == 2592
    other = oracle("audit", "attempts", list(range(259200)), 259200, "alternate-invented-audit")
    assert set(sorted(range(259200), key=other.__getitem__)[:2592]) != set(expected)
    for name in signals.FAMILIES:
        actual = s.proposals(f, name, ids)
        words = oracle("geometry", name, ids, 129 * 3)
        assert actual.ravel().tolist() == [(x >> 11) / 2**53 for x in words]
    draws = s.file_draws(f, ids)
    assert draws.ravel().tolist() == [v % 3 for v in oracle("bootstrap", "files", ids, 6064)[:6000]]


def test_canonical(monkeypatch):
    ids = pd.DataFrame(dict(row_uid=["x", "b", "f", "z", "m"]))
    a = factory().order("hosts", "a", ids)
    for workers in (1, 2, 3):
        perm = pd.concat([ids.iloc[i::workers] for i in reversed(range(workers))])
        assert np.array_equal(a, factory().order("hosts", "a", perm))
    monkeypatch.setattr(s, "digest", lambda x: "tie")
    assert s.hash_order(["z", "y", "x"], [3, 4, 1]).tolist() == [2, 1, 0]


def test_no_reroll():
    f = factory()
    with pytest.raises(ValueError):
        s.Factory(f.pin, {})
    f.take("hosts", "once", ["a"], 1)
    with pytest.raises(ValueError):
        f.take("hosts", "once", ["a"], 1)
    f.keys["plants"] = "altered"
    with pytest.raises(ValueError):
        f.take("plants", "once", [], 1)
    with pytest.raises(ValueError):
        f.take(s.RESERVED, "a", [], 1)
    assert len(guard.approved()) == 64


@pytest.mark.parametrize(
    "bad",
    [
        "np.random.default_rng(2)",
        "rng=np.random.default_rng(2+i)",
        "g=np.random.default_rng(int(digest,16))",
        "from numpy.random import default_rng as fn",
        "def helper(r=np.random.default_rng()): return r",
        "cb=getattr(np,'random')",
        "x.sample(1)",
        "import random",
    ],
)
def test_graph(bad):
    with pytest.raises(ValueError):
        guard.inspect_text(bad)


@pytest.mark.parametrize(
    "alias",
    [
        toy_corpus._ordered,
        paired.audit_indices,
        signals.place,
        trial.exercise,
        explain.explain,
        thresholds._toy_metrics,
        np.random.default_rng,
        np.random.RandomState,
    ],
)
def test_trap(alias):
    from inspect import signature

    args = (
        []
        if alias in (np.random.default_rng, np.random.RandomState)
        else [
            None
            for p in signature(alias).parameters.values()
            if p.default is p.empty and p.kind is p.POSITIONAL_OR_KEYWORD
        ]
    )
    kwargs = (
        {} if not args else {p.name: None for p in signature(alias).parameters.values() if p.kind is p.KEYWORD_ONLY}
    )
    with pytest.raises(ValueError, match="legacy path|uncommitted"):
        with guard.guarded():
            alias(*args, **kwargs)


def test_sealed_roles():
    from dataclasses import replace

    a, b, c = np.arange(3), np.arange(4), np.arange(5)
    roles = dict(hosts=a, reader=b, validation=c)
    original = s.Schedule("a" * 64, [], roles, {n: (a, b, c) for n in signals.FAMILIES}, b, c, ["a"], a, "")
    with pytest.raises(ValueError):
        original.verify(original.pin)
    sealed = replace(original, commitment=s.digest(s.encode(original.body())))
    sealed.verify(sealed.pin)
    for bad in (dict(hosts=a, validation=b, reader=c), dict(hosts=a, reader=b), dict(roles, extra=c)):
        with pytest.raises(ValueError):
            replace(sealed, pools=bad).verify(sealed.pin)


def test_direct_stream():
    with pytest.raises(ValueError):
        s._stream("fake", [], 2)
