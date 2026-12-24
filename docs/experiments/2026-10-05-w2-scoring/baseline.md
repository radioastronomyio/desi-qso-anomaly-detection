<!--
---
title: "W2 reference contract"
description: "W2 reference contract in the DESI W2 scoring study"
author: "GPT"
date: "2026-12-24"
version: "1.0"
status: "For review"
tags:
  - type: experiment
  - domain: anomaly-detection
---
-->

# W2 reference contract

Run `20261224T060230Z-58723e` on ML01 at base `705843ffaada8080700cb74d96f7c207e6adfb58`. Python 3.12.3, NumPy 2.4.3, pandas 3.0.1, SciPy 1.17.1, PyArrow 23.0.1 and Matplotlib 3.10.8. Two threads for OpenBLAS, MKL and OpenMP. Existing suite 207 passed. Corpus inventory covers 10,793 files and 115,994,008,603 bytes. Path, size and modification time checks passed. The ordered table records path, size and SHA-256 in path order.

The frozen selection passed its checksum and a one-byte corruption was rejected. All 768 identities and split masks matched after alignment by row UID. Maximum absolute difference was zero for flux, inverse variance and bin edges. Overlap masks and nonfinite locations matched. With the original 576 fitting rows, all 192 reference scores and ranks matched exactly, maximum difference zero. Only the 576 training rows enter the development export, with zero reference rows. Neither regenerate the sample nor repeat the reference evaluation during development.

| File | SHA-256 |
|---|---|
| W2-arrays.npz | `b9336aed9917658b3ef34c8d22690a3e13c7db56c0a58323323f1f77402d6130` |
| W2-diagnostics.json | `682e3463693c5f11e68926cdbff23bd057fc37fe72e245ab39a026f519391bc4` |
| W2-model.npz | `97f53f3c451739a02896bd64d37f5ba0c9fb7112264c0dfa020c2c03f87ff393` |
| W2-predictions.npz | `0b03e5f9abb5b6af593611a95e467c66f56bc67dd4843ff399fea8a7e2204056` |
| W2-scores.csv | `49a70c1606d2c3cd74fc31285a2c8b69bebf315c0fd8939b083333e06e3159cc` |
| W2-selection.csv | `229e16debf3688edb3799876e5424d7050a49f3dfa55928ca2995bb2b56cc997` |
| manifest_provenance.json | `3503f9d9cf11965395782b5a45526fa1b714b7c930118ab07d14aa0b3a0a81d2` |
| qso_file_manifest_v1.parquet | `2fb6a9297f9a40c8d1b4016e730e7dbd7f15a43283eee2eb018ae7ff4f736579` |
| qso_object_manifest_v1.parquet | `cc7a38ab5ec75b65f5799461e937c992916d3a90acf77e3ee1088ca70d21b477` |
| Ordered corpus table | `06414b09199c4ba824f6ac67db795440bfce1013f15187c3250687d9b7467d7d` |
| Development input | `ce17c9d7bad843cc593e080906eeda8fad28c9c2ae4e205d19e654b346e4a9b6` |

## Reproduction

From a verified stage, set RUN to the original run-01 directory, O to the manifest directory, C to the corpus root and OUT to a fresh output directory. Use the pinned thread counts above and PYTHONPATH=src. This record describes the authorized replay. Reopening the held reference requires its own authorization.

```bash
python -m pytest -p no:cacheprovider -o addopts= -q
python scripts/07_w2_scoring.py before --run "$RUN" --manifests "$O" --corpus "$C" --out "$OUT"
python scripts/07_w2_scoring.py replay --run "$RUN" --manifests "$O" --corpus "$C" --out "$OUT"
```

The first inventory ran through `dqad_audit.w2_integrity.inventory` directly with these arguments. The CLI wraps the same function. Baseline scoring uses the unchanged `normalize`, `fit_baseline` and `score_baseline` implementations and the pinned CSV with string tile IDs, integer target IDs and round-trip floats.
