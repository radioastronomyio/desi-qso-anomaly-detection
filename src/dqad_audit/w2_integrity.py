"""W2 read-only reference checks, used before replay and at closeout.

Only the six W2 file hashes and metadata leave this module. The ordered
digest table stays on the compute host and includes no spectrum content.
"""

import hashlib
import json
import os
import platform
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path

import pandas as pd

SELECTION = "229e16debf3688edb3799876e5424d7050a49f3dfa55928ca2995bb2b56cc997"
PINNED = ("selection.csv", "arrays.npz", "model.npz", "predictions.npz", "scores.csv", "diagnostics.json")
MANIFESTS = ("qso_file_manifest_v1.parquet", "qso_object_manifest_v1.parquet", "manifest_provenance.json")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(path, data):
    body = json.dumps(data, sort_keys=True, allow_nan=False, indent=2) + "\n"
    with path.open("x") as f:
        f.write(body)
        f.flush()
        os.fsync(f.fileno())


def pins(run, manifests):
    prior = json.loads((run.parent / "review-fixes/run-01-before.json").read_text())
    prov = json.loads((run / "provenance.json").read_text())
    digests = {}
    for name in PINNED:
        p = run / ("W2-" + name)
        digests[p.name] = sha(p)
        require(digests[p.name] == prior["run-01/" + p.name]["sha256"], "W2 reference drift: " + name)
    require(digests["W2-selection.csv"] == SELECTION, "selection")
    manifest = {k: sha(manifests / k) for k in MANIFESTS}
    require(manifest == prov["manifest_sha256"], "manifest drift")
    packages = {k: version(k) for k in prov["packages"]}
    require(packages == prov["packages"] and platform.python_version() == prov["python"] == "3.12.3", "environment")
    require(
        all(os.environ[k] == "2" for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS")), "threads"
    )
    for name in ("corpus-after.parquet", "provenance.json"):
        require(sha(run / name) == prior["run-01/" + name]["sha256"], "provenance drift")
    return dict(files=digests, manifests=manifest, versions=packages, python=platform.python_version())


def inventory(run, manifests, corpus, out, phase):
    require(phase in ("before", "after"), "phase")
    receipt = pins(run, manifests)
    table = out / (phase + ".tsv")
    snap = pd.read_parquet(run / "corpus-after.parquet").sort_values("path")
    paths = set(snap.path)
    indexed = pd.read_parquet(manifests / MANIFESTS[0], columns=["path"])
    require(len(paths) == len(snap) == len(indexed) == 10793 and paths == set(indexed.path), "corpus paths")
    require(paths == {str(p) for p in corpus.glob("tile_*/qso_data_TILE*.parquet")}, "filesystem paths")

    def line(row):
        path = Path(row.path)
        require(path.resolve().is_relative_to(corpus.resolve()) and not path.is_symlink(), "escaped path")
        stat = path.stat()
        require((stat.st_size, stat.st_mtime_ns) == (row.size_bytes, row.mtime_ns), "snapshot drift")
        digest = sha(path)
        end = path.stat()
        require(
            (stat.st_ino, stat.st_size, stat.st_mtime_ns) == (end.st_ino, end.st_size, end.st_mtime_ns),
            "write during read",
        )
        return f"{row.path}\t{row.size_bytes}\t{digest}\n"

    with table.open("x") as f, ThreadPoolExecutor(max_workers=4) as pool:
        for i, entry in enumerate(pool.map(line, snap.itertuples(index=False)), 1):
            f.write(entry)
            if i % 2000 == 0:
                print(phase, i, flush=True)
    receipt.update(count=len(paths), bytes=int(snap.size_bytes.sum()), table_sha256=sha(table))
    if phase == "after":
        require(
            receipt == json.loads((out / "before.json").read_text()) and sha(out / "before.tsv") == sha(table),
            "closeout drift",
        )
    save(out / (phase + ".json"), receipt)
