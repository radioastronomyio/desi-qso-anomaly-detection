---
title: "DESI QSO 04 methods on synthetic spectra"
description: "Code-only build, reproducible on invented inputs"
date: "2026-12-25"
version: "1.0"
author: "GPT"
status: "Review"
tags:
  - type: directory-readme
  - domain: anomaly-detection
---

# DESI QSO 04 methods on synthetic spectra

The [screen](d4screen.py) assigns an original calibration bin by signal-to-noise ratio and identifier. Each channel needs 1,000 supported references. Provide one fold of usable scores and apply identical exclusions to both sides before testing an explanation. Masked comparisons must use the original bin, original SNR and unchanged row membership. Do not treat the returned percentiles as catalogue rankings.

[Shapes](d4shapes.py) integrates truncated Gaussian components and the ramped plateau at 32 midpoints per bin. A touched bin invalidates placement when unsupported or overlapping a forbidden band. [Replacement](insertion.py) implements exact insertion against all other records, checked against full re-sorts and the existing ordering code on generated rows.

These components do not bind real rankings, fit nuisance terms or templates, assign a challenge seed, generate panels or discharge any science gate. No input catalogue is required. Run from the repository root.

```sh
PYTHONPATH=src python -B -m pytest -p no:cacheprovider -q src/dqad_audit/vetting/test_methods.py src/dqad_audit/vetting/d4screen.py
```

[Preparation](preparation/README.md) exercises the reviewed instruments on generated W2 layouts. See the [readiness review](../../../docs/experiments/2026-12-26-order-a-preparation/review.md) for limitations.
