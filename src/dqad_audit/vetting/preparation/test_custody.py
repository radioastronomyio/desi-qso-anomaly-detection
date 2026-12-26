#!/usr/bin/env python3
# Script Name  : test_custody.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Every failed projection leaves the status sink empty."""

from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytest

from .. import receipt
from . import custody as c
from . import state as st
from .fixtures import encode


def populate(root, outcome):
    v = c.Vault(root)
    v.put("selector", "keys", "test.json", encode(dict(signature="INVENTED-06-MANIFEST")))
    for role, grants in c.GRANTS.items():
        for name in grants.get("audit", ()):
            if name in c.PRIVATE:
                v.put(role, "audit", name, encode([name, outcome]))
    return v


def test_projection(tmp_path):
    a, b = [populate(tmp_path / f"r{i}", i) for i in range(2)]
    for v in (a, b):
        with pytest.raises(ValueError):
            v.project()
        v.seal()
        v.project()
        with pytest.raises(ValueError):
            v.project()
        with pytest.raises(FileExistsError):
            c.Vault(v.root)
        for role in ("measurement", "selector", "status", "operations"):
            with pytest.raises(ValueError):
                v.read(role, "audit", "signature")
    assert (
        a.read("status", "status", "mock.json")
        == b.read("status", "status", "mock.json")
        == encode(receipt.reader(True))
    )
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(c.Vault, tmp_path / "r") for _ in range(2)]
    assert sum(j.exception() is None for j in jobs) == 1


@pytest.mark.parametrize("kind", ["signature", "after.json", "incomplete", "denied", "linked", "write"])
def test_failure(tmp_path, kind, monkeypatch):
    if kind == "incomplete":
        v = c.Vault(tmp_path / "missing")
        with pytest.raises(ValueError):
            v.seal()
    else:
        v = populate(tmp_path / "attempt", 0)
        v.seal()
        if kind == "linked":
            (v.root / "status/mock.pending").symlink_to(v.root / "audit/after.json")
        elif kind in ("signature", "after.json"):
            path = v.root / "audit" / kind
            raw = path.read_bytes()
            path.write_bytes(bytes([raw[0] ^ 1]) + raw[1:])
        elif kind == "denied":
            monkeypatch.setitem(c.GRANTS, "status", {})
        else:

            def broken(path, data):
                path.write_bytes(data[:2])
                raise OSError("denial")

            monkeypatch.setattr(c, "checked_write", broken)
    with pytest.raises((ValueError, OSError)):
        v.project()
    assert not (v.root / "status/mock.json").exists()


def test_private():
    for bad in (dict(rate=1), dict(path="/secret"), dict(status=np.str_("complete"))):
        obj = receipt.reader(True)
        obj["result"].update(bad)
        with pytest.raises(ValueError):
            c.status_bytes(obj)
    with pytest.raises(ValueError):
        c.parse(b'{"result":{"status":0,"status":1}}')
    with pytest.raises(ValueError):
        c.log_event("PRIVATE-STRAY")
    with pytest.raises(ValueError):
        c.status_bytes(dict(receipt.reader(True), extra=True))


def test_join():
    at = 2000000000
    good = st.snapshot(at, 400, 2, "running")
    raw = encode(good)
    for age in (240, 600, 660):
        assert st.classify(at + age, raw) == ("running" if age <= 600 else "stale", good)
    assert st.classify(at + 700, raw, terminal=(*st.ALIASES, at + 2)) == ("sealed", good)
    assert st.classify(at + 700, raw, terminal=("other", *st.ALIASES[1:], at + 2)) == ("stale", good)
    assert st.classify(at, manifest=True) == st.classify(at, launch=True) == ("prepared", None)
    for mutation in (
        dict(heartbeat=st.stamp(at + 1)),
        dict(path="secret"),
        dict(verified=1),
        dict(completed=16),
        dict(elapsed=-1),
        dict(phase="x"),
        dict(elapsed=True),
    ):
        assert st.classify(at, encode(dict(good, **mutation)), previous=good) == ("stale", good)
    assert st.classify(at, b"bad", previous=good) == ("stale", good)


def test_transition(tmp_path):
    v = c.Vault(tmp_path / "heartbeat")
    with st.Heartbeat(v) as pulse:
        for j in range(1, 16):
            pulse.completed(j)
    obs = c.parse(v.read("operations", "operations", "state.json"))
    assert obs["state"] == "sealed" and obs["completed"] == 15 and obs["verified"] == 0
