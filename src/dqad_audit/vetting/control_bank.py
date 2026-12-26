#!/usr/bin/env python3
# Script Name  : control_bank.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""A small reproducible library of screen measurements, mixed across invented hosts.

Each validation identity has a matched pair. Synthetic observations reuse
profiles, so the resulting Wilson intervals test arithmetic only. They
cannot estimate sensitivity to any population of quasars.
"""

from functools import lru_cache

import numpy as np


@lru_cache(maxsize=1)
def _bank():
    from .instrument_cases import measure_pair

    cases = [measure_pair(i) for i in range(64)]
    return {name: np.asarray([pair[name] for pair in cases], dtype=float) for name in cases[0]}


def controls(screen, fold, development, validation):
    """Map every synthetic row to one fixed prototype independently of ranking."""
    bank = _bank()[screen]
    if bank.shape[1] != 2:
        raise ValueError("missing paired controls")

    def rows(idx):
        # Stable mapping across partitions, no live RNG or role-dependent thresholds.
        z = (np.asarray(idx, dtype=np.int64) * 104729 + fold * 53) % 10007
        return z % len(bank)

    dev = bank[rows(development)]
    held = bank[rows(validation)]
    return dev[:, 0], held[:, 0], held[:, 1]
