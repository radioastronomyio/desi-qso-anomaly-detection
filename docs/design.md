---
title: "DESI QSO anomaly detection design"
description: "How the project finds unusual DESI DR1 quasar spectra: corpus contract, W2 scoring, holdouts, vetting orders and where each piece runs"
author: "Claude (claude-opus-5-5), for Don"
date: "2026-12-25"
version: "0.4"
status: "Draft"
owner: "Astronomy PMO (Don)"
repository: "radioastronomyio/desi-qso-anomaly-detection"
kind: "research"
tags:
  - type: specification
  - domain: anomaly-detection
---

# DESI QSO anomaly detection design

**Design status.** Specs 01 and 02 supply the frozen scoring baseline. Spec 05 supplies the synthetic instruments. [Spec 06](experiments/2026-12-26-order-a-preparation/README.md) exercises them on invented inputs. [Spec 07](experiments/2026-12-27-synthetic-qualification/README.md) checks paired ranks, measured line protection and restart behavior on ml01a. Orders on observed spectra still require separate approval.

**Locked** decisions have approval. **Tunable** values are starting points for agreed rules. **Proposed** choices await review. **Deferred** ideas stay out of the current build.

## 1. Purpose and boundaries

The project looks for statistically unusual quasar spectra in the DESI DR1 QSO sample and decides which deserve follow-up. It is a consumer of an existing Parquet corpus. It owns the representation, the scores, the rankings and the vetting of candidates. The outcome it serves is a small, defensible list of spectra worth a human look, where zero promotions is an acceptable result.

| This repository owns | It does not own |
|---|---|
| The corpus contract measured by the Stage 0 audit (`scripts/01` to `06`, `src/dqad_audit/__init__.py`) | Building the Parquet corpus. That belongs to `desi-cosmic-void-galaxies`, whose converter produced it |
| W2 scoring, rankings and recovery studies (`scripts/07`, `src/dqad_audit/w2_*.py`, `full_*.py`) | The analysis-ready dataset methodology (`analysis-ready-dataset`) |
| The vetting instruments and orders in Spec 04 (`src/dqad_audit/vetting/`) | Literature retrieval (`astronomy-rag-corpus`) |
| Aggregate experiment evidence under `docs/experiments/` | Object-level arrays, identities and scores, which stay on ML01 |

### Shared resources

| Resource | Owner | How this repo uses it | Change path |
|---|---|---|---|
| ML01 enterprise volume `/mnt/nvme01` | Platform (`ml01-infrastructure`) | Reads the corpus and manifests, writes one fresh run folder per approved run | Platform spec |
| QSO Parquet corpus `/mnt/nvme01/desidr1-parquet-tiles/desi-qad` | `desi-cosmic-void-galaxies` | Read only | Owner's repository |
| Shared ML01 Python environment | Platform | Pinned versions (Python 3.12.3, NumPy 2.4.3, pandas 3.0.1, SciPy 1.17.1, PyArrow 23.0.1) | Platform spec. Specs pin and check, never install |
| GLM builder seats on Z.ai | Astronomy PMO charter | Code and invented fixtures only. The repository is public | Charter routing (ACT-20261225-944db1) |

## 2. System overview

```mermaid
flowchart LR
  C[QSO Parquet corpus on ML01] --> M[Stage 0 manifests]
  M --> L[Loader and merge contract]
  L --> W[W2 scoring: V0, V3, B]
  W --> R[Rankings and recovery evidence]
  R --> V[Spec 04 vetting: Orders A, B, C]
  V --> P[Aggregate report and draft PR]
  H[192 protected holdouts] -. closed .-> W
```

