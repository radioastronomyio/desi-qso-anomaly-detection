#!/usr/bin/env python3
# Script Name  : custody.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Disposable role simulation. No credentials or actual reader transport."""

import hmac
import json
import os
from pathlib import Path

from .. import receipt
from .fixtures import check, digest, encode

CANONICAL = (
    "freeze.json",
    "schedule.json",
    "pools.npz",
    "draws.npz",
    "thresholds.json",
    "witness.json",
    "challenge.json",
    "ledger.parquet",
    "after.json",
)
PRIVATE = (*CANONICAL, "resources.json")
GRANTS = {
    "selector": {"audit": ("freeze.json", "schedule.json", "pools.npz", "draws.npz"), "keys": ("test.json",)},
    "measurement": {"audit": ("thresholds.json", "witness.json", "challenge.json", "ledger.parquet")},
    "audit": {"audit": ("resources.json", "after.json", "manifest.json", "signature")},
    "status": {"status": ("mock.json",)},
    "operations": {"operations": ("state.json",)},
}


def pairs(items):
    obj = dict(items)
    check(len(obj) == len(items), "duplicate key")
    return obj


def parse(data):
    return json.loads(data, object_pairs_hook=pairs)


def status_bytes(obj):
    receipt.validate(obj)
    check(
        all(type(k) is str for k in obj) and all(type(k) is str for child in obj.values() for k in child),
        "nested schema",
    )
    return encode(obj)


def log_event(value):
    check(type(value) is str and value in ("prepared", "running", "sealed", "failed"), "private log")
    return value


def safe(path):
    check(path.absolute() == path.resolve() and not path.is_symlink(), "linked destination")
    if path.exists() and path.is_file():
        check(path.stat().st_nlink == 1, "linked file")
    return path


def checked_write(path, data):
    with safe(path).open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    check(safe(path).read_bytes() == data, "corrupt write")


class Vault:
    def __init__(self, root):
        self.root = safe(Path(root))
        self.root.mkdir()
        for name in ("audit", "status", "operations", "keys"):
            (self.root / name).mkdir()
        self.verified = False

    def put(self, role, channel, name, data):
        check(name in GRANTS[role].get(channel, ()), "role denied")
        path = safe(self.root / channel / name)
        if channel == "operations":
            from .state import validate

            validate(parse(data))
        elif channel == "status":
            check(not any(path.parent.iterdir()), "status sink not empty")
            check(self.verified and data == status_bytes(parse(data)), "unverified receipt")
            self.verify()
        else:
            checked_write(path, data)
            return
        staged = path.with_suffix(".pending")
        checked_write(staged, data)
        if channel == "status":
            # Publish without overwrite only after readback and verification.
            check(not path.exists(), "repeated status")
            os.link(staged, path)
            staged.unlink()
        else:
            os.replace(staged, path)

    def read(self, role, channel, name):
        if role == "audit":
            check(channel in ("audit", "keys"), "role denied")
        else:
            check(name in GRANTS[role].get(channel, ()), "role denied")
        check(Path(name).name == name, "path")
        return safe(self.root / channel / name).read_bytes()

    def manifest(self):
        return {n: digest(self.read("audit", "audit", n)) for n in PRIVATE}

    def signature(self, manifest):
        key = parse(self.read("audit", "keys", "test.json"))["signature"]
        check(key == "INVENTED-06-MANIFEST", "credential")
        return hmac.digest(key.encode(), manifest, "sha256")

    def seal(self):
        check({p.name for p in safe(self.root / "audit").iterdir()} == set(PRIVATE), "incomplete audit")
        manifest = encode(self.manifest())
        self.put("audit", "audit", "manifest.json", manifest)
        self.put("audit", "audit", "signature", self.signature(manifest))
        self.verify()
        self.verified = True

    def verify(self):
        check(
            {p.name for p in safe(self.root / "audit").iterdir()} == set(PRIVATE) | {"signature", "manifest.json"},
            "unexpected boundary",
        )
        manifest = self.read("audit", "audit", "manifest.json")
        check(
            manifest == encode(self.manifest())
            and hmac.compare_digest(self.signature(manifest), self.read("audit", "audit", "signature")),
            "private integrity",
        )

    def project(self):
        self.put("status", "status", "mock.json", status_bytes(receipt.reader(True)))
