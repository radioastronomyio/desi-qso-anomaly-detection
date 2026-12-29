#!/usr/bin/env python3
# Script Name  : streams.py
# Description  : DESI QSO 07 offline qualification
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : See the qualification README.
"""Length-framed scientific bytes and two raw-root readers. No dataframe sorting."""

import hashlib
import json
import struct
import zipfile

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from .runtime import encoded, require, sha

SIX = "after.json challenge.json draws.npz freeze.json ledger.parquet pools.npz schedule.json thresholds.json witness.json".split()
SEVEN = "fixture.npz invalid.parquet ledger.parquet outcomes.json scores.npz".split()


def unique(pairs):
    require(len(pairs) == len(dict(pairs)), "duplicate JSON key")
    return dict(pairs)


def load(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def raw(root):
    require(root.resolve() == root.absolute(), "linked tree")
    files = {}
    for p in sorted(root.rglob("*")):
        require(not p.is_symlink(), "linked member")
        if not p.is_dir():
            require(p.is_file() and p.stat().st_nlink == 1, "unsafe file")
            files[str(p.relative_to(root))] = sha(p)
    return files


def json_science(path):
    # Canonical finite JSON preserves type and signed zero on round trip.
    return encoded(load(path))


def column(arr):
    kind = arr.type
    yield np.packbits(arr.is_valid().to_numpy(zero_copy_only=False), bitorder="little").tobytes()
    if pa.types.is_string(kind) or pa.types.is_large_string(kind):
        yield b"".join(struct.pack(">Q", len(b)) + b for b in (s.encode() for s in arr.fill_null("").to_pylist()))
    elif pa.types.is_boolean(kind):
        yield arr.fill_null(False).to_numpy(zero_copy_only=False).astype("u1").tobytes()
    else:
        require(pa.types.is_integer(kind) or pa.types.is_floating(kind), "ledger type")
        yield arr.fill_null(0).to_numpy(zero_copy_only=False).tobytes()


def parts(base, names):
    for name in names:
        path = base / name
        yield name.encode()
        if name.endswith(".json"):
            yield json_science(path)
        elif name.endswith(".npz"):
            with np.load(path, allow_pickle=False) as z:
                require(len(z.files) == len(set(z.files)), "duplicate member")
                yield encoded(z.files)
                for k in z.files:
                    a = z[k]
                    require(not a.dtype.hasobject and not a.dtype.fields, "unapproved array")
                    yield encoded([k, a.dtype.str, a.shape])
                    yield a.tobytes("C")
        elif name.endswith(".parquet"):
            t = pq.read_table(path, use_threads=False)
            yield encoded([t.num_rows, [[f.name, str(f.type), f.nullable] for f in t.schema]])
            for col in t.columns:
                yield from column(col.combine_chunks())
        else:
            raise ValueError("unexpected file")


def fingerprint(base, names):
    h = hashlib.sha256()
    for block in parts(base, names):
        h.update(struct.pack(">Q", len(block)))
        h.update(block)
    return h.hexdigest()


def readback(base, names):
    """Independent decoding via ZIP/NPY and Parquet batches and scalar framing."""
    h = hashlib.sha256()

    def add(b):
        h.update(len(b).to_bytes(8, "big"))
        h.update(b)

    def obj(v):
        add(json.dumps(v, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("utf8"))

    for key in names:
        add(key.encode("utf8"))
        p = base / key
        if p.suffix == ".json":
            obj(json.loads(p.read_text(), object_pairs_hook=unique))
        elif p.suffix == ".npz":
            with zipfile.ZipFile(p) as z:
                entries = z.namelist()
                require(len(set(entries)) == len(entries) and all(n.endswith(".npy") for n in entries), "zip names")
                obj([n[:-4] for n in entries])
                for name in entries:
                    with z.open(name) as f:
                        a = np.lib.format.read_array(f, allow_pickle=False)
                        require(not f.read(1), "trailing bytes")
                    obj([name[:-4], a.dtype.str, list(a.shape)])
                    add(memoryview(np.ascontiguousarray(a)).cast("B") if a.size else b"")
        elif p.suffix == ".parquet":
            f = pq.ParquetFile(p)
            schema = f.schema_arrow
            obj([f.metadata.num_rows, [[v.name, str(v.type), v.nullable] for v in schema]])
            for item in schema:
                flags = bytearray((f.metadata.num_rows + 7) // 8)
                values = bytearray()
                i = 0
                for batch in f.iter_batches(columns=[item.name], use_threads=False):
                    arr = batch.column(0)
                    if pa.types.is_string(item.type) or pa.types.is_large_string(item.type):
                        for x in arr.to_pylist():
                            if x is not None:
                                flags[i // 8] |= 1 << (i % 8)
                            b = (x or "").encode()
                            values.extend(len(b).to_bytes(8, "big") + b)
                            i += 1
                    else:
                        for val in arr.is_valid().to_pylist():
                            if val:
                                flags[i // 8] |= 1 << (i % 8)
                            i += 1
                        if pa.types.is_boolean(item.type):
                            values.extend(bytes(int(x or False) for x in arr.to_pylist()))
                        else:
                            clean = arr.fill_null(0)
                            size = item.type.bit_width // 8
                            values.extend(
                                memoryview(clean.buffers()[1]).cast("B")[
                                    size * clean.offset : size * (clean.offset + len(clean))
                                ]
                            )
                require(i == f.metadata.num_rows, "partial column")
                add(flags)
                add(values)
        else:
            raise ValueError("unknown member")
    return h.hexdigest()


def distance(x, y):
    def ordered(v):
        bits = int.from_bytes(struct.pack(">d", v), "big")
        return (2**64 - 1 - bits) if bits >> 63 else bits + 2**63

    return abs(ordered(x) - ordered(y))


def differences(old, new):
    """Complete private delta list. Never use an ULP threshold for repeat or rank parity."""
    diffs = []

    def walk(a, b, path):
        require(type(a) is type(b), "type drift " + path)
        if isinstance(a, dict):
            require(list(a) == list(b), "fields " + path)
            for key in a:
                walk(a[key], b[key], f"{path}/{key}")
        elif isinstance(a, list):
            require(len(a) == len(b), "length " + path)
            for i, (u, v) in enumerate(zip(a, b, strict=True)):
                walk(u, v, f"{path}/{i}")
        elif isinstance(a, float):
            if distance(a, b):
                diffs.append([path, struct.pack(">d", a).hex(), struct.pack(">d", b).hex(), distance(a, b)])
        elif a != b:
            diffs.append([path, a, b, None])

    for name in SIX:
        a, b = old / name, new / name
        if sha(a) == sha(b):
            continue
        if name.endswith(".json"):
            walk(load(a), load(b), name)
        elif name.endswith(".parquet"):
            t, u = (pq.read_table(x, use_threads=False) for x in [a, b])
            require(t.schema.equals(u.schema, check_metadata=True) and t.num_rows == u.num_rows, "ledger schema")
            for key in t.column_names:
                walk(t[key].to_pylist(), u[key].to_pylist(), f"{name}/{key}")
        else:
            with np.load(a, allow_pickle=False) as za, np.load(b, allow_pickle=False) as zb:
                require(za.files == zb.files, "array names")
                for key in za.files:
                    x, y = za[key], zb[key]
                    require(x.shape == y.shape and x.dtype == y.dtype, "array schema")
                    if x.tobytes() != y.tobytes():
                        walk(x.tolist(), y.tolist(), f"{name}/{key}")
    return diffs
