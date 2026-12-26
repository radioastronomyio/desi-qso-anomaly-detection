---
title: "W2 full PCA · design and reproduction"
author: "GPT"
date: "2026-12-24"
status: "Frozen design"
tags:
  - type: directory-readme
  - domain: spectral-analysis
---

# W2 full PCA

[Run contract](contract.json) · [Signals](profiles.csv) · [Census](census.json) · [Tile schedule](schedule.json) · [Prior experiment](../2026-10-05-w2-scoring/README.md)

The 192 protected targets are outside this experiment. Discard historical tiles from model building, calibration and sensitivity tests. Rank previously unselected targets including flagged neighbors. Cross-fit at the tile level. Fold k evaluates, k+1 modulo five calibrates, the other three fresh folds train. Use eight PCA components. Freeze the two rankings, V0 comparator and all tests before examining outcomes.

The calibration mid-CDF U is half the sum of strict and inclusive counts divided by the group size. V3 uses U(V0), then standardized V0 (subtract the median and divide by IQR), then V0, then ascending SHA-256 and the original row key. B uses the uncentered formula in the contract, breaking ties with the entire V3 key. Counts permit exact comparisons.

Use 40 groups of 144 with one host per selected fresh tile. **Tile-weighted panel only.** Keep the host's clean SNR third and condition on its fitted model and peers. Targeted profiles and the three transfer probes are separate. In-band gains alone cannot justify a change of broad method. Primary recovery compares added noise with a matched sham. Native and added signals versus clean are diagnostics. Treat seven slots, and separately nine versus seven plus two, as small-group tests. Survey turnover uses matched 125-target budgets. No simulated result measures actual discovery yield.


## Results and review

[Read the full report](review.md) · [Control outcomes](control.json) · [Signal opportunities](endpoints.json) · [Separate targeted](transfer-in.tsv) and [transfer tables](transfer-out.tsv) · [Atlas summary](atlas.json) · [Run receipt](close.json) · [File integrity](SHA256SUMS)

In the command examples start at the repository root in the reviewed checkout. These offline checks use aggregate evidence and synthetic fixtures. They require no survey access.

```bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH="$PWD/src"
export MPLCONFIGDIR="$(mktemp -d)"
P=docs/experiments/2026-12-24-full-w2-pca
python -B -m pytest -o addopts= -p no:cacheprovider -q --disable-warnings --tb=short
python -B "$P/verify.py" "$MPLCONFIGDIR/comparison.png"
```

The figure uses the seven-slot matched contrasts. [The independent arithmetic check](verify.py) recomputes coverage, matching, proxy counts, sign-swap tails and pooled effects. It verifies the archived run. Rendering may vary with font and Matplotlib versions.

### ML01 run

Run ID `20261224T082339Z-fa588d`. Use the existing Python 3.12.3 environment on ML01, including the [pinned numerical packages](inventory.json), pytest 9.0.2 and psutil. A fresh full run requires separate authority. Stage the verified source, scripts, tests, experiment folder and pyproject.toml to a new Samsung directory. Use the staged tree as the working directory, and a fresh sibling data directory. The runtime reads historical files only for integrity and manifest or identity checks. Never point a new job at an existing output tree.

```bash
set -euo pipefail
umask 0002
export PATH=/opt/agents/venv/bin:/usr/bin:/bin
export D=/opt/agents/repos/desi-qso-anomaly-detection
export D0="$D/staging/2026-10-04-astra-loader-experiment/run-01"
export O=/mnt/nvme01/desidr1-manifest C=/mnt/nvme01/desidr1-parquet-tiles/desi-qad
export T="/mnt/nvme01/dqad/${NEW_RUN_ID:?set a new approved ID}"
test "$(hostname -s)" = ml01
test "$(df --output=avail -B1 /mnt/nvme01 | tail -1)" -ge 68719476736
mkdir "$T" "$T/results" "$T/temp"
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH="$PWD/src"
export TMPDIR="$T/temp" MPLCONFIGDIR="$T/temp/mpl" XDG_CACHE_HOME="$T/temp/cache" MPLBACKEND=Agg
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
python -B -m pytest -o addopts= -p no:cacheprovider -q --disable-warnings --tb=short
python -B -m dqad_audit.full_manifest
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -m dqad_audit.full_watch load full_cache
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
python -B -m dqad_audit.full_watch fit full_fit
python -B -m dqad_audit.full_watch ranking_c full_rank
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -m dqad_audit.full_watch injection full_injections
python -B -m dqad_audit.full_watch rho full_rho
python -B -m dqad_audit.full_watch metrics full_metrics
python -B -m dqad_audit.full_watch summary full_summary
# Check C0, trial completeness and all exclusions before opening the atlas.
python -B -c 'import json,os,pathlib; r=json.loads((pathlib.Path(os.environ["T"])/"results/endpoints.json").read_text()); assert r["controls"] and not r["empty"]'
python -B -m dqad_audit.full_watch atlas full_atlas
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
python -B -m dqad_audit.full_watch close full_close
```

For the existing run on ML01, open `file:///mnt/nvme01/dqad/20261224T082339Z-fa588d/atlas/blind.html` in a local browser to start. Open `index.html` in the same directory for ranked views and `exhibits.csv` for case-level checks. Save any human annotations to a new copy of the blank sheet, preserving the original receipts. No web service is needed. Spectra, ledgers, plots, targets and per-host scores stay there.

### Implementation audit

The [frozen protocol](protocol.md) is the exact office copy, including its original proposal header and local provenance links. Adoption and dispatch were recorded separately under ACT-20261224-fa588d. The [configuration](contract.json) pins the design before outcome inspection. The tree has seven gate commits. No existing evaluator or source inventory was changed.

- The initial source package omitted the ignored profile CSV. It was explicitly added before Gate 0 passed.
- An initial loader process could not serialize the row type. The first attempt wrote no shards. Workers now receive plain records. An unavailable short-lived process counter is skipped. File and spectrum identity checks remain fatal. The first 128 tiles matched for all 1,957 eligible rows on the scalar and eight-worker paths.
- The first ranking audit caught integer counts temporarily stored in floating columns after an outer join. They were all integer-valued. The common denominator needs 75 digits. Exact integer scaling and a rational zero at the oracle's red hinge fixed the discrepancy. We normalized Boolean quality columns before storage and quarantined the partial output. Full orders matched the independent oracle and a shuffle before the lists were inspected. No rules changed.
- Logically unchanged lint edits explicitly initialized the per-mode sham placeholder and wrapped a caption. A second build from the sealed grids reproduced the injected-copy receipts and all 245 panels, annotations and exhibits byte for byte. The final 46-file and 10,793-file checks matched. The panel audit is numerical. Human interpretation remains open.

### Resources

[Stage receipts](resources.json) include estimated read/write bytes, sampled process-tree RSS, start/end free space, elapsed seconds and thread settings. The sampler runs every quarter second and can miss short-lived processes or count shared pages more than once. CPU only. The largest sampled tree was about 3.85 GiB. Eight single-thread readers took 142 seconds including parity and cache writes. Five two-thread fits with projections and calibration took 61 seconds. Exact ranking and replay took 20 seconds. The signal stage took 23 seconds, correlations 45, literal checks and controls 34, paired summaries 7, and the atlas 35. Some stages overlapped. These exclude development, staged tests and independent review. Preserve [cache receipts](cache.json), [paired panel](panel.json), [survey checks](replay.json) and [digest coverage](close.json) when auditing.

The published transfer tables use NA for empty fields, including columns that apply only to the nine-slot comparison. Only this missing-value spelling differs from the raw TSV output. Both tables parsed identically in an exact cell comparison.
