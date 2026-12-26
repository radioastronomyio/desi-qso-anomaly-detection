#!/usr/bin/env python3
# Script Name  : test_bank.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""The planted twin should be detectable without changing the host population."""

import numpy as np
import pytest

from .control_bank import controls
from .thresholds import SCREENS, validate_metrics


@pytest.mark.parametrize("screen", SCREENS)
def test_synthetic_screen_controls(screen):
    dev, clean, plant = controls(screen, 0, np.arange(2000), np.arange(5000, 5400))
    cells, flags = validate_metrics(screen, dev, np.zeros(2000), clean, plant, np.zeros(400))
    assert np.isfinite(flags).all()
    assert flags[:, 0].mean() < 0.1
    assert flags[:, 1].mean() >= 0.5