| Component | Runs on / as | Responsibility |
|---|---|---|
| Stage 0 audit (`scripts/01` to `05`) | ML01 CPU | Inventory, identity and duplication, array contract, scalars, manifest build |
| Loader (`scripts/06`, `experiment.normalize`) | ML01 CPU | Merge arms by stable wavelength sort and exact-duplicate removal, normalize to 530 rest bins |
| W2 study (`scripts/07`, `w2_*.py`) | ML01 CPU, run `20261224T060230Z-58723e` | SNR-aware scoring comparison on the pinned development split (Spec 01) |
| Full W2 PCA (`full_*.py`) | ML01 CPU, run `20261224T082339Z-fa588d` | Eight-component PCA, five-fold tile cross-fit, V0, V3 and B rankings (Spec 02) |
| Vetting (`vetting/`, Spec 04) | Code and synthetic tests anywhere; real orders on ML01 CPU as `crainbramp` | Screens, signal challenge, blinded panels, human ratings |
| Synthetic preparation (`vetting/preparation/`) | ml01a, offline | Bind invented W2 layouts, measure held-apart controls and exercise paired ranks and mock projections |
| Synthetic qualification (`dqad_qualification/`) | ml01a, offline | Test exact repeatability, two ranking paths, recovery and matched controls. Require installed-role, audit and reader evidence before live use |
| Git, review and coordination | ml01a | Branches, PRs, office records |

## 3. Data

| Store or dataset | Location | Written by | Read by | Retention and sensitivity |
|---|---|---|---|---|
| QSO Parquet corpus | ML01 `/mnt/nvme01/desidr1-parquet-tiles/desi-qad` | Upstream converter | All stages | Public DESI data, local copy. The Stage 0 audit measured 10,793 files and 1,030,934 unique target IDs |
| Manifests | ML01 `/mnt/nvme01/desidr1-manifest/` | Stage 0 | Loader, W2, vetting | Derived, rebuildable from the corpus |
| Run folders | ML01 `/mnt/nvme01/dqad/<run-id>/` | One approved run each | Reviewers on ML01 | Object-level arrays, scores and identities. Private, never leave ML01 |
| Protected holdouts (192) | ML01, pinned selection metadata | Fixed before W2 | Nobody until a later approved order | Closed, including replay |
| Experiment evidence | `docs/experiments/<date>-<name>/` | Each spec | Reviewers, readers | Aggregate only, public. No spectrum or per-object score |

## 4. Interfaces

| Interface | Direction | Contract | Consumers |
|---|---|---|---|
| Merge contract | In | Stable sort by wavelength, then drop exactly equal wavelengths (177 per row at the B/R and R/Z overlaps) | Loader, every later stage |
| Preparation | Local | Generate all inputs internally. Only one fresh output directory is accepted. Bind code, selections and draws before fitting cuts. Verify cuts before challenge | Offline review |
| Mock projections | Local | Separately signed private manifest, disposable test keys, minimal completion and capability, counts-only state v1 | Synthetic role tests only |
| Rankings | Out | V0, V3 and B with the exact tie keys in the Spec 02 contract. V3 for broad ranking, B for targeted signals | Spec 04 vetting |
| Experiment folder | Out | `README.md`, frozen plan or contract, aggregate JSON, `SHA256SUMS`, and an offline `verify.py` that needs no survey access | Reviewers, Don |
| `dqad_audit` package | Internal | Public helpers in `src/dqad_audit/`. Merged Spec 01 and 02 modules are frozen yardsticks | Scripts, tests, vetting |

## 5. Invariants and constraints

- The 192 protected holdouts stay closed, including for replay. A selector denies both row UID and target ID before any loader call (Spec 04).
- Object-level data stays on ML01. Only aggregates, hashes and non-identifying tests leave. Avoid small-cell disclosures.
- Merged Spec 01 and 02 code, scores, models and rankings are immutable. New work wraps or imports them.
- Freeze plans, thresholds, seeds and tests before looking at outcomes. Never change a seed to get another result.
- No tuning or new candidate list from candidate outcomes. Zero promotions is a complete result.
- Flags from feature tails describe; they are never ground truth.
- No external queries, catalogue lookups, resolvers or downloads during vetting orders.
- Models (GLM included) never receive candidate pages, data, ratings, private outputs or the blinding map. Papers and the reference corpus stay on no-train routes.
- Each Spec 04 order needs Don's separate order. Approvals never roll forward.

- The full unlabelled reference distribution stays intact. Only ordinary development and selection remove previous hosts, history files, both top lists and reserved pools.
- Every independent feature witness needs local measurement support and a verified cut. A missing band cannot clear a cause. Secondary estimates require at least 200 distinct hosts in two files per family and strength.

## 6. Decisions

