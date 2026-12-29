#!/usr/bin/env python3
# Script Name  : worker.py
# Description  : DESI QSO 07 offline qualification
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : See the qualification README.
"""One isolated synthetic execution or independent, read-only root check."""

import hmac
import json
import os
import resource
import shutil
import sys
import time
from pathlib import Path

from .runtime import (
    HOME,
    cpu_evidence,
    encoded,
    full_pin,
    inventory,
    qualify,
    require,
    sha,
)

MARK = b"INVENTED-DESI07-INTEGRITY-NOT-A-REAL-CREDENTIAL"


def load_sources():
    pins = json.loads((HOME / "sources.json").read_bytes())
    require(inventory() == pins, "source drift")
    core = json.loads((HOME / "execution.json").read_bytes())
    require(all(pins.get(k) == v for k, v in core.items()), "frozen worker closure")
    return sha(HOME / "execution.json")


def record(payload):
    return dict(body=payload, signature=hmac.digest(MARK, encoded(payload), "sha256").hex())


def verify_record(value):
    require(
        set(value) == {"body", "signature"}
        and hmac.compare_digest(record(value["body"])["signature"], value["signature"]),
        "unsigned or changed evidence",
    )
    return value["body"]


def initialize():
    require(sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.optimize, "fresh isolated Python required")
    require(not any(k in sys.modules for k in ("numpy", "scipy", "pandas", "pyarrow", "dqad_audit")), "early import")
    require(sys.getprofile() is None and sys.gettrace() is None, "worker callback")
    source = load_sources()
    pins = json.loads((HOME / "environment.json").read_bytes())
    qualify(pins)
    require(full_pin() == pins, "wheel provenance")
    from dqad_audit.vetting.preparation import guard, run

    from . import historic, streams

    run.environment()
    require(guard.approved() == "871a2e066362175ee58a639d15efbca432f59cb8ebb5e60521fd2850702d4053", "06 pin")
    sys.addaudithook(run.offline)
    return source, pins, guard, run, historic, streams


def main(mode, suite, path):
    start = time.monotonic()
    src, pin, guard, run, historic, streams = initialize()
    require(mode in ("create", "verify") and suite in ("06", "07"), "invocation")
    root = Path(path).absolute()
    require(root.resolve() == root, "redirected root")
    if suite == "07":
        from . import population
    qualify(pin)
    if mode == "create":
        root.mkdir()
    else:
        require({p.name for p in root.iterdir()} == {"payload", "receipt.json"}, "envelope")
        r = verify_record(streams.load(root / "receipt.json"))
        require(
            r["suite"] == suite and r["sources"] == src and r["runtime"] == sha(HOME / "environment.json"), "identity"
        )
    out = root / "payload"
    if mode == "create":
        if suite == "06":
            run.run(out)
        else:
            with guard.guarded():
                population.produce(out)
    if suite == "06":
        files = historic.native(out)
        base, names = out / "audit", streams.SIX
    else:
        files = streams.raw(out)
        base, names = out, streams.SEVEN
        require(set(files) == set(names) | {"signature", "manifest.json"}, "N1 files")
        if mode == "verify":
            with guard.guarded():
                population.verify(out)
    science = (streams.fingerprint if mode == "create" else streams.readback)(base, names)
    require(
        src == load_sources()
        and guard.approved() == "871a2e066362175ee58a639d15efbca432f59cb8ebb5e60521fd2850702d4053",
        "changed source",
    )
    qualify(pin)
    usage = resource.getrusage(resource.RUSAGE_SELF)
    metrics = dict(
        seconds=time.monotonic() - start,
        cpu_s=usage.ru_utime + usage.ru_stime,
        peak_kib=usage.ru_maxrss,
        free_bytes=shutil.disk_usage(root).free,
        bytes=sum((out / n).stat().st_size for n in files),
        io_blocks=[usage.ru_inblock, usage.ru_oublock],
    )
    evidence = dict(suite=suite, sources=src, runtime=sha(HOME / "environment.json"), files=files, science=science)
    if mode == "create":
        value = record(dict(**evidence, resources=metrics, cpu=cpu_evidence()))
        with (root / "receipt.json").open("xb") as f:
            f.write(encoded(value))
            f.flush()
            os.fsync(f.fileno())
        require(streams.load(root / "receipt.json") == value, "receipt readback")
    else:
        require(
            set(r) == set(evidence) | {"resources", "cpu"} and all(r[k] == v for k, v in evidence.items()),
            "root readback",
        )
        require(r["cpu"] and r["resources"]["bytes"] == metrics["bytes"], "missing provenance")
    print(encoded(dict(mode=mode, suite=suite, sha256=science, metrics=metrics)).decode())
