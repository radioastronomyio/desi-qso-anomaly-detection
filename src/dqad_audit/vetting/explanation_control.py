#!/usr/bin/env python3
# Script Name  : explanation_control.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Check exclusion and support using additional anonymous synthetic controls."""

import numpy as np

from .explain import explain


def explanation_controls(models):
    """One matched control per original bin and fold, unrelated to candidate lists."""
    results = []
    for k, m in enumerate(models):
        for b in range(12):
            rng = np.random.default_rng([518495, k, b])
            x = 1 + rng.normal(0.0, 0.03, (1001, 530))
            x[0] = 1.0
            x[0, 202] = 10.0
            ids = [f"toy-explanation-{k}-{b}-{i}" for i in range(len(x))]
            # The first exclusion leaves all channels testable. The other
            # deliberately destroys one window, making a clearance impossible.
            counts = {ch: 0 for ch in "STEDR"}
            for region in ([202], [202, *range(10, 23)]):
                report = explain(m, x, np.ones_like(x), ids, b, region, True)
                if report["digest_before"] != report["digest_after"]:
                    raise ValueError("changed membership")
                if len(region) > 1 and report["verdict"] == "explained":
                    raise ValueError("erasure cleared a control")
                if len(region) == 1 and not report["complete"]:
                    raise ValueError("ordinary masked comparison lost support")
                for ch in counts:
                    counts[ch] += int(report["percentiles"][ch] is None)
            results.append(dict(fold=k, bin=b, comparisons=2, untestable=counts))
    return results
