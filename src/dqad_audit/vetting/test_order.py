#!/usr/bin/env python3
# Script Name  : test_order.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Canonical insertion-order invariance for the audit.json export."""

import hashlib

import numpy as np

from .export import write_packet
from .receipt import reader


def test_canonical_order(tmp_path):
    internal = {"zeta": np.float64(2.5), "alpha": np.arange(3), "mid": np.bool_(True)}
    reader_dict = reader(True)
    left_root = tmp_path / "left"
    right_root = tmp_path / "right"
    left = write_packet(left_root, internal, reader_dict)
    right = write_packet(
        right_root,
        dict(reversed(list(internal.items()))),
        dict(reversed(list(reader_dict.items()))),
    )
    left_bytes = (left_root / "audit.json").read_bytes()
    right_bytes = (right_root / "audit.json").read_bytes()
    assert left_bytes == right_bytes
    assert left["audit.json"] == hashlib.sha256(left_bytes).hexdigest()
    assert left == right
