#!/usr/bin/env python3
# Script Name  : test_export.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""The reader view is independent of paths, formatting, and dictionary insertion order."""

import json

import numpy as np
import pytest

from .export import write_packet
from .receipt import reader


def test_canonical_packet(tmp_path):
    a = tmp_path / "a"
    b = tmp_path / "b"
    left = {"thing": np.int64(3), "test": np.array([1.0, 2.0])}
    right = dict(test=[1.0, 2.0], thing=3)
    ok = reader(True)
    assert write_packet(a, left, ok) == write_packet(b, right, ok)
    for name in ("audit.json", "receipt.json", "SHA256SUMS"):
        assert (a / name).read_bytes() == (b / name).read_bytes()
    assert json.loads((a / "receipt.json").read_text()) == ok
    with pytest.raises((OSError, ValueError)):
        write_packet(a, {}, ok)
    with pytest.raises(ValueError):
        write_packet(tmp_path / "bad", {"x": np.nan}, ok)
    with pytest.raises(ValueError):
        write_packet(tmp_path / "leak", {}, dict(ok, rows=0))
