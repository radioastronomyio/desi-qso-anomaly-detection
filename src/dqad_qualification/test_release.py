#!/usr/bin/env python3
# Script Name  : test_release.py
# Description  : Synthetic DESI release, reservation, and source admission checks
# Repository   : desi-qso-anomaly-detection
# Author       : Sol (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Run only after committing the qualification fixtures and oracles.
"""Exercise the frozen synthetic readiness and private reservation boundaries."""

import os
from collections import Counter
from copy import deepcopy

import pandas as pd
import pyarrow as pa
import pytest

from dqad_audit import full_cache

from . import freeze, reservation, runtime
from .claim import PURPOSES, ClaimStore
from .custody import digest, encode, is_digest, parse, sign, verify

ALIAS = "run-abcdef012347"
BINDING_FIELDS = ("source", "roles", "code", "runtime", "state", "forecast", "generator", "recipe", "oracles")
PROTOCOL_DIGEST = "68cc1786da064b41ddbc20fc7f441ff8530a000aa7d747d6af94fbaab4598672"
GIB = 2**30


@pytest.fixture
def invented_sources(tmp_path):
    folder = tmp_path / "invented-inputs"
    folder.mkdir()
    payloads = {"index.bin": b"invented index\n", "opaque.bin": b"fixture opaque bytes\x00\x01"}
    for name, raw in payloads.items():
        (folder / name).write_bytes(raw)
    anchors = {name: (len(raw), digest(raw)) for name, raw in payloads.items()}
    return folder, anchors


def release_bindings(source="0" * 64):
    result = {field: digest(encode(["invented release", field])) for field in BINDING_FIELDS}
    result["source"] = source
    return result


def test_full_freeze_and_tamper(tmp_path, monkeypatch):
    bindings = release_bindings()
    signed = freeze.frozen(bindings)
    body = verify(signed, "selector")
    spec = body["spec"]
    assert digest((runtime.HOME / "protocol.json").read_bytes()) == PROTOCOL_DIGEST
    assert body["scope"] == "fixture-readiness-only" and body["binding"] == bindings
    assert freeze.check_freeze(signed, dict(reversed(list(bindings.items())))) == digest(encode(signed))
    assert spec["source_schemas"]["rows"] == [144523, 192, 38, 745, 143548]
    assert spec["source_schemas"]["unions"] == [3, 97, 97, 197, 1846, 131]
    assert spec["source_schemas"]["roles"] == [5760, 3000, 3000]
    assert set(spec["expected"]) == {"A0", "A1", "A2", "B3", "B4", "C5", "C6"}
    assert spec["synthetic"]["grid"] == [7927, 7750, 530, 424, 8]
    assert spec["synthetic"]["unprotected_target"] == [2, 5]
    assert spec["synthetic"]["strong_target"] == [6, 8]
    assert spec["B"]["groups"] == [3, 36, 36, 24, 12, 9] and spec["B"]["practice"] == 10
    assert set(spec["B"]["form"]) == {"quality", "unusual", "interpretation", "confidence", "location"}
    assert spec["C"]["truth"] == {f"{value:06b}": ("eligible" if value == 63 else "wait") for value in range(64)}
    assert spec["C"]["read"] + spec["C"]["unread"] == 197
    for key in BINDING_FIELDS:
        incomplete = dict(bindings)
        incomplete.pop(key)
        with pytest.raises(ValueError, match="incomplete binding"):
            freeze.frozen(incomplete)
        with pytest.raises(ValueError, match="changed protocol"):
            freeze.check_freeze(signed, {**bindings, key: "f" * 64})
    changed = deepcopy(signed)
    changed["body"]["spec"]["B"]["practice"] = 11
    with pytest.raises(ValueError, match="signature integrity"):
        freeze.check_freeze(changed, bindings)
    with pytest.raises(ValueError, match="changed protocol"):
        freeze.check_freeze(sign("selector", changed["body"]), bindings)

    monkeypatch.setattr(freeze, "HOME", tmp_path)
    mutant = deepcopy(spec)
    mutant["expected"].pop("C6")
    (tmp_path / "protocol.json").write_bytes(encode(mutant))
    with pytest.raises(ValueError, match="missing gate"):
        freeze.frozen(bindings)
    mutant = deepcopy(spec)
    mutant["screens"].pop("Z2")
    (tmp_path / "protocol.json").write_bytes(encode(mutant))
    with pytest.raises(ValueError, match="screen coverage"):
        freeze.frozen(bindings)


