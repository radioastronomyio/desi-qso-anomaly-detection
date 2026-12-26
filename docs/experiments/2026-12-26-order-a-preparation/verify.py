#!/usr/bin/env python3
# Script Name  : verify.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Read-only verifier. Recompute source and draw evidence without scoring."""

import argparse
import ast
import csv
import hashlib
import hmac
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODULES = ROOT / "src/dqad_audit"
PACKAGE = MODULES / "vetting/preparation"
SPEC = "c738842de30534d7eba019c7c090a63c225bd2ac1ef608a0cf930d51a1fde3a9"
# Independently derived from the pinned design text, never the editable table.
COVERAGE = "e42c0f235cb9774eaf45db8f539fedbed9baa4095a32c2c505b6395fcdbf5f74"
CANONICAL = {
    "freeze.json",
    "schedule.json",
    "pools.npz",
    "draws.npz",
    "thresholds.json",
    "witness.json",
    "challenge.json",
    "ledger.parquet",
    "after.json",
}


def need(condition, label):
    if not condition:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def raw(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def file_hash(path):
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1, "linked file")
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def coverage(record):
    need(sha(raw(record)) == COVERAGE, "missing or changed clause")


def source(data):
    need(sha(data) == SPEC, "wrong governing document")
    lines = data.decode().splitlines()
    record = []
    for n in [*range(25, 123), 145]:
        parts = re.split(r"(?<=[.;]) +(?=[A-Za-z0-9*])", lines[n - 1])
        record.extend([n, j, sha(clause.encode())] for j, clause in enumerate(parts, 1))
    coverage(record)


