---
title: "Order A preparation"
description: "Rehearse on a generated W2 population"
author: "GPT-6 (Codex)"
date: "2026-12-26"
tags:
  - type: directory-readme
  - domain: anomaly-detection
---

# Order A preparation

[Fixtures](fixtures.py) create serialized, in-memory Parquet, NPZ, CSV and JSON inputs. [Binding](bind.py) checks their synthetic anchor, admissions, discovery positions, unlabelled reference populations and separate list membership. No run path is accepted. The basis and edge cases are invented, with no PCA refit. Run [binding tests](test_bind.py) from the root.

```sh
PYTHONPATH=src python -B -m pytest -p no:cacheprovider src/dqad_audit/vetting/preparation/test_bind.py
```

## Dependency graph for a later order

Run `20261224T082339Z-fa588d` stays closed. Spec 04 lines 46 to 60 require a separately authorized read-only comparison to the merged SHA256SUMS. A future verifier needs the following anchors before use.

| Anchor | SHA-256 | Children |
|---|---|---|
| close.json | c18da6e09fccffe10cc55f2162573f48505d26100a3aee27455991b2ffb61ac4 | eligible, scored, discovery, lists, both unions and all five sets of roles, model and indexed calibration |
| cache.json | bc442c83037c1db815e40fa3b4e294d0e1a65cdb6291e8961a034a944258b9e1 | 72 ordered shards with row counts, identity digests and file checksums |
| panel.json | 20b2b75534f48bf357261e8d14309d5e8052b1a0982a243e5bb357b32bbf9bbb | host_sha for 5,760 prior hosts |

Spec 02 also requires before and after verification of both manifests and provenance, three selection digests, the 46 original file hashes, sizes and mtimes and the ordered metadata for 10,793 corpus files. The synthetic source uses its own checksums, invented timestamps and a smaller tile inventory. It constructs 144,523 rows with 192 denied, 38 invalid and 745 prior valid. It exercises deterministic overlapping lists and 131 other-rotation memberships. Positions map through the gapped discovery index. Each calibration keeps its own model scores, raw SNR, ordered model indices and full tails. The evaluation model and third are separate. No ranking or list flag determines a reference bin.

## Validation recipe v1

[Selection](controls.py) removes all history files, both prior lists through 1,000 and the old panel before reserving 5,760 hosts and three independent 2,000-control strata. It reserves 1,000 in each third for a possible later order. Only the other half enters validation. Ordinary thresholds use the remaining fresh calibration fold. The uncut references still include all eligible tails.

[Measurements](measure.py) use invented flux density with continuum near one, inverse variance in inverse squared flux units, vacuum Å and half-open intervals. The grid has 7,927 native pixels at nominal 0.8 Å and 530 rest bins at 4 Å. Nonzero mask bits and invalid weights give zero support. The raw bits persist. An incomplete scan has no maximum. Learned limits use linear quantiles on at least 1,000 controls per original bin and rotation. Only strict upper 99th percentile excess fires, plus strict lower 1st percentile for each K5 line. A supported positive survives missing lines. Negative interpretation requires at least 200 clean and 200 planted hosts per original third and recovery of at least half. Counts and Wilson limits include both marginal and matched support.

| Screen | Inputs and statistic | Support and invented positive |
|---|---|---|
| A1, A2 | Before merging, pair B/R at 5760–5800 and R/Z at 7520–7620. Maximum of mean squared difference divided by summed variance and absolute standardized step between weighted 100 Å sides of 5780 or 7570 | Half of each side and 25/50 or 63/125 pairs. Add 0.4 to one arm in its overlap |
| A3, A4, A5 | Weighted power of native residual from one divided by total power. Max across 5570–5585, 6295–6308 and 6358–6372, separately 6860–6950 and 7580–7700, separately below 3800 | Half of each window and positive total. Add 0.4 in each window independently |
| A6 | Bit or zero weight within two blue-arm pixels of the first maximum of weighted power | Set bit 2 in a neighbor. Descriptive only |
| A7, A8 | Maximum same-file correlation of rest residuals over common support, leave self out | At least three bins and one peer. Add 0.8 times another residual. Descriptive only. A8 dropped |
| K1, K2 | Blue of 1549 and separately 1857 or 2800. Velocity c × (1 − λ / center) from 3,000 to 21,000 km/s. Contiguous ratio below 0.9 over 2,000 km/s and mean deficit at least 5σ | Require complete interval for negative. Track partial positives separately. Multiply each interval by 0.5 independently |
| K3 | Weighted log power law on rotation ordinary median, slope between −5 and 5 | Positive supported continuum over at least half of the unexcluded grid. Multiply by (λ/2500)^1.5 |
| K4 | Native normalized minima at 2796, 2803 and either 2586 or 2600, each at least 3σ with supported neighbors. Scan z of 0.5, 0.75, 1.0. First minimum wins ties | Invented 1.6 Å width requires resolved minima. Subtract 0.65 at four nearest native pixels of one committed trial. Missing width or weak corroboration remains unknown |
| K5, K6 | Signed integrated excess on ±24 Å around 1549, 1909 and 2800 separately, and over 2250–2650 | Half a window. Add or subtract 0.45 for widths and add 0.45 for excess. Descriptive only |
| Z1, Z2 | No validated template, digest, trials grid or fit covers z 0.05–6.8 | Both unknown. D4 blocked and promotion impossible |

The K continuum excludes the union of all intersecting blue intervals and all K5/K6 measurement windows. K4 uses the invented native continuum of one. Error propagation on division multiplies weight by the squared curve. The native and rest fixtures exercise different measurements and are generated independently for each identity. No native resolution, instrumental identification or performance on observed spectra follows from these controls.

## What counts as evidence

[Feature resolution](witness.py) accepts one bound measurement and a fresh calibration seal. The binding covers the target and reference order, rotation, third, own-SNR bin, redshift, original rest intervals, native pixels, support, model and threshold digest. The function derives corroboration, coverage, conflict and remaining witnesses internally. No claim about a feature can be supplied in place of the measurements.

A1 and A2 can explain a local spike only with supported differences between the two native arms at that location. Require the overlap χ² and local χ² to exceed the same frozen cut. A feature five standard deviations from the invented unit continuum in both arms contradicts this interpretation. For A3 to A5 the rehearsal has no independent instrumental witness. For K1 to K4 it has no independently validated physical corroboration. A6, A7, K5 and K6 are descriptive. None of these can explain a feature on its own. A8 stays absent. Z1 and Z2 remain unknown over 0.05 to 6.8. D4 and promotion remain blocked.

For every original feature the diagnostic excludes intersecting rest bins from the target and all references before a positive power-law nuisance fit per spectrum. Rest flux divides by that curve and inverse variance multiplies by its square. Reprojection uses unchanged PCA, membership and SNR bin. Reference support of 1,000 per channel is necessary. A surviving channel wins, otherwise every channel must pass its strict floor for explanation. Any remaining feature prevents retirement. A no-op bypasses nuisance fitting and preserves original support and percentiles. Original ranking keeps its separate missing-feature convention.

## Entry points

[Reproduce and verify](../../../../docs/experiments/2026-12-26-order-a-preparation/README.md) with the [offline runner](run.py). The [source allowlist](sources.json) and [call checks](guard.py) bind the [schedule](schedule.py). The [challenge](trial_run.py) uses exact replacement, full resorts and paired file draws. [Mock custody](custody.py) keeps protected evidence separate from the [proposed operational state](state.py).