def test_source_snapshots_and_same_size_drift(invented_sources):
    folder, anchors = invented_sources
    first = freeze.source_pass(folder, anchors, full=True)
    assert list(first) == ["index.bin", "opaque.bin"]
    assert all(first[name][3] == anchors[name][0] for name in anchors)
    assert freeze.source_pass(folder, anchors, full=False, prior=first) == first
    assert freeze.source_pass(folder, anchors, full=True, prior=first) == first
    with pytest.raises(ValueError, match="ordered metadata"):
        freeze.source_pass(folder, dict(reversed(list(anchors.items()))), full=False, prior=first)
    path = folder / "index.bin"
    old = path.stat()
    raw = path.read_bytes()
    path.write_bytes(b"X" + raw[1:])
    os.utime(path, ns=(old.st_atime_ns, old.st_mtime_ns), follow_symlinks=False)
    assert path.stat().st_size == old.st_size and path.stat().st_mtime_ns == old.st_mtime_ns
    with pytest.raises(ValueError, match="ordered metadata"):
        freeze.source_pass(folder, anchors, full=False, prior=first)
    with pytest.raises(ValueError, match="source drift"):
        freeze.source_pass(folder, anchors, full=True)


def test_source_detects_mid_read_replacement_and_membership(invented_sources, monkeypatch):
    folder, anchors = invented_sources
    path = folder / "index.bin"
    actual_sha = runtime.sha

    def replace_after_read(member):
        seen = actual_sha(member)
        if member == path:
            staged = folder.parent / "fixture-replacement"
            staged.write_bytes(member.read_bytes())
            staged.replace(member)
        return seen

    with monkeypatch.context() as patch:
        patch.setattr(runtime, "sha", replace_after_read)
        with pytest.raises(ValueError, match="source drift"):
            freeze.source_pass(folder, anchors, full=True)
    (folder / "extra.bin").touch()
    with pytest.raises(ValueError, match="members"):
        freeze.source_pass(folder, anchors, full=False)
    (folder / "extra.bin").unlink()
    link = folder.parent / "fixture-link"
    os.link(path, link)
    with pytest.raises(ValueError, match="untrusted member"):
        freeze.source_pass(folder, anchors, full=False)
    link.unlink()
    path.rename(link)
    path.symlink_to(link)
    with pytest.raises(ValueError, match="untrusted member"):
        freeze.source_pass(folder, anchors, full=True)
    path.unlink()
    with pytest.raises(ValueError, match="members"):
        freeze.source_pass(folder, anchors, full=False)


def test_budget_and_support_boundaries():
    assert freeze.batches([0, 1, 191, 192, 193, 384]) == 7
    assert freeze.batches([191, 1]) == 2
    with pytest.raises(ValueError, match="batch counts"):
        freeze.batches([192, True])
    # 2 × 7 + 22 × 3 + 7 × 5 + 5 × (11 + 12) + 4 = 234 seconds.
    assert freeze.budget([2, 3], [2, 3], 7, [4, 5], 11, 12, 4, 7, 2 * GIB, GIB) == 293
    terms = ([1, 2], [1, 1], 1, [1, 1], 1, 1)
    # The fixed term places the full forecast exactly on the 14,400-second ceiling.
    assert freeze.budget(*terms, 11483, 2, 32 * GIB, 24 * GIB) == 14400
    for fixed, ram, disk in ((11484, 32 * GIB, 24 * GIB), (100, 32 * GIB + 1, 24 * GIB), (100, 32 * GIB, 24 * GIB + 1)):
        with pytest.raises(ValueError, match="capacity"):
            freeze.budget(*terms, fixed, 2, ram, disk)
    with pytest.raises(ValueError, match="unpriced"):
        freeze.budget([1], [1, 1], 1, [1, 1], 1, 1, 1, 2, GIB, GIB)
    for cold in (0, None, float("inf")):
        with pytest.raises(ValueError, match="unknown cost"):
            freeze.budget(*terms, 4, cold, GIB, GIB)
    assert freeze.fits(3595, 4, 3600)
    assert not freeze.fits(3596, 4, 3600)
    assert not freeze.fits(3600, 0, 3600)
    assert freeze.fits(14375, 20, 14400)
    assert not freeze.fits(14376, 20, 14400)
    assert not freeze.fits(0, 1, 14401)
    assert not freeze.fits(True, 0, 3600)
    assert freeze.forecast(1400, None, 20) == {"state": "unknown", "ceiling": 1400}
    assert freeze.forecast(1400, 999, 0) == {"state": "impossible", "ceiling": 999, "floor": 999}
    assert freeze.forecast(1400, 1000, 1) == {"state": "uncertain", "ceiling": 1000, "floor": 999}
    assert freeze.forecast(1400, 1001, 1) == {"state": "guaranteed", "ceiling": 1001, "floor": 1000}
    with pytest.raises(ValueError, match="impossible count"):
        freeze.forecast(1400, 1401, 0)


