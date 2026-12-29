#!/usr/bin/env python3
# Script Name  : matched.py
# Description  : DESI QSO 07 offline qualification
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : See the qualification README.
"""Offline matched-copy calibration exercise. The receipt grants no release."""

import os
import resource
import shutil
import sys
import time
from pathlib import Path

from .custody import encode, fsync_directory, parse, sign, verify
from .runtime import HOME, qualify, require, sha
from .worker import initialize, load_sources


def publish(path, data):
    # Share the invented evidence with reviewers. An incomplete pair cannot verify.
    with path.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    fsync_directory(path.parent)


def usable_route(cell, validated_response, cut):
    # Fixture evidence cannot enable a real route. A missing local cut cannot be borrowed.
    return validated_response is True and cell["enabled"] is True and cut is not None


def attest(packet):
    from .local_study import RECIPE
    from .local_verify import verify_calibration

    require(packet["recipes"] == RECIPE and RECIPE["strength"] == [[2, 5], [6, 8]], "line law")
    require(len(packet["matches"]) == 6000 and len(packet["limits"]) == 120, "inventory")
    require(packet["cells"][-1]["enabled"] is False, "weak control")
    require([2, 5] in packet["cells"][1]["disabled_bins"], "999-reference scan")
    for c in packet["cells"]:
        require(c["attempted"] == 1000 and not usable_route(c, packet["real_route_available"], 0.0), "scope")
    return verify_calibration(packet, packet["sha256"])


def main(op, root):
    start = time.monotonic()
    src, pin, guard, run, historic, streams = initialize()
    from . import local_study

    qualify(pin)
    require(op in ("create", "verify") and root.absolute() == root.resolve(), "operation")
    path = root / "matched.json"
    if op == "create":
        root.mkdir()
        packet = local_study.exercise()
        commit = attest(packet)
        publish(path, encode(sign("scorer", packet)))
        publish(
            root / "witness.json",
            encode(
                sign(
                    "verifier",
                    dict(digest=commit, raw=sha(path), lock=sha(HOME / "sources.json"), scope="offline synthetic"),
                )
            ),
        )
    require({x.name for x in root.iterdir()} == {"matched.json", "witness.json"}, "extra file")
    streams.raw(root)
    signed = verify(parse((root / "witness.json").read_bytes()), "verifier")
    packet = verify(parse(path.read_bytes()), "scorer")
    commit = attest(packet)
    require(
        signed == dict(digest=commit, raw=sha(path), lock=sha(HOME / "sources.json"), scope="offline synthetic"),
        "witness",
    )
    require(
        src == load_sources()
        and guard.approved() == "871a2e066362175ee58a639d15efbca432f59cb8ebb5e60521fd2850702d4053",
        "source",
    )
    qualify(pin)
    usage = resource.getrusage(resource.RUSAGE_SELF)
    print(
        encode(
            dict(
                op=op,
                sha256=commit,
                seconds=time.monotonic() - start,
                peak_kib=usage.ru_maxrss,
                free_bytes=shutil.disk_usage(root).free,
                io_blocks=[usage.ru_inblock, usage.ru_oublock],
                bytes=sum(x.stat().st_size for x in root.iterdir()),
                cells=[[r["unprotected"], r["enabled"]] for r in packet["cells"]],
            )
        ).decode()
    )


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
