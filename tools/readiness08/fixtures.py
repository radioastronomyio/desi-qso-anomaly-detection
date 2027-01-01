# Script Name  : fixtures.py
# Description  : DESI QSO synthetic readiness
# Repository   : desi-qso-anomaly-detection
# Author       : GPT (coordinator acceptance) for radioastronomyio
# Created      : 2027-01-01
# Usage        : See the adjacent README.
"""Translate the frozen 07 inventory for comparison after native verification.

Suite 06 measures resources and signs an envelope. Those files differ even
when every scientific value is identical. Require the sealed worker to verify
the full envelope before projecting the deterministic subset here.
"""

import hashlib
import json
from pathlib import Path

REFERENCE_SHA = "5cc3d4468609fef8facbaf904f61abe8537aa5d3bfa5910f146c7129b87b2f91"


def _records(files):
    # The logical path is relative to a verified payload. Access policy is
    # determined by the private delegate, independently of scientific content.
    return [dict(path="/" + name, sha256=sha, mode="0o444") for name, sha in sorted(files.items())]


def reference():
    """Read the committed reference only. The trial cannot supply its own."""
    path = Path(__file__).resolve().parents[2] / "src/dqad_qualification/reference.json"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != REFERENCE_SHA:
        raise ValueError("reference pin")
    return {s: dict(files=_records(v["files"])) for s, v in json.loads(raw).items()}


def checked_snapshot(root, suite, native_verify):
    """Require independent, successful native revalidation of this exact root.

    The delegate runs the pinned 'verify' command and validates the receipt,
    CPU evidence, timing and typed streams. Its return value is the receipt
    digest. No names in the payload are used to select a different verifier.
    """
    root = Path(root)
    if root.resolve() != root or {p.name for p in root.iterdir()} != {"payload", "receipt.json"}:
        raise ValueError("unexpected envelope")
    receipt = root / "receipt.json"
    if receipt.is_symlink() or not receipt.is_file():
        raise ValueError("invalid receipt")
    before = hashlib.sha256(receipt.read_bytes()).hexdigest()
    pins = reference()[suite]["files"]
    # The variable envelope has a closed name set too, even on an empty scan.
    extra = (
        {
            "audit/resources.json",
            "audit/manifest.json",
            "audit/signature",
            "keys/test.json",
            "operations/state.json",
            "status/mock.json",
        }
        if suite == "06"
        else set()
    )
    expected = {p["path"][1:] for p in pins}
    parent = root / "payload"
    if not parent.is_dir() or parent.is_symlink():
        raise ValueError("invalid payload root")
    files = {}
    for path in parent.rglob("*"):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError("invalid payload entry")
        if path.is_file():
            files[path.relative_to(parent).as_posix()] = path
    if set(files) != expected | extra:
        raise ValueError("unlisted or missing evidence")
    if native_verify(root, suite) != before or hashlib.sha256(receipt.read_bytes()).hexdigest() != before:
        raise ValueError("native verification missing or changed")
    values = {}
    for name in expected:
        with files[name].open("rb") as stream:
            values[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    records = _records(values)
    if records != pins:
        raise ValueError("fixture content drift")
    return [dict(row, link=False) for row in records]