def test_full_private_reservation_from_frozen_and_hashed_inputs(tmp_path, invented_sources):
    folder, anchors = invented_sources
    opening = freeze.source_pass(folder, anchors, full=True)
    source = digest(encode(anchors))
    bindings = release_bindings(source)
    preflight = freeze.check_freeze(freeze.frozen(bindings), bindings)
    pool = reservation.remaining(reservation.eligible())
    assert len(pool) == 100649
    with pytest.raises(ValueError, match="inadequate"):
        reservation.remaining(((uid, *pool[uid]) for uid in sorted(pool)[:98027]))
    claim_root = tmp_path / "fixture-claim"
    claim_root.mkdir(mode=0o700)
    binding = dict(
        freeze=preflight,
        opening_sources=source,
        population=digest(encode(pool)),
        preflight=preflight,
        release=digest(b"invented calibration stage"),
        selection=digest(b"invented selection identity"),
    )
    store = ClaimStore(claim_root, binding)
    store.register(ALIAS, sign("release-controller", {"alias": ALIAS, **binding}))
    store.persist_keys(ALIAS)
    store = ClaimStore(claim_root, binding)
    store.recover_keys(ALIAS)
    commitment = store.commit(ALIAS)
    signed_digest = store.run(ALIAS, reservation.produce, reservation.reconstruct)
    stored = (claim_root / "schedule.json").read_bytes()
    frozen = verify(parse(stored), "selector")
    assert signed_digest == digest(stored)
    assert frozen["commitment"] == commitment
    schedule = frozen["schedule"]
    hosts, readers, validation = (schedule[name] for name in ("hosts", "reader", "validation"))
    assert [len(rows) for rows in (hosts, readers, validation)] == [5760, 3000, 3000]
    assert len(set(hosts + readers + validation)) == 11760
    assert all(uid in pool for uid in hosts + readers + validation)
    for control in (readers, validation):
        assert Counter(pool[uid][0] for uid in control) == {0: 1000, 1: 1000, 2: 1000}
    assert schedule["files"] == sorted({pool[uid][1] for uid in hosts})
    assert schedule["attempts"] == 259200 and schedule["shams"] == len(hosts)
    assert schedule["order"] == "(3*family+level)*5760+position"
    assert len(set(schedule["audit"])) == 2592 and all(0 <= x < 259200 for x in schedule["audit"])
    assert len(set(schedule["geometry"])) == 15
    assert all(is_digest(value) for value in [*schedule["geometry"], schedule["plants"], schedule["draws"]])
    assert schedule["rating"] == "reserved only"
    records = {(record[1], record[2]): record for record in frozen["records"]}
    assert set(PURPOSES) == {purpose for purpose, _ in records}
    assert all(records["geometry", str(family)][5] == 5760 * 64 * 2 for family in range(15))
    assert records["bootstrap", "files"][5] == 2000 * len(schedule["files"]) + 64
    assert records["plants", "validation"][3] == digest(encode(validation))
    assert all(record[6:] == [preflight, binding["selection"], binding["population"]] for record in records.values())
    for _ in range(22):
        assert freeze.source_pass(folder, anchors, full=False, prior=opening) == opening
    assert freeze.source_pass(folder, anchors, full=True, prior=opening) == opening


def mixed_page():
    """A denied neighbor has null arrays, which the actual 02 export would reject."""
    table = pa.table(
        {
            "target_id": pa.array([-21, -22, -23], type=pa.int64()),
            "z": pa.array([1.5, 1.55, 1.6]),
            "wavelength": pa.array([[4500.0], None, [4700.0]], type=pa.list_(pa.float64())),
            "flux": pa.array([[0.25], None, [3.0]], type=pa.list_(pa.float64())),
            "ivar": pa.array([[1.0], None, [2.0]], type=pa.list_(pa.float64())),
            "mask_array": pa.array([[0], None, [4]], type=pa.list_(pa.int64())),
        }
    )
    meta = pd.DataFrame(
        dict(
            row_uid=["fixture-a", "fixture-denied", "fixture-c"],
            target_id=[-21, -22, -23],
            offset=[0, 1, 2],
            array_length=[1, 1, 1],
            tile_id=["shared-fixture-page"] * 3,
            z=[1.5, 1.55, 1.6],
        )
    )
    return table, meta


def test_mixed_page_admits_before_array_materialization(monkeypatch):
    table, meta = mixed_page()
    actual_selector = full_cache.selected
    calls = []

    def record_selection(page, offsets, mode):
        calls.append((offsets, mode))
        return actual_selector(page, offsets, mode)

    monkeypatch.setattr(full_cache, "selected", record_selection)
    held = {"row_uid": {"fixture-denied"}, "target_id": {-22}}
    result = freeze.permitted(table, meta, [2, 0], held)
    assert calls == [([2, 0], "native")]
    assert [row["target_id"] for row in result] == [-23, -21]
    assert [row["flux"].tolist() for row in result] == [[3.0], [0.25]]
    for denied in ({"row_uid": {"fixture-denied"}, "target_id": set()}, {"row_uid": set(), "target_id": {-22}}):
        with pytest.raises(ValueError, match="denied identity"):
            freeze.permitted(table, meta, [1], denied)
    with pytest.raises(ValueError, match="shifted source"):
        freeze.permitted(table.take(pa.array([1, 0, 2])), meta, [0], held)
    shifted = meta.copy()
    shifted.loc[[0, 2], "offset"] = [2, 0]
    with pytest.raises(ValueError, match="shifted source"):
        freeze.permitted(table, shifted, [0], held)
    assert calls == [([2, 0], "native")]
