#!/usr/bin/env python3
# Script Name  : test_run.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Audit hook controls, replay after an interrupted fixture and alias failures."""

import pytest

from . import run, schedule
from .custody import Vault
from .fixtures import encode
from .guard import guarded


def test_offline():
    for event in ("socket.connect", "socket.sendto", "subprocess.Popen"):
        with pytest.raises(PermissionError):
            run.offline(event, ())
    with pytest.raises(PermissionError):
        run.offline("open", ("/mnt/forbidden",))
    assert len(run.environment()) == 6


def test_interrupt(tmp_path):
    pin = schedule.freeze("a" * 64)
    checks = []
    for j in range(2):
        v = Vault(tmp_path / str(j))
        with guarded():
            f = schedule.Factory(pin, schedule.test_keys(pin))
            draw = schedule.indices(f)
            raw = encode([list(f.records.values()), draw.tolist()])
        v.put("selector", "audit", "schedule.json", raw)
        checks.append(raw)
        with pytest.raises(ValueError):
            v.project()
    assert checks[0] == checks[1]
    with pytest.raises(FileExistsError):
        Vault(tmp_path / "0")
