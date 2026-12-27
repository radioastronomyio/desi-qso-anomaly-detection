#!/usr/bin/env python3
# Script Name  : test_compare.py
# Description  : DESI QSO 07 offline qualification
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : See the qualification README.
"""D2 hostile small roots and V3-1 drift. Never open a held reference."""

from copy import deepcopy

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from . import matched, runtime, streams
from .compare import compare, compare_record
from .worker import load_sources, record, verify_record


def test_order_width_mask_last_bit(tmp_path):
    path = tmp_path / "same.parquet"
    seen = set()
    for data, order, kind in [
        ([0.0, 1.0, None], ["u", "v", "w"], pa.float64()),
        ([-0.0, 1.0, None], ["u", "v", "w"], pa.float64()),
        ([0.0, np.nextafter(1.0, 2.0), None], ["u", "v", "w"], pa.float64()),
        ([0.0, 1.0, None], ["v", "u", "w"], pa.float64()),
        ([0.0, 1.0, 0.0], ["u", "v", "w"], pa.float64()),
        ([0.0, 1.0, None], ["u", "v", "w"], pa.float32()),
    ]:
        pq.write_table(pa.table(dict(uid=order, score=pa.array(data, type=kind), rank=[10, 10, 12])), path)
        a = streams.fingerprint(tmp_path, [path.name])
        assert a == streams.readback(tmp_path, [path.name]) and a not in seen
        seen.add(a)
    with pytest.raises(ValueError, match="duplicate root"):
        compare("06", [tmp_path, tmp_path])


def test_float_bytes_and_json(tmp_path):
    j = tmp_path / "a.json"
    j.write_bytes(b'{"value":0,"value":1}')
    with pytest.raises(ValueError):
        streams.load(j)
    j.write_bytes(b'{"value":-0.0}')
    seen = set()
    for arr in [np.array([0.0]), np.array([-0.0]), np.array([0.0], dtype=np.float32), np.array([[0.0]])]:
        np.savez(tmp_path / "a.npz", numbers=arr)
        names = ["a.npz", "a.json"]
        fp = streams.fingerprint(tmp_path, names)
        assert fp == streams.readback(tmp_path, names) and fp not in seen
        seen.add(fp)


def test_missing_signature_and_wrong_runtime(monkeypatch):
    body = streams.load(runtime.HOME / "reference.json")["06"]
    body.update(resources={}, cpu=["test"])
    signed = record(body)
    assert compare_record("06", verify_record(signed)) == body["science"]
    with pytest.raises(ValueError):
        verify_record({"body": body})
    for field in ["science", "sources", "runtime", "suite", "files"]:
        altered = deepcopy(body)
        if field == "files":
            altered[field]["audit/ledger.parquet"] = "0" * 64
        else:
            altered[field] = "0" * 64
        with pytest.raises(ValueError):
            compare_record("06", altered)
    pin = streams.load(runtime.HOME / "environment.json")
    for name in ["libm", "glibc", "vectors", "targets", "pools"]:
        altered = deepcopy(pin["runtime"])
        assert name in altered
        altered[name] = None
        monkeypatch.setattr(runtime, "inspect_runtime", lambda: altered)
        with pytest.raises(ValueError):
            runtime.qualify(pin)
    assert len(load_sources()) == 64


def test_disabled_cell_cannot_explain():
    assert matched.usable_route({"enabled": True}, True, 0.0)
    for cell, lsf, cut in [(True, True, None), (False, True, 0.0), (True, False, 0.0)]:
        assert not matched.usable_route({"enabled": cell}, lsf, cut)