| Date | Decision | Alternatives considered | Why | Status and authority |
|---|---|---|---|---|
| 2026-12-26 | PCA is the method. A Spender-style VAE returns later as an A4000 comparison and is adopted only if it beats PCA on the same vetting instruments | VAE as the primary method; dropping the VAE | All built and reviewed work is PCA, and the VAE keeps the GPU path open without displacing it | Locked: ACT-20261226-ccd968 (D-007) |
| 2026-12-25 | Spec 04 Order A adopted for code and invented fixtures only | Running Order A on real data immediately | Build and review instruments before any real data opens | Locked: ACT-20261225-91c62a |
| 2026-12-25 | Spec 04 uses three orders and 120 blinded panels | One combined run | A human boundary between methods, screening and ratings | Locked: ACT-20261225-a3db23 |
| 2026-12-25 | Keep V3 for broad ranking and blend B for targeted signals | Selecting one method | Neither dominated across families | Locked: ACT-20261225-097314 (W2-Q01 to Q03) |
| 2026-12-25 | Merge Spec 02 (PR 7) at `2dd2ab9` | Hold | Review passed | Locked: ACT-20261225-a5b32c |
| 2026-12-24 | Merge Spec 01 (PR 6), no method selected | Select V3 | V3 lifted pooled recovery but lost sensitivity in two families | Locked: ACT-20261224-1d1e2b (SC-Q01 to Q03) |
| 2026-08-15 | The project computes its own representation and scores; provider columns (`LATENT_VEC`, `RECON_MSE`, `ANOMALY_SCORE`) retired | Waiting for upstream scores | The corpus contract was measured directly | Recorded in `AGENTS.md` Key Constraints. Approval record not located |

## 7. Operations

| Concern | Approach |
|---|---|
| Rehearse | From the [offline instructions](experiments/2026-12-26-order-a-preparation/README.md), generate a new synthetic tree and check its canonical manifest. All real roots stay closed |
| Deploy | Stage a verified copy of the reviewed branch on ML01 (compare relative paths and SHA-256 with the authoring checkout). No installation |
| Run | One fresh run folder per approved run, two numerical threads, ML01 CPU. Record elapsed time, memory and bytes at the first batch, fold and family |
| Observe | Run receipts in the run folder, dispatch evidence and the worklog on ml01a, `SHA256SUMS` and `verify.py` in the experiment folder |
| Recover | Derived layers rebuild from the pinned corpus. A run never reuses an output tree. Interrupted orders resume only with the same verified contract |

## 8. Risks and open questions

| Item | Kind | Owner | Next step |
|---|---|---|---|
| `AGENTS.md` lists `radio-pgsql01` and `radio-fs02`. No current spec uses them | question | Platform, Don | Confirm or retire the rows |
| The high-third V3 correlation with SNR is 0.729 | risk | Spec 04 | Spec 04's own-SNR diagnostic reports it alongside every candidate |
| Native fixtures omit validated resolution and do not qualify sensitivity | risk | Science lead | Freeze real recipes and test runtime separately before calibration |
| Mock roles cannot establish OS denials or key custody | risk | Custodian, CAB owner | Verify actual separation, agree job aliases and verify timing under a separate order |
| The fixed plateau intersects both previous footprints | limit | Science lead | Leave the secondary pooled comparison unavailable |
| Order B needs an approved reader delivery route (Claude's B1) | question | GPT, Don | Settle before Order B |
| Redshift screens Z1 and Z2 return unknown without a validated template, which blocks promotion (Claude's B2) | risk | Spec 04 | State at Stop A whether promotion is possible, with a template acquisition option |
| Spec 03 (holdout and identity contract, issues 3 and 4) is held pending this design backfill | question | Astronomy PMO | Review this document, then reconsider Spec 03 |

## 9. Change history

| Date | Spec | Sections changed |
|---|---|---|
| 2026-12-27 | Spec 07 synthetic qualification (D-023) | 1, 2 |
| 2026-12-26 | Spec 06 synthetic preparation (D-015) | 1, 2, 4, 5, 7, 8 |
| 2026-12-26 | D-007 settled: PCA is the method, VAE a later comparison (ACT-20261226-ccd968) | 6, 8 |
| 2026-12-25 | First version, written for the PMO design backfill (ACT-20261226-a2b7e2) | All |
