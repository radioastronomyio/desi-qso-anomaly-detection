<!--
---
title: "W2 scoring and recovery"
description: "W2 scoring and recovery in the DESI W2 scoring study"
author: "GPT"
date: "2026-12-24"
version: "1.0"
status: "For review"
tags:
  - type: directory-readme
  - domain: anomaly-detection
---
-->

# W2 scoring and recovery

[Read the results and the three open decisions](review.md) · [Frozen plan](plan.md) · [Reference replay and input hashes](baseline.md)

Run `20261224T060230Z-58723e` used the ML01 CPU. The V3 calibration improved pooled lift but lost sensitivity in two families. No method was selected. The original development split is the only input for the comparison. The 192 reference spectra stay closed after Gate 0.

## Reproduce the development comparison

Use a verified copy of this branch on ML01 with the versions in the reference contract. Stage source, scripts, tests, pyproject.toml and plan.md after comparing their relative paths and SHA-256 hashes to the authoring checkout. Keep the shared interpreter unchanged. Use a new, empty directory on the enterprise volume. The example assumes STUDY points to that directory and the working directory contains the verified stage. No call here opens the run-01 files.

```bash
set -euo pipefail
export PYTHONPATH=src PATH=/opt/agents/venv/bin:/usr/bin:/bin
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
export PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
SOURCE=/mnt/nvme01/dqad/20261224T060230Z-58723e/study
: "${STUDY:?set STUDY to a new empty directory on ML01}"
test -d "$STUDY" && test -z "$(ls -A "$STUDY")" || exit 1
export TMPDIR="$STUDY/temp" MPLCONFIGDIR="$STUDY/temp/mpl" XDG_CACHE_HOME="$STUDY/temp/cache"
mkdir "$TMPDIR"
cp "$SOURCE/development.npz" "$STUDY/"
cp docs/experiments/2026-10-05-w2-scoring/plan.md "$STUDY/"
python -B -m pytest -o addopts= -q -p no:cacheprovider --tb=short
python -B scripts/07_w2_scoring.py plan --study "$STUDY"
python -B scripts/07_w2_scoring.py score --study "$STUDY"
python -B scripts/07_w2_scoring.py recover --study "$STUDY"
python -B -m dqad_audit.w2_statistics --study "$STUDY"
```

The plan stage checks the development export and the plan before assigning tiles. Each subsequent stage verifies earlier receipts. The analysis writes the first randomized control before testing it. Stop if it fails. Never change the seed to obtain another outcome. The observed plan SHA-256 was `734eec1fb551259b1d2836e399d806a35c485c7de01180a16d52690c46e00a98`.

| Stage | ML01 files in study/ | Check |
|---|---|---|
| Assignment | folds.npz, design.json | 576 unique hosts, 543 tiles and four equal folds |
| Fits | fit0.npz through fit3.npz, scores.npz, scores.json | Four outer models, 12 inner models and saved calibration parameters |
| Perturbation | copies.npz, copies.json | Native parity and 18,432 zero comparisons |
| Randomization | primary.json, permutations.json, swaps.json | Frozen control, 999 further draws and 999 tile swaps |
| Review | analysis.json | 2,000 tile resamples, all intervals defined |

The recorded aggregate analysis SHA-256 is `81670da1bbd3c2505d8d64418fe8625c1470eb7cad78a84a72e6dc40f929fd62`. Compare scientific fields and distributions when reproducing. Receipts also bind serialized files. Keep arrays and object-level information on ML01. No spectrum or individual score is published here.

## Integrity and scope

The [reference contract](baseline.md) records the once-only replay. The final integrity operation hashes files without repeating the replay. In the original stage, RUN, O, C and OUT point to the same paths as in Gate 0.

```bash
python -B scripts/07_w2_scoring.py after --run "$RUN" --manifests "$O" --corpus "$C" --out "$OUT"
```

Compare results/before.tsv and results/after.tsv in the ML01 run directory. Each table covers 10,793 files with path, size and SHA-256. The worklog records the before and after hashes and the six gate commits. The complete development comparison uses neither a GPU nor an external inference service.
