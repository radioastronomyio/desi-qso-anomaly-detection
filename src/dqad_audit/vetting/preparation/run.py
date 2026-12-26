#!/usr/bin/env python3
# Script Name  : run.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Offline CLI with one fresh output argument. No input argument or run discovery."""

import os
import resource
import shutil
import sys
from pathlib import Path
from time import monotonic, process_time


def offline(event, args):
    if event in {
        "socket.connect",
        "socket.bind",
        "socket.getaddrinfo",
        "socket.sendto",
        "os.system",
        "subprocess.Popen",
    }:
        raise PermissionError("offline")
    if event == "open" and isinstance(args[0], (bytes, str)):
        name = os.path.abspath(os.fsdecode(args[0]))
        if (
            name.startswith("/mnt/")
            or "/staging/" in name
            or "/atlas/" in name
            or "/2026-12-24-full-w2-pca/" in name
            or "/2026-10-05-w2-scoring/" in name
        ):
            raise PermissionError("observation boundary")


def environment():
    import numpy
    import pandas
    import pyarrow
    import pytest
    import scipy

    actual = [
        sys.version.split()[0],
        numpy.__version__,
        pandas.__version__,
        scipy.__version__,
        pyarrow.__version__,
        pytest.__version__,
    ]
    if actual != ["3.14.4", "2.5.4", "3.0.6", "1.18.1", "26.0.0", "9.1.1"] or not __debug__:
        raise RuntimeError("runtime drift")
    return actual


def run(root):
    import numpy as np

    from . import bind, controls, guard, schedule, trial_run, witness
    from .custody import Vault
    from .fixtures import check, encode, pack
    from .state import Heartbeat

    start, clock = monotonic(), process_time()
    vault = Vault(root)
    snapshots = {}
    stage_start = {}
    # First-unit extrapolations. Until a family is measured, reserve 300 s
    # for the still-unobserved challenge. Never treat these as live ceilings.

    def note(stage, done, total):
        if stage in snapshots:
            return
        elapsed = monotonic() - start
        before = stage_start.get(stage, 0.0)
        projected = before + (elapsed - before) * total / done
        if stage == "native":
            projected = before + (elapsed - before) * 5 * total / done
        if stage in ("native", "fold"):
            projected += 300
        snapshots[stage] = dict(
            seconds=elapsed,
            cpu_seconds=process_time() - clock,
            peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            bytes=sum(p.stat().st_size for p in vault.root.rglob("*") if p.is_file()),
            free_bytes=shutil.disk_usage(vault.root).free,
            completed=done,
            planned=total,
            projected_seconds=projected,
        )

    def progress(stage, done, total):
        note(stage, done, total)
        if stage == "family":
            pulse.completed(done)

    runtime = environment()
    source = guard.approved()
    with Heartbeat(vault) as pulse, guard.guarded():
        note("start", 1, 1)
        p = bind.build()
        pin = schedule.freeze(p.source.anchor)
        vault.put(
            "selector",
            "audit",
            "freeze.json",
            encode(
                dict(
                    invented=True,
                    pin=pin,
                    anchor=p.source.anchor,
                    source=source,
                    versions=runtime,
                    rules=schedule.RULES,
                    future=schedule.FUTURE,
                )
            ),
        )
        keys = schedule.test_keys(pin)
        vault.put("selector", "keys", "test.json", encode(dict(keys=keys, signature="INVENTED-06-MANIFEST")))
        s = schedule.seal(p, pin, keys)
        s.verify(pin)
        vault.put("selector", "audit", "schedule.json", encode(dict(body=s.body(), commitment=s.commitment)))
        names = sorted(s.pools)
        selected = {role + "_uids": np.asarray(p.full.row_uid.loc[s.pools[role]].tolist(), dtype=str) for role in names}
        vault.put("selector", "audit", "pools.npz", pack(**s.pools, **selected))
        stored = {name + "_" + str(i): value for name, plan in s.geometry.items() for i, value in enumerate(plan)}
        vault.put(
            "selector", "audit", "draws.npz", pack(plants=s.plants, audit=s.audit, bootstrap=s.bootstrap, **stored)
        )
        stage_start["native"] = stage_start["fold"] = monotonic() - start
        cal = controls.validate(p, s, progress)
        cal.verify(s.commitment)
        vault.put(
            "measurement", "audit", "thresholds.json", encode(dict(cuts=cal.cuts, audit=cal.audit, seal=cal.seal))
        )
        case = witness.exercise(p, s, cal)
        vault.put("measurement", "audit", "witness.json", encode(case))
        stage_start["family"] = monotonic() - start
        result, ledger = trial_run.challenge(p, s, cal, progress)
        vault.put("measurement", "audit", "challenge.json", encode(result))
        vault.put("measurement", "audit", "ledger.parquet", ledger.to_parquet(index=False))
        bind.verify(p.source)
        check(schedule.freeze(p.source.anchor) == pin, "after pins")
        cal.verify(s.commitment)
        s.verify(pin)
        vault.put(
            "audit",
            "audit",
            "after.json",
            encode(
                dict(
                    pin=pin,
                    anchor=p.source.anchor,
                    schedule=s.commitment,
                    thresholds=cal.seal,
                    attempts=len(ledger),
                    shams=len(s.pools["hosts"]),
                )
            ),
        )
        note("end", 15, 15)
        vault.put("audit", "audit", "resources.json", encode(snapshots))
        vault.seal()
    vault.project()


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Supply one fresh synthetic output directory")
    sys.addaudithook(offline)
    run(Path(sys.argv[1]))


if __name__ == "__main__":
    main()