def matrix():
    with (HERE / "traceability.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    ids = []
    for row in rows:
        need(row["source_sha256"] == SPEC and row["subject"], "matrix anchor")
        ids.append([int(row["line"]), int(row["clause"]), row["clause_sha256"]])
        if row["deferred_owner"]:
            need(row["deferred"] and not row["code"], "owner")
            continue
        need(row["mutation"], "empty mutation")
        for item in ("code", "test"):
            name, member = row[item].rsplit(".", 1)
            path = (PACKAGE / (name + ".py")).resolve()
            need(path.is_relative_to(MODULES) and path.is_file(), "path")
            tree = ast.parse(path.read_bytes())
            need(member in [n.name for n in tree.body if isinstance(n, (ast.ClassDef, ast.FunctionDef))], "symbol")
    coverage(ids)
    # Simulate deletion from both an internal rule list and the matrix.
    mutant = ids[:50] + ids[51:]
    try:
        coverage(mutant)
    except ValueError:
        return len(ids)
    raise ValueError("joint omission accepted")


def manifest(root):
    need(root.absolute() == root.resolve(), "linked attempt")
    audit = root / "audit"
    need({p.name for p in audit.iterdir()} == CANONICAL | {"resources.json", "signature", "manifest.json"}, "inventory")
    expected = {name: file_hash(audit / name) for name in CANONICAL | {"resources.json"}}
    need(raw(expected) == (audit / "manifest.json").read_bytes(), "private manifest")
    test = hmac.digest(b"INVENTED-06-MANIFEST", raw(expected), "sha256")
    need(hmac.compare_digest(test, (audit / "signature").read_bytes()), "signature")
    need(
        (root / "status/mock.json").read_bytes()
        == raw(dict(result=dict(status="complete"), capability=dict(promotion_possible="no"))),
        "unexpected projection",
    )
    state = json.loads((root / "operations/state.json").read_text())
    need(
        state["state"] == "sealed" and state["completed"] == 15 and state["verified"] == state["produced"] == 0, "state"
    )
    expected.pop("resources.json")
    return expected


def words(label, context, ids, count):
    """Independent vector derivation. Never import the production stream factory."""
    import numpy as np

    key = "INVENTED-06-" + label
    record = ["invented-shake256-v1", label, context, sha(raw(ids)), sha(key.encode()), count]
    return np.frombuffer(hashlib.shake_256(raw([key, record])).digest(count * 8), dtype="<u8")


def ordered(label, context, ids):
    ids = sorted(ids)
    draws = words(label, context, ids, len(ids))
    return [uid for _, uid in sorted((sha(raw([uid, int(draw)])), uid) for uid, draw in zip(ids, draws, strict=True))]


def population():
    """Reconstruct the eligible UID order, known boundary rows and independent panel."""
    import numpy as np

    tiles = sorted([*range(6875), *range(7000, 7720)], key=lambda t: sha(f"fiction-{t:05}".encode()))
    groups = {k: [] for k in range(5)}
    index = {}
    previous = set()
    for t in tiles:
        tile = f"fiction-{t:05}"
        ids = []
        for j in range(16 if t < 7000 else 48):
            if t >= 7000 and ((t - 7000) * 48 + j >= 34523 or (t < 7192 and j == 2)):
                continue
            uid = f"{tile}:{j}"
            if t < 7000:
                groups[t % 5].append(uid)
                ids.append(uid)
            index[uid] = len(index)
        if ids:
            previous.add(
                (
                    t % 5,
                    sha(("dqad02-panel-v1|" + tile).encode()),
                    min(ids, key=lambda u: sha(("dqad02-host-v1|" + u).encode())),
                )
            )
    need(len(index) == 144331, "eligible offsets")
    removed = set(groups[0][:1780])
    for k in range(5):
        removed.update(uid for _, uid in sorted((h, u) for fold, h, u in previous if fold == k)[:1152])
    raw_snr = {uid: 8 + (j * 71 % 24001) / 1000 for uid, j in index.items()}
    raw_snr.update(dict.fromkeys(groups[0][:1780], 20.0))
    pool = {}
    for k in range(5):
        snr = [raw_snr[uid] for g in groups if g not in (k, (k + 1) % 5) for uid in groups[g]]
        a, b = np.quantile(snr, [1 / 3, 2 / 3])
        for uid in groups[k]:
            if uid not in removed:
                pool[uid] = int(raw_snr[uid] >= a) + int(raw_snr[uid] >= b)
    return pool, index


def replay(root):
    import numpy as np

    audit = root / "audit"
    data = json.loads((audit / "schedule.json").read_text())
    need(sha(raw(data["body"])) == data["commitment"], "commitment")
    _, _, files, roles, families, _ = data["body"]
    pool, index = population()
    hosts = ordered("hosts", "objects", pool)[:5760]
    for uid in hosts:
        pool.pop(uid)
    expected = dict(hosts=hosts, reader=[], validation=[])
    for g in range(3):
        chosen = ordered("controls", str(g), [u for u in pool if pool[u] == g])[:2000]
        half = ordered("split", str(g), chosen)
        expected["reader"].extend(half[:1000])
        expected["validation"].extend(half[1000:])
    with np.load(audit / "pools.npz") as selection:
        for role in roles:
            need(expected[role] == selection[role + "_uids"].tolist(), "selected UID")
            need([index[u] for u in expected[role]] == selection[role].tolist(), "selected index")
    with np.load(audit / "draws.npz") as draws:
        attempts = words("audit", "attempts", list(range(259200)), 259200)
        need(np.array_equal(draws["audit"], np.lexsort((np.arange(259200), attempts))[:2592]), "audit sample")
        n = len(files)
        need(files == sorted({u.split(":")[0] for u in hosts}), "files")
        bootstrap = words("bootstrap", "files", files, 2000 * n + 64)
        bound = (2**64 // n) * n
        if bound < 2**64:
            bootstrap = bootstrap[bootstrap < bound]
        need(np.array_equal(bootstrap[: 2000 * n] % n, draws["bootstrap"].ravel()), "whole-file draws")
        need(np.array_equal(words("plants", "validation", expected["validation"], 3000), draws["plants"]), "plants")
        for family in families:
            u = (words("geometry", family, hosts, 129 * len(hosts)) >> 11).reshape(-1, 129) / 2**53
            need(np.array_equal(np.where(u[:, 0] < 0.5, -1, 1), draws[family + "_2"]), "geometry signs")
            touched = draws[family + "_1"]
            if family in families[:6]:
                geometry(hosts, index, family, u, draws[family + "_3"], touched)
            need(
                np.array_equal(
                    touched.sum(axis=0),
                    json.loads((audit / "challenge.json").read_text())["histogram"][family]["histogram"],
                ),
                "placements",
            )


def geometry(hosts, index, name, u, counts, touched):
    """Check continuous intersection at every primary proposal, including rejections."""
    import numpy as np

    edges = np.arange(1440, 3561, 4)
    forbidden = np.zeros(530, bool)
    for a, b in (
        (1480, 1532),
        (1440, 1476),
        (1580, 1616),
        (1888, 1932),
        (1836, 1868),
        (1952, 1984),
        (2788, 2812),
        (2752, 2776),
        (2824, 2848),
        (3000, 3320),
        (1680, 1800),
    ):
        forbidden |= (edges[:-1] < b) & (edges[1:] > a)
    for i, uid in enumerate(hosts):
        tile, offset = uid.split(":")
        z = 1.5 + ((int(tile[-5:]) * 16 + int(offset)) % 239) / 1000
        for j in range(1, 65 if name != "plateau" else 2):
            a, b = u[i, 2 * j - 1 : 2 * j + 1]
            if name == "plateau":
                intervals = [(2250, 2650)]
            elif name == "doublet":
                ratio = (1 + a * z) / (1 + z)
                intervals = [(c * ratio - 3 * 1.6, c * ratio + 3 * 1.6) for c in (2796, 2803)]
            else:
                center = 1549 if name == "core" else 1440 + 2120 * a
                width = 2 + 2 * a if name == "core" else 1.5 + 2.5 * b if name == "narrow" else 8 + 20 * b
                intervals = [(center - 3 * width, center + 3 * width)]
            bins = np.logical_or.reduce([(edges[:-1] < hi) & (edges[1:] > lo) for lo, hi in intervals])
            if (
                all(1440 <= a and b <= 3560 for a, b in intervals)
                and not (forbidden & bins).any()
                and not bins[300 + index[uid] % 200]
            ):
                need(np.array_equal(bins, touched[i]) and counts[i] == j, "wrong placement")
                break
        else:
            need(not touched[i].any(), "unplaceable")


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--source-stdin", action="store_true")
    args.add_argument("--roots", type=Path, nargs=2)
    opts = args.parse_args()
    if opts.source_stdin:
        source(sys.stdin.buffer.read())
    count = matrix()
    pins = {str(p.relative_to(MODULES)): file_hash(p) for p in MODULES.rglob("*.py")}
    need(pins == json.loads((PACKAGE / "sources.json").read_text()), "source drift")
    checks = {name: h for h, name in (row.split("  ", 1) for row in (HERE / "SHA256SUMS").read_text().splitlines())}
    need(
        set(checks) == {p.name for p in HERE.iterdir() if p.is_file() and p.name != "SHA256SUMS"}, "evidence inventory"
    )
    for name, value in checks.items():
        need(file_hash(HERE / name) == value, "altered evidence")
    evidence = json.loads((HERE / "aggregate.json").read_text())
    need(sha(raw(pins)) == evidence["source"], "source pin")
    if opts.roots:
        first, second = opts.roots
        need(first.resolve() != second.resolve(), "duplicate attempt")
        need(manifest(first) == manifest(second) == evidence["canonical"], "different attempts")
        replay(first)
    print(f"{count} indexed clauses, source lock and {len(checks)} files verified")


if __name__ == "__main__":
    main()
