#!/usr/bin/env python3
# Script Name  : freeze.py
# Description  : DESI QSO 07 offline qualification
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : See the qualification README.
"""Synthetic 7.3 release inventory, source checks, support bounds and pricing."""

import math

import numpy as np

from .custody import digest, encode, sign, verify
from .runtime import HOME, require
from .streams import load


def permitted(table, metadata, chosen, held):
    """Admit by both identities before taking any array values, including on mixed pages."""
    from dqad_audit import full_cache, full_manifest

    rows = metadata.loc[chosen]
    full_manifest.admit(rows, metadata, held)
    positions = rows.offset.to_numpy()
    require(
        len(table) == len(metadata)
        and np.array_equal(metadata.offset.to_numpy(), np.arange(len(table)))
        and np.array_equal(table.column("target_id").to_numpy(), metadata.target_id.to_numpy()),
        "shifted source",
    )
    return full_cache.selected(table, positions.tolist(), "native")


def snapshot(path):
    st = path.stat(follow_symlinks=False)
    require(path.is_file() and path.resolve() == path.absolute() and st.st_nlink == 1, "untrusted member")
    return (str(path.resolve()), st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)


def source_pass(folder, expected, *, full, prior=None):
    """Bounded to an invented directory. Never discover or accept a survey path."""
    from .runtime import sha

    require(folder.name == "invented-inputs" and folder.is_dir() and not folder.is_symlink(), "fixture root")
    require(set(p.name for p in folder.iterdir()) == set(expected), "members")
    result = {}
    for name, (size, anchor) in expected.items():
        p = folder / name
        result[name] = before = snapshot(p)
        require(before[3] == size and (not full or sha(p) == anchor) and before == snapshot(p), "source drift")
    require(list(result) == sorted(result) and (prior is None or result == prior), "ordered metadata")
    return result


def batches(groups):
    require(groups and all(type(x) is int and x >= 0 for x in groups), "batch counts")
    return sum((x + 191) // 192 for x in groups)


def budget(hashes, walks, n, batch, fit, validation, fixed, cold, ram, disk):
    """Times are upper bounds in seconds. Unmeasured terms cannot silently become zero."""
    require(
        type(n) is int and n > 0 and all(type(xs) in (list, tuple) and len(xs) >= 2 for xs in (hashes, walks, batch)),
        "unpriced",
    )
    values = [*hashes, *walks, *batch, fit, validation, fixed, cold, ram, disk]
    require(all(type(v) in (int, float) and math.isfinite(v) and v > 0 for v in values), "unknown cost")
    subtotal = 2 * max(cold, *hashes) + 22 * max(walks) + n * max(batch) + 5 * (fit + validation) + fixed
    seconds = math.ceil(1.25 * subtotal)
    require(seconds <= 14400 and ram <= 32 * 2**30 and disk <= 24 * 2**30, "calibration capacity")
    return seconds


def fits(elapsed, remaining, ceiling):
    return (
        ceiling in (3600, 14400)
        and all(type(x) in (int, float) and math.isfinite(x) and x >= 0 for x in (elapsed, remaining))
        and elapsed < ceiling
        and elapsed + math.ceil(1.25 * remaining) <= ceiling
    )


def forecast(eligible, possible, reserved):
    require(type(eligible) is int and eligible >= 0 and type(reserved) is int and reserved >= 0, "support inputs")
    if possible is None:
        return dict(state="unknown", ceiling=eligible)
    require(type(possible) is int and 0 <= possible <= eligible, "impossible count")
    lower = max(0, possible - reserved)
    state = "impossible" if possible < 1000 else "guaranteed" if lower >= 1000 else "uncertain"
    return dict(state=state, ceiling=possible, floor=lower)


def frozen(binding):
    expected = {"source", "roles", "code", "runtime", "state", "forecast", "generator", "recipe", "oracles"}
    require(
        set(binding) == expected
        and all(type(v) is str and len(v) == 64 and all(c in "0123456789abcdef" for c in v) for v in binding.values()),
        "incomplete binding",
    )
    spec = load(HOME / "protocol.json")
    require(
        set(spec["screens"]) == {f"A{i}" for i in range(1, 9)} | {f"K{i}" for i in range(1, 7)} | {"Z1", "Z2"},
        "screen coverage",
    )
    require(len(spec["expected"]) == 7 and len(spec["C"]["truth"]) == 64, "missing gate")
    return sign("selector", dict(binding=binding, spec=spec, scope="fixture-readiness-only"))


def check_freeze(receipt, bindings):
    got = verify(receipt, "selector")
    require(encode(got) == encode(frozen(bindings)["body"]), "changed protocol")
    return digest(encode(receipt))
