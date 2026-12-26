#!/usr/bin/env python3
# Script Name  : export.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Canonical, deterministic export of synthetic vetting audit packets."""

import hashlib
import json
import math

import numpy as np

from .receipt import validate


def _clean(value):
    if isinstance(value, np.ndarray):
        return _clean(value.tolist())
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value]
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        value = float(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("nonfinite float in packet")
        return value
    if isinstance(value, (bool, int, str)) or value is None:
        return value
    if isinstance(value, dict):
        if not all(isinstance(k, str) for k in value):
            raise TypeError("dict keys must be strings")
        return {k: _clean(v) for k, v in value.items()}
    raise TypeError(f"unsupported value type: {type(value)!r}")


def _dump(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def _write(root, name, payload):
    with (root / name).open("xb") as handle:
        handle.write(payload)
    return hashlib.sha256(payload).hexdigest()


def write_packet(output_directory, internal_dict, reader_dict):
    validate(reader_dict)
    root = output_directory
    if root.exists() or not root.parent.is_dir():
        raise FileExistsError(f"output must be a fresh child of an existing root: {root}")
    payload = _dump(_clean(internal_dict))
    root.mkdir()
    audit = _write(root, "audit.json", payload)
    receipt = _write(root, "receipt.json", _dump(_clean(reader_dict)))
    pairs = sorted([("audit.json", audit), ("receipt.json", receipt)])
    sums = "".join(f"{digest}  {name}\n" for name, digest in pairs)
    sums_digest = _write(root, "SHA256SUMS", sums.encode("utf-8"))
    return {"audit.json": audit, "receipt.json": receipt, "SHA256SUMS": sums_digest}
