#!/usr/bin/env python3
# Script Name  : test_tie_replay.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Cross-check toy tie positions through the frozen Spec 02 ranking path."""

import numpy as np

from ..full_keys import orders
from .toy_corpus import CDF_FIELDS, build_corpus, rebind
from .toy_score import scored_rows, toy_spectra


def test_numeric_ties_are_not_necessarily_adjacent():
    c = build_corpus()
    rows, _ = scored_rows(c, *toy_spectra(c))
    c = rebind(c, rows)
    cols = ["V0", "Z", *CDF_FIELDS]
    for name, expected in {"B": (95, 1436), "V3": (101, 1436), "V0": (101, 1436)}.items():
        for cut, want in zip((100, 1435), expected, strict=True):
            trial = c.discovery.copy()
            original, copy = c.orders[name][cut - 1 : cut + 1]
            for col in cols:
                trial.at[copy, col] = trial.at[original, col]
            # UID and therefore digest stay fixed. Rank is computed by the
            # untouched, merged order function on the full modified frame.
            observed = int(np.flatnonzero(orders(trial)[name] == copy).item()) + 1
            assert observed == want
