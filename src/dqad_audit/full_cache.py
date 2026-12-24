"""One authorized pass over W2 pages. Align offsets before conversion or processing."""

import hashlib
import json
import multiprocessing as mp
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from .experiment import normalize
from .full_keys import contract, emit, root
from .full_manifest import eligible
from .spectral_loader import load_rest_spectrum
from .w2_integrity import require, sha

NAMES = ["target_id", "z", "wavelength", "flux", "ivar", "mask_array"]


def selected(table, offsets, mode):
    # A page may contain a denied neighbor. Only selected offsets may become records.
    tab = table.take(pa.array(offsets, type=pa.int64()))
    if mode == "row":
        return tab.to_pylist()
    converted = []
    for j in range(len(tab)):
        r = {c: tab.column(c)[j].as_py() for c in NAMES[:2]}
        for c in NAMES[2:]:
            a = tab.column(c)[j]
            if not a.is_valid or a.values.null_count:
                raise ValueError("null spectral array")
            r[c] = a.values.to_numpy(zero_copy_only=True)
        converted.append(r)
    return converted


def read_tile(job):
    data, mode, audit = job
    first = data[0]
    p = Path(first.path)
    stat = p.stat()
    require(
        not p.is_symlink()
        and p.resolve().is_relative_to(Path(os.environ["C"]).resolve())
        and stat.st_size == first.size_bytes,
        "source path",
    )
    reader = pq.ParquetFile(p)
    require(reader.metadata.num_rows == first.n_rows_actual, "row count")
    ends = np.cumsum([reader.metadata.row_group(i).num_rows for i in range(reader.num_row_groups)])
    group = np.searchsorted(ends, [r.offset for r in data], side="right")
    out = []
    for i in np.unique(group):
        allowed = [data[j] for j in np.flatnonzero(group == i)]
        offsets = [r.offset - (ends[i - 1] if i else 0) for r in allowed]
        table = reader.read_row_group(int(i), columns=NAMES, use_threads=False)
        selected_rows = selected(table, offsets, mode)
        del table
        for r, row in zip(allowed, selected_rows, strict=True):
            require(
                r.path == first.path
                and row["target_id"] == r.target_id
                and row["z"] == r.z
                and len(row["flux"]) == r.array_length,
                "file, offset or identity drift",
            )
            reb = load_rest_spectrum(row, 1.5, 1.75)
            f, v, m = [
                np.asarray(row[key], dtype=dtype)
                for key, dtype in zip(NAMES[3:], [float, float, np.int64], strict=True)
            ]
            snr = np.median(f[m == 0] * np.sqrt(v[m == 0])) if (m == 0).any() else np.nan
            diag = np.array([snr, np.mean(m != 0), np.mean(v == 0)])
            for old, new in zip([r.snr_proxy, r.masked_fraction, r.ivar_zero_frac], diag, strict=True):
                if pd.notna(old):
                    require(np.isclose(new, old, rtol=1e-10, atol=1e-12), "raw nuisance changed")
            sig = ""
            if audit:
                h = hashlib.sha256()
                h.update(str((r.row_uid, r.offset, r.target_id, r.z, r.tile_id)).encode())
                for key in NAMES[2:]:
                    h.update(np.asarray(row[key], dtype=table_type(key)).tobytes())
                h.update(reb.coverage.tobytes())
                sig = h.hexdigest()
            out.append((r.Index, reb.flux, reb.ivar, reb.overlap, diag, sig))
    end = p.stat()
    require(
        (stat.st_size, stat.st_ino, stat.st_mtime_ns) == (end.st_size, end.st_ino, end.st_mtime_ns), "write during read"
    )
    return out


def table_type(k):
    return np.int64 if k == "mask_array" else np.float64


def block(tiles, pool, mode, audit=False):
    jobs = [(t, mode, audit) for t in tiles]
    data = map(read_tile, jobs) if pool is None else pool.map(read_tile, jobs, chunksize=2)
    idx, f, v, m, d, s = map(np.asarray, zip(*(item for batch in data for item in batch), strict=True))
    require(np.all(np.diff(idx) == 1), "shard order")
    norm = normalize(f, v)
    return dict(
        index=idx,
        flux=f,
        ivar=v,
        overlap=m,
        diag=d,
        sig=s,
        included=norm.included,
        coverage=norm.valid_fraction,
        median=norm.scale,
    )


def load():
    contract()
    rows = eligible()
    groups = [[SimpleNamespace(**r._asdict()) for r in x.itertuples()] for _, x in rows.groupby("tile_id", sort=False)]
    base = root() / "cache"
    base.mkdir()
    stamps = []
    timing = {}
    start = time.monotonic()
    with ProcessPoolExecutor(8, mp_context=mp.get_context("spawn")) as pool:
        ref = block(groups[:128], None, "row", True)
        timing["serial"] = time.monotonic() - start
        for style in ["row", "array"]:
            t = time.monotonic()
            chunk = block(groups[:128], pool, style, True)
            timing[style] = time.monotonic() - t
            if not all(np.array_equal(ref[k], chunk[k], equal_nan=ref[k].dtype.kind == "f") for k in ref):
                require(style == "array", "parallel reference mismatch")
                style = "row"
                chunk = ref
                break
        print(
            "128-tile check",
            len(ref["index"]),
            timing,
            style,
            "projected read seconds",
            round(timing[style] * len(groups) / 128),
        )
        for i in range(0, len(groups), 128):
            if i:
                chunk = block(groups[i : i + 128], pool, style)
            p = base / f"shard{i // 128:03}.npz"
            np.savez(p, **chunk)
            receipt = dict(
                rows=len(chunk["index"]),
                ids=hashlib.sha256("\n".join(rows.row_uid.iloc[chunk["index"]]).encode()).hexdigest(),
                digest=sha(p),
                file=p.name,
            )
            stamps.append(receipt)
            p.with_suffix(".json").write_text(json.dumps(receipt))
            if i % 1024 == 0:
                print("complete", min(len(groups), i + 128), round(time.monotonic() - start, 2))
    emit(
        "cache.json",
        dict(
            shards=stamps,
            route=style,
            seconds=time.monotonic() - start,
            pilot=timing,
            workers=8,
            parity_rows=len(ref["index"]),
            source_bytes=int(rows.drop_duplicates("tile_id").size_bytes.sum()),
            cache_bytes=sum(f.stat().st_size for f in base.iterdir()),
        ),
    )


def arrays(rows):
    recv = json.loads((root() / "results/cache.json").read_text())
    out = {}
    count = 0
    for shard in recv["shards"]:
        p = root() / "cache" / shard["file"]
        require(sha(p) == shard["digest"] and shard == json.loads(p.with_suffix(".json").read_text()), "shard")
        with np.load(p) as z:
            ix = z["index"]
            require(
                np.array_equal(ix, np.arange(count, count + shard["rows"]))
                and hashlib.sha256("\n".join(rows.row_uid.iloc[ix]).encode()).hexdigest() == shard["ids"],
                "ordering",
            )
            for k in z.files:
                if k == "sig":
                    continue
                data = z[k]
                if k not in out:
                    out[k] = np.empty((len(rows), *data.shape[1:]), data.dtype)
                out[k][ix] = data
            count += len(ix)
    require(count == len(rows), "coverage")
    return out


if __name__ == "__main__":
    load()
