#!/usr/bin/env python3
# Script Name  : test_bind.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Mutate one link at a time, including semantic failures behind valid counts."""

import numpy as np
import pandas as pd
import pyarrow as pa
import pytest

from ... import full_cache
from .bind import admission, build, frame, ledger, rotation, verify
from .fixtures import unpack


def test_binding():
    p = build()
    files = p.source.files
    verify(p.source)
    for name in (
        "objects.parquet",
        "model0.npz",
        "cache/shard007.npz",
        "W3-selection.csv",
        "old/4",
        "panel/hosts.parquet",
    ):
        with pytest.MonkeyPatch.context() as patch:
            patch.setitem(files, name, files[name] + b"x")
            with pytest.raises(ValueError):
                verify(p.source)
    with pytest.MonkeyPatch.context() as patch:
        patch.delitem(files, "cache/shard070.npz")
        with pytest.raises(KeyError):
            verify(p.source)
    x = frame(files, "eligible")
    full = p.full.copy()
    for col in ("row_uid", "target_id", "fold", "tile_id"):
        with pytest.raises(ValueError):
            ledger(x, full.assign(**{col: full[col].shift(1)}))
    r = p.rotations[0]
    cal = frame(files, "cal0")
    roles = unpack(files["roles0.npz"])

    def bind(c=cal, z=r.payload, parts=roles):
        return rotation(x, full, 0, parts, z, c, r.pin)

    assert full.loc[cal.index].model_digest.ne(r.pin).all()
    assert not np.isin(cal.index, r.payload["eval"]).any()
    assert np.array_equal(r.bins(r.calibration), r.calibration.bin)
    assert np.array_equal(r.bins(pd.DataFrame(dict(snr=[0, 1e6], row_uid=["a", "b"]))), [0, 11])
    original = bind().calibration
    full["listed"] = True
    pd.testing.assert_frame_equal(original, bind().calibration)
    with pytest.raises(ValueError):
        bind(cal.reset_index(drop=True))
    with pytest.raises(ValueError):
        bind(cal.assign(V0=full.loc[cal.index].V0))
    with pytest.raises(ValueError):
        bind(parts=dict(roles, test=roles["cal"]))
    with pytest.raises(ValueError):
        bind(z=dict(r.payload, training_ids=np.roll(r.payload["training_ids"], 1)))
    full.loc[roles["test"][0], "model_digest"] = p.rotations[1].pin
    with pytest.raises(ValueError):
        bind()


def test_page():
    x = pd.DataFrame(
        dict(
            tile_id=["a"] * 3,
            row_uid=["a:0", "a:1", "a:2"],
            target_id=[10, 11, 12],
            offset=[0, 1, 2],
            n_rows_actual=3,
            z=1.6,
            array_length=1,
        )
    )
    held = x.iloc[[1]]
    allowed = x.iloc[[0, 2]]
    for col, key in (("row_uid", "a:1"), ("target_id", 11), ("offset", 1), ("offset", 3)):
        bad = allowed.copy()
        bad.loc[0, col] = key
        with pytest.raises(ValueError):
            admission(bad, x, held)
    admission(allowed, x, held)
    table = pa.table({"target_id": [10, 11, 12], "z": [1.6] * 3, **{c: [[1], None, [2]] for c in full_cache.NAMES[2:]}})

    class Mixed:
        def take(self, offsets):
            assert offsets.to_pylist() == [0, 2]
            return table.take(offsets)

    for mode in ("array", "row"):
        items = full_cache.selected(Mixed(), allowed.offset, mode)
        assert [r["target_id"] for r in items] == [10, 12]
