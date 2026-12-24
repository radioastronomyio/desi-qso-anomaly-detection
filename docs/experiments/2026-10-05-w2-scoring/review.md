<!--
---
title: "W2 scoring and sensitivity review"
description: "W2 scoring and sensitivity review in the DESI W2 scoring study"
author: "GPT"
date: "2026-12-24"
version: "1.0"
status: "For review"
tags:
  - type: research
  - domain: anomaly-detection
---
-->

# W2 scoring and sensitivity review

**V3 is the best candidate for a controlled PCA comparison. Leave the choice of a production score open.** V3 ranks each residual against other training residuals of similar signal-to-noise (SNR). It improved the average rank response in all three SNR groups. Yet two types of injected signal consistently moved down the list. Neither a lower correlation nor a higher overall average protects those signals.

The [plan](plan.md) was frozen before comparison. The [baseline replay](baseline.md) matched all 192 original reference scores and ranks exactly. No comparison uses those 192. The [reproduction index](README.md) covers the 576 development spectra on 543 tiles.

**How to read the evidence.** Lift is the injected percentile minus the same host's zero-signal percentile. A positive lift moves the host toward the top of an anomaly list. A negative lift makes it less conspicuous. One point here is a percentile point, never a detection rate. The primary trial adds the same noise to each pair and compares it with other zero-signal copies with the same noise treatment. Brackets show paired 95% tile-bootstrap intervals where an effect is a difference. Calculations precede rounding.

## SC-Q01 · Adopt a score for the full W2 unit?

**Options** — yes to V3 / no / name another. **Recommendation** — no unconditional adoption. Compare V3 against V0 in the next PCA unit if authorized. Keep the two loss cases visible in any candidate review. No scoring rule changes on the strength of this study.

### SC-F01 · The baseline measures precision as well as mismatch

On these four evaluation folds V0 has SNR correlation 0.85081. That rounds to the earlier 0.851 on the separate run-01 reference. The two estimates use different objects and different PCA fits. No parameter targeted that number. V1 overshoots, reversing the association and increasing its magnitude. Its fitted fractional floor ranges from 0.236 to 0.400. V2 lowers dependence but has an uncertain low-SNR lift gain. V3 reduces the absolute correlation by 0.694 and still has positive dependence. Retain raw SNR and mask diagnostics in any ranked output. These correlations alone cannot establish sensitivity.

| Method | SNR rho | Change in absolute SNR rho | Masked rho | Zero-ivar rho |
| --- | --- | --- | --- | --- |
| V0 | 0.85081 [0.81999, 0.87700] | 0.00000 [0.00000, 0.00000] | -0.10762 [-0.18582, -0.02692] | -0.10763 [-0.18584, -0.02701] |
| V1 | -0.90385 [-0.92422, -0.87777] | 0.05304 [0.01472, 0.09014] | -0.00493 [-0.08707, 0.07742] | -0.00497 [-0.08711, 0.07739] |
| V2 | 0.52794 [0.45419, 0.59532] | -0.32287 [-0.37697, -0.27431] | -0.14111 [-0.21739, -0.06452] | -0.14115 [-0.21748, -0.06458] |
| V3 | 0.15699 [0.07541, 0.23659] | -0.69382 [-0.76265, -0.62339] | -0.13390 [-0.20832, -0.04945] | -0.13392 [-0.20833, -0.04945] |
| C0 | 0.02957 [-0.04941, 0.11127] | -0.82124 [-0.86081, -0.72746] | -0.01278 [-0.08998, 0.07069] | -0.01281 [-0.08998, 0.07069] |

### SC-F02 · V3 passes the pooled screen, with a wider recovery gap

The paired V3 lift gains over V0 are 0.58, 1.29 and 1.30 points from low to high SNR. Each lower bound exceeds zero and hence the proposed −2 point margin. The low-SNR gain satisfies the improvement criterion. High-SNR hosts gained more. The absolute high-minus-low gap **grew** by 0.73 [0.19, 1.30]. V2 also widens the gap and its low-SNR change of 0.06 [−0.13, 0.24] includes zero. V1 loses 2.22 [1.82, 2.66] points in the middle group. Carry V3 forward for comparison with V0. Pooling weights every family and strength equally, which need not reflect the mix of real anomalies.

| Method | Low lift | Middle lift | High lift | Gap | Absolute change in gap |
| --- | --- | --- | --- | --- | --- |
| V0 | 1.00 [0.80, 1.21] | 2.84 [2.41, 3.29] | 2.01 [1.58, 2.49] | 1.01 [0.53, 1.53] | 0.00 [0.00, 0.00] |
| V1 | 0.07 [0.02, 0.13] | 0.62 [0.49, 0.76] | 1.06 [0.90, 1.23] | 0.99 [0.82, 1.18] | -0.02 [-0.52, 0.43] |
| V2 | 1.06 [0.83, 1.29] | 3.72 [3.14, 4.30] | 3.16 [2.34, 4.06] | 2.10 [1.28, 3.00] | 1.08 [0.42, 1.87] |
| V3 | 1.57 [1.21, 1.92] | 4.13 [3.58, 4.70] | 3.31 [2.77, 3.92] | 1.74 [1.12, 2.46] | 0.73 [0.19, 1.30] |
| C0 | 0.04 [-0.17, 0.26] | -0.03 [-0.23, 0.16] | -0.02 [-0.21, 0.17] | -0.06 [-0.33, 0.19] | -0.96 [-1.44, -0.36] |

### SC-F03 · Two types of signal move in the wrong direction

Low-SNR troughs have V0 lift −0.38 and V3 lift −0.84, a paired change of −0.46 [−0.76, −0.16]. High-SNR slope changes have V0 lift −1.11 and V3 lift −2.54, a change of −1.43 [−2.22, −0.61]. Native-noise changes are also negative at −0.58 and −1.24. V3 gains on emission and doublets offset these losses in the pooled result. The weak doublet in the low group gives no clear gain. A multiplicative trough attenuates the noise already in a bin as well as its flux. A slope can change normalization and the fitted continuum. These are plausible explanations that need a separate test. Test them separately before relying on these rankings for broad-absorption or continuum searches. The family contrasts are exploratory and have no multiplicity correction.

| Family | V3 − V0 low | Middle | High |
| --- | --- | --- | --- |
| trough | -0.46 [-0.76, -0.16] | 0.66 [0.28, 1.07] | 1.15 [0.64, 1.67] |
| emission | 1.24 [0.67, 1.80] | 2.27 [1.44, 3.17] | 2.71 [1.89, 3.56] |
| doublet | 0.71 [0.26, 1.16] | 1.60 [0.79, 2.41] | 2.77 [1.95, 3.55] |
| slope | 0.82 [0.42, 1.24] | 0.65 [0.08, 1.25] | -1.43 [-2.22, -0.61] |

## SC-Q02 · Keep this sensitivity benchmark?

**Options** — yes / no. **Recommendation** — yes, as a development benchmark with paired controls, both noise regimes and visible family results. Do not treat the comparison against clean peers alone as primary.

### SC-F04 · Extra noise moves even the zero-signal controls

Against clean peers the mean zero-signal percentile for V3 falls to 33.10, V0 to 39.73 and V2 to 43.60. V1 rises to 59.25. All four cross the frozen 45–55 bounds. This is a confounder. Keep the matched reference, show the clean comparison separately and retain native noise as a check. With the matched pool each real method's overall zero mean is 50 by symmetry. Individual SNR groups can still be miscalibrated.

The primary randomized C0 passed at SNR rho 0.02957 and median percentile 51.049 [49.296, 52.779]. The thresholds were absolute rho ≤0.10 and median 45–55 inclusive. Among 999 auxiliary draws, 981 passed both. Rho ranged from −0.11167 to 0.14638, median from 46.853 to 52.448. No seed was replaced. The C0 lift is consistent with zero. The paired tile swaps below test overall lift relative to zero with fixed reference pools. They cannot decide between methods.

| Method | Overall matched lift | Two-sided swap tail |
| --- | --- | --- |
| V0 | 1.927 [1.701, 2.181] | 0.001 |
| V1 | 0.581 [0.492, 0.675] | 0.001 |
| V2 | 2.617 [2.239, 3.000] | 0.001 |
| V3 | 2.977 [2.690, 3.261] | 0.001 |
| C0 | -0.001 [-0.138, 0.131] | 0.994 |

## SC-Q03 · PCA first or VAE?

**Options** — PCA first / VAE. **Recommendation** — PCA first if a further order is approved. Keep the uncalibrated score for comparison.

### SC-F05 · A scoring change alone alters the ranking

With identical eight-component bases and per-object projections, V3 increases the overall matched lift from 1.93 to 2.98 points. The low-SNR paired change on native noise is +1.04 [0.72, 1.36]. The two family losses persist across noise conditions. Keep the model fixed while checking whether these effects persist at scale. No VAE was trained and this study cannot estimate its benefit. Don's three decisions remain open. Neither a full-population run nor a model change is authorized here.

## Scope and precision

The sample covers 576 development spectra, four disjoint evaluation folds of 144 rows (135, 136, 136, 136 tiles), and clean SNR groups of 197, 182 and 197 rows. Each outer fit uses 432 other rows. Each of the three inner fits per outer fold uses 288 rows and calibrates on 144 separate rows. The 192 holdout spectra were used solely for original-baseline replay. The synthetic perturbations do not establish performance on real anomaly classes. The diagonal-variance approximation omits covariance between bins.

Within a fold each host has 143 peers before resampling. Repeated occurrences of the host are all excluded. All 2,000 bootstrap draws resample tiles within folds and recompute ranks, correlations and paired contrasts. There are zero undefined replicates across 3,656 interval entries. Intervals condition on these fitted folds, injections and random assignments. They exclude uncertainty about refitting, extrapolation to the full survey and multiple comparisons. Terciles use training thresholds, so evaluation counts need not be equal. Rank changes need not translate to changes in a short review list.

All 18,432 amplitude-zero score comparisons matched exactly. Native shams reproduced clean scores. The noise fixture rejected unchanged weights after extra noise. The doublet needs both centers supported, with a boundary assigned to the bin starting at that wavelength. It lost 31 hosts per strength in both modes (11 low, eight middle, 12 high). Every other family used the entire sample. No normalization failures or substitutions. The same eligible hosts serve all methods. The independent direct count matched 1,296 rank and lift estimates, all 576 V3 calibration lookups and 15 nuisance correlations.

### Calibration by evaluation fold

All 530 bins were active. Each inner calibration distribution has 144 entries per SNR stratum across the three rotations. V2 is excess variance in normalized flux units squared. Every bin clears 32 supporting rows. The per-bin vectors and fitted models stay on ML01.

| Fold | V1 fractional floor | Min support | V2 Q1 / median / Q3 | V3 SNR edges |
| --- | --- | --- | --- | --- |
| 0 | 0.235736 | 407 | 0.000000 / 0.000000 / 0.014167 | 1.419697 / 3.132445 |
| 1 | 0.400059 | 408 | 0.000000 / 0.000000 / 0.014980 | 1.338901 / 3.102903 |
| 2 | 0.364426 | 407 | 0.000000 / 0.000000 / 0.014189 | 1.539317 / 3.677471 |
| 3 | 0.363439 | 408 | 0.000000 / 0.000000 / 0.014648 | 1.503586 / 3.426732 |

## Detailed estimates

Signal and sham are mean percentiles. Change is lift minus V0 lift. Gap is high minus low lift. Absolute change in gap is the method's absolute gap minus V0's absolute gap. Pooled rows average cells equally. Their counts sum eligible host–condition pairs, including repeated hosts across strengths. An individual cell counts distinct spectra. C0 uses jointly shuffled reference and query labels with a shared assignment for the two arms. In its zero check the same permutation serves both identical copies. Zero signal equals sham and the zero lift, paired difference and gap are exactly 0 [0, 0] throughout. Each noise regime uses one common zero comparison across all four families.

### Added noise against matched peers · primary

Zero amplitude across all 576 hosts

| Method | Overall | Low | Middle | High | Outside 45–55 overall |
| --- | --- | --- | --- | --- | --- |
| V0 | 50.00 [49.97, 50.03] | 24.53 [22.08, 26.95] | 46.35 [43.07, 49.59] | 78.85 [76.63, 81.18] | No |
| V1 | 50.00 [49.97, 50.03] | 82.27 [80.14, 84.41] | 48.74 [45.24, 52.14] | 18.90 [16.66, 21.15] | No |
| V2 | 50.00 [49.97, 50.03] | 44.67 [41.69, 47.88] | 38.99 [35.88, 42.40] | 65.50 [61.96, 69.01] | No |
| V3 | 50.00 [49.97, 50.03] | 52.78 [49.54, 56.02] | 47.87 [44.54, 51.29] | 49.18 [45.45, 52.80] | No |
| C0 | 49.68 [46.25, 52.87] | 48.66 [43.96, 53.10] | 51.17 [46.17, 56.07] | 49.32 [44.44, 54.04] | No |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All | V0 | low | 2331 | 25.64 [23.13, 28.16] | 24.64 [22.24, 27.13] | 1.00 [0.80, 1.21] | 0.00 [0.00, 0.00] |
| All | V0 | middle | 2160 | 49.17 [45.89, 52.41] | 46.33 [43.08, 49.59] | 2.84 [2.41, 3.29] | 0.00 [0.00, 0.00] |
| All | V0 | high | 2328 | 80.93 [78.89, 83.11] | 78.92 [76.71, 81.25] | 2.01 [1.58, 2.49] | 0.00 [0.00, 0.00] |
| All | V1 | low | 2331 | 82.27 [80.14, 84.40] | 82.20 [80.07, 84.34] | 0.07 [0.02, 0.13] | -0.93 [-1.13, -0.74] |
| All | V1 | middle | 2160 | 49.36 [45.85, 52.79] | 48.74 [45.26, 52.15] | 0.62 [0.49, 0.76] | -2.22 [-2.66, -1.82] |
| All | V1 | high | 2328 | 20.01 [17.69, 22.36] | 18.95 [16.70, 21.26] | 1.06 [0.90, 1.23] | -0.95 [-1.43, -0.53] |
| All | V2 | low | 2331 | 45.80 [42.78, 48.95] | 44.75 [41.79, 47.98] | 1.06 [0.83, 1.29] | 0.06 [-0.13, 0.24] |
| All | V2 | middle | 2160 | 42.61 [39.49, 45.84] | 38.89 [35.78, 42.34] | 3.72 [3.14, 4.30] | 0.88 [0.40, 1.37] |
| All | V2 | high | 2328 | 68.87 [65.81, 71.91] | 65.71 [62.17, 69.20] | 3.16 [2.34, 4.06] | 1.14 [0.46, 1.91] |
| All | V3 | low | 2331 | 54.56 [51.40, 57.73] | 52.99 [49.76, 56.25] | 1.57 [1.21, 1.92] | 0.58 [0.30, 0.86] |
| All | V3 | middle | 2160 | 52.00 [48.73, 55.24] | 47.86 [44.50, 51.26] | 4.13 [3.58, 4.70] | 1.29 [0.80, 1.79] |
| All | V3 | high | 2328 | 52.61 [49.14, 56.02] | 49.30 [45.55, 53.05] | 3.31 [2.77, 3.92] | 1.30 [0.80, 1.82] |
| All | C0 | low | 2331 | 51.12 [49.75, 52.47] | 51.08 [49.70, 52.46] | 0.04 [-0.17, 0.26] | -0.96 [-1.25, -0.66] |
| All | C0 | middle | 2160 | 50.01 [48.51, 51.54] | 50.04 [48.53, 51.53] | -0.03 [-0.23, 0.16] | -2.87 [-3.33, -2.41] |
| All | C0 | high | 2328 | 50.68 [49.21, 52.08] | 50.69 [49.23, 52.10] | -0.02 [-0.21, 0.17] | -2.03 [-2.52, -1.59] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| All | V0 | 1.01 [0.53, 1.53] | 0.00 [0.00, 0.00] |
| All | V1 | 0.99 [0.82, 1.18] | -0.02 [-0.52, 0.43] |
| All | V2 | 2.10 [1.28, 3.00] | 1.08 [0.42, 1.87] |
| All | V3 | 1.74 [1.12, 2.46] | 0.73 [0.19, 1.30] |
| All | C0 | -0.06 [-0.33, 0.19] | -0.96 [-1.44, -0.36] |

<details>
<summary>Families and strengths · Added noise against matched peers · primary</summary>

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| trough | V0 | low | 591 | 24.15 [21.74, 26.61] | 24.53 [22.08, 26.95] | -0.38 [-0.59, -0.17] | 0.00 [0.00, 0.00] |
| trough | V0 | middle | 546 | 47.73 [44.46, 50.97] | 46.35 [43.07, 49.59] | 1.38 [0.98, 1.80] | 0.00 [0.00, 0.00] |
| trough | V0 | high | 591 | 80.74 [78.66, 82.87] | 78.85 [76.63, 81.18] | 1.90 [1.47, 2.38] | 0.00 [0.00, 0.00] |
| trough | V1 | low | 591 | 82.24 [80.11, 84.39] | 82.27 [80.14, 84.41] | -0.02 [-0.11, 0.05] | 0.35 [0.16, 0.55] |
| trough | V1 | middle | 546 | 49.32 [45.80, 52.72] | 48.74 [45.24, 52.14] | 0.57 [0.38, 0.76] | -0.81 [-1.21, -0.44] |
| trough | V1 | high | 591 | 20.66 [18.28, 23.05] | 18.90 [16.66, 21.15] | 1.77 [1.44, 2.13] | -0.13 [-0.63, 0.30] |
| trough | V2 | low | 591 | 44.15 [41.18, 47.31] | 44.67 [41.69, 47.88] | -0.52 [-0.79, -0.26] | -0.14 [-0.36, 0.06] |
| trough | V2 | middle | 546 | 41.37 [38.16, 44.71] | 38.99 [35.88, 42.40] | 2.38 [1.77, 3.03] | 1.00 [0.53, 1.47] |
| trough | V2 | high | 591 | 70.38 [67.23, 73.47] | 65.50 [61.96, 69.01] | 4.87 [3.95, 6.00] | 2.98 [2.15, 3.97] |
| trough | V3 | low | 591 | 51.94 [48.73, 55.26] | 52.78 [49.54, 56.02] | -0.84 [-1.24, -0.45] | -0.46 [-0.76, -0.16] |
| trough | V3 | middle | 546 | 49.91 [46.54, 53.37] | 47.87 [44.54, 51.29] | 2.04 [1.47, 2.64] | 0.66 [0.28, 1.07] |
| trough | V3 | high | 591 | 52.23 [48.67, 55.81] | 49.18 [45.45, 52.80] | 3.05 [2.55, 3.64] | 1.15 [0.64, 1.67] |
| trough | C0 | low | 591 | 52.03 [49.27, 54.65] | 52.00 [49.26, 54.61] | 0.03 [-0.29, 0.35] | 0.41 [0.03, 0.78] |
| trough | C0 | middle | 546 | 51.06 [48.24, 53.98] | 50.97 [48.20, 53.86] | 0.09 [-0.13, 0.35] | -1.29 [-1.79, -0.81] |
| trough | C0 | high | 591 | 50.51 [47.79, 53.18] | 50.26 [47.57, 52.94] | 0.24 [0.01, 0.49] | -1.65 [-2.14, -1.17] |
| emission | V0 | low | 591 | 26.42 [23.86, 29.00] | 24.53 [22.08, 26.95] | 1.89 [1.45, 2.33] | 0.00 [0.00, 0.00] |
| emission | V0 | middle | 546 | 51.60 [48.17, 54.86] | 46.35 [43.07, 49.59] | 5.26 [4.39, 6.19] | 0.00 [0.00, 0.00] |
| emission | V0 | high | 591 | 82.38 [80.46, 84.34] | 78.85 [76.63, 81.18] | 3.53 [2.83, 4.31] | 0.00 [0.00, 0.00] |
| emission | V1 | low | 591 | 82.46 [80.36, 84.58] | 82.27 [80.14, 84.41] | 0.20 [0.09, 0.30] | -1.70 [-2.10, -1.30] |
| emission | V1 | middle | 546 | 49.37 [45.88, 52.79] | 48.74 [45.24, 52.14] | 0.63 [0.46, 0.82] | -4.63 [-5.51, -3.82] |
| emission | V1 | high | 591 | 19.90 [17.63, 22.25] | 18.90 [16.66, 21.15] | 1.01 [0.74, 1.29] | -2.53 [-3.29, -1.87] |
| emission | V2 | low | 591 | 46.70 [43.68, 49.80] | 44.67 [41.69, 47.88] | 2.03 [1.52, 2.52] | 0.13 [-0.19, 0.48] |
| emission | V2 | middle | 546 | 45.78 [42.59, 49.04] | 38.99 [35.88, 42.40] | 6.79 [5.79, 7.93] | 1.53 [0.76, 2.33] |
| emission | V2 | high | 591 | 72.48 [69.69, 75.37] | 65.50 [61.96, 69.01] | 6.98 [5.60, 8.52] | 3.45 [2.38, 4.65] |
| emission | V3 | low | 591 | 55.92 [52.72, 59.01] | 52.78 [49.54, 56.02] | 3.13 [2.30, 3.96] | 1.24 [0.67, 1.80] |
| emission | V3 | middle | 546 | 55.40 [52.24, 58.63] | 47.87 [44.54, 51.29] | 7.53 [6.37, 8.77] | 2.27 [1.44, 3.17] |
| emission | V3 | high | 591 | 55.43 [52.01, 58.85] | 49.18 [45.45, 52.80] | 6.24 [5.32, 7.25] | 2.71 [1.89, 3.56] |
| emission | C0 | low | 591 | 48.20 [45.49, 50.97] | 48.22 [45.52, 50.96] | -0.03 [-0.51, 0.48] | -1.92 [-2.50, -1.31] |
| emission | C0 | middle | 546 | 48.95 [45.92, 52.32] | 49.20 [46.16, 52.47] | -0.26 [-0.78, 0.29] | -5.51 [-6.59, -4.45] |
| emission | C0 | high | 591 | 49.59 [46.91, 52.47] | 49.69 [47.02, 52.50] | -0.10 [-0.58, 0.32] | -3.64 [-4.51, -2.86] |
| doublet | V0 | low | 558 | 26.19 [23.65, 28.87] | 24.99 [22.49, 27.61] | 1.20 [0.83, 1.59] | 0.00 [0.00, 0.00] |
| doublet | V0 | middle | 522 | 50.41 [47.04, 53.80] | 46.29 [42.98, 49.71] | 4.12 [3.34, 4.92] | 0.00 [0.00, 0.00] |
| doublet | V0 | high | 555 | 82.86 [80.89, 84.92] | 79.13 [76.79, 81.55] | 3.73 [3.00, 4.56] | 0.00 [0.00, 0.00] |
| doublet | V1 | low | 558 | 82.18 [79.98, 84.32] | 81.99 [79.78, 84.16] | 0.19 [0.11, 0.29] | -1.01 [-1.38, -0.66] |
| doublet | V1 | middle | 522 | 49.20 [45.66, 52.71] | 48.72 [45.23, 52.20] | 0.48 [0.32, 0.64] | -3.64 [-4.43, -2.90] |
| doublet | V1 | high | 555 | 20.21 [17.84, 22.67] | 19.11 [16.85, 21.50] | 1.10 [0.88, 1.32] | -2.63 [-3.46, -1.91] |
| doublet | V2 | low | 558 | 46.00 [42.74, 49.25] | 44.98 [41.78, 48.15] | 1.03 [0.64, 1.39] | -0.18 [-0.46, 0.10] |
| doublet | V2 | middle | 522 | 41.81 [38.51, 45.20] | 38.60 [35.32, 42.13] | 3.21 [2.50, 3.95] | -0.91 [-1.56, -0.26] |
| doublet | V2 | high | 555 | 69.12 [65.76, 72.45] | 66.34 [62.68, 69.94] | 2.78 [2.09, 3.52] | -0.95 [-1.75, -0.13] |
| doublet | V3 | low | 558 | 55.50 [52.13, 58.86] | 53.59 [50.27, 57.01] | 1.91 [1.22, 2.57] | 0.71 [0.26, 1.16] |
| doublet | V3 | middle | 522 | 53.55 [50.24, 56.94] | 47.84 [44.37, 51.34] | 5.71 [4.60, 6.85] | 1.60 [0.79, 2.41] |
| doublet | V3 | high | 555 | 56.15 [52.60, 59.57] | 49.65 [45.78, 53.40] | 6.50 [5.61, 7.47] | 2.77 [1.95, 3.55] |
| doublet | C0 | low | 558 | 52.56 [49.78, 55.36] | 52.42 [49.70, 55.25] | 0.14 [-0.33, 0.66] | -1.06 [-1.68, -0.44] |
| doublet | C0 | middle | 522 | 50.44 [47.97, 53.07] | 50.49 [47.97, 53.18] | -0.05 [-0.49, 0.39] | -4.17 [-5.12, -3.24] |
| doublet | C0 | high | 555 | 52.74 [49.86, 55.69] | 52.77 [49.79, 55.70] | -0.02 [-0.41, 0.37] | -3.75 [-4.60, -2.96] |
| slope | V0 | low | 591 | 25.80 [23.22, 28.33] | 24.53 [22.08, 26.95] | 1.27 [0.82, 1.75] | 0.00 [0.00, 0.00] |
| slope | V0 | middle | 546 | 46.95 [43.68, 50.20] | 46.35 [43.07, 49.59] | 0.60 [-0.13, 1.34] | 0.00 [0.00, 0.00] |
| slope | V0 | high | 591 | 77.73 [75.35, 80.15] | 78.85 [76.63, 81.18] | -1.11 [-1.78, -0.52] | 0.00 [0.00, 0.00] |
| slope | V1 | low | 591 | 82.18 [80.03, 84.32] | 82.27 [80.14, 84.41] | -0.09 [-0.20, 0.03] | -1.36 [-1.80, -0.93] |
| slope | V1 | middle | 546 | 49.54 [46.05, 52.89] | 48.74 [45.24, 52.14] | 0.79 [0.50, 1.11] | 0.19 [-0.46, 0.84] |
| slope | V1 | high | 591 | 19.27 [17.05, 21.62] | 18.90 [16.66, 21.15] | 0.37 [-0.13, 0.89] | 1.48 [0.94, 2.11] |
| slope | V2 | low | 591 | 46.37 [43.30, 49.50] | 44.67 [41.69, 47.88] | 1.70 [1.20, 2.24] | 0.43 [0.11, 0.75] |
| slope | V2 | middle | 546 | 41.48 [38.30, 44.94] | 38.99 [35.88, 42.40] | 2.49 [1.28, 3.68] | 1.89 [1.10, 2.69] |
| slope | V2 | high | 591 | 63.49 [59.82, 67.04] | 65.50 [61.96, 69.01] | -2.01 [-3.75, -0.28] | -0.90 [-2.31, 0.56] |
| slope | V3 | low | 591 | 54.88 [51.61, 58.12] | 52.78 [49.54, 56.02] | 2.09 [1.46, 2.76] | 0.82 [0.42, 1.24] |
| slope | V3 | middle | 546 | 49.13 [45.80, 52.57] | 47.87 [44.54, 51.29] | 1.26 [0.25, 2.27] | 0.65 [0.08, 1.25] |
| slope | V3 | high | 591 | 46.64 [42.96, 50.13] | 49.18 [45.45, 52.80] | -2.54 [-3.70, -1.43] | -1.43 [-2.22, -0.61] |
| slope | C0 | low | 591 | 51.70 [48.91, 54.48] | 51.67 [48.95, 54.51] | 0.03 [-0.34, 0.40] | -1.25 [-1.81, -0.65] |
| slope | C0 | middle | 546 | 49.57 [46.60, 52.66] | 49.48 [46.42, 52.52] | 0.09 [-0.30, 0.49] | -0.51 [-1.28, 0.28] |
| slope | C0 | high | 591 | 49.87 [46.90, 52.68] | 50.05 [47.02, 52.84] | -0.18 [-0.56, 0.21] | 0.93 [0.23, 1.71] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| trough | V0 | 2.28 [1.80, 2.79] | 0.00 [0.00, 0.00] |
| trough | V1 | 1.79 [1.46, 2.16] | -0.48 [-1.03, 0.01] |
| trough | V2 | 5.40 [4.39, 6.55] | 3.12 [2.27, 4.12] |
| trough | V3 | 3.89 [3.23, 4.61] | 1.61 [1.03, 2.22] |
| trough | C0 | 0.21 [-0.16, 0.59] | -2.06 [-2.60, -1.45] |
| emission | V0 | 1.64 [0.76, 2.56] | 0.00 [0.00, 0.00] |
| emission | V1 | 0.81 [0.52, 1.12] | -0.83 [-1.68, -0.02] |
| emission | V2 | 4.95 [3.50, 6.56] | 3.31 [2.26, 4.55] |
| emission | V3 | 3.11 [1.85, 4.49] | 1.48 [0.52, 2.48] |
| emission | C0 | -0.08 [-0.69, 0.51] | -1.56 [-2.36, -0.42] |
| doublet | V0 | 2.53 [1.67, 3.43] | 0.00 [0.00, 0.00] |
| doublet | V1 | 0.91 [0.66, 1.16] | -1.62 [-2.52, -0.81] |
| doublet | V2 | 1.75 [0.99, 2.58] | -0.77 [-1.61, 0.10] |
| doublet | V3 | 4.59 [3.52, 5.73] | 2.06 [1.20, 2.92] |
| doublet | C0 | -0.16 [-0.71, 0.39] | -2.36 [-3.20, -1.32] |
| slope | V0 | -2.39 [-3.16, -1.65] | 0.00 [0.00, 0.00] |
| slope | V1 | 0.46 [-0.05, 0.97] | -1.93 [-2.96, -0.87] |
| slope | V2 | -3.71 [-5.49, -1.89] | 1.33 [-0.17, 2.76] |
| slope | V3 | -4.63 [-5.98, -3.31] | 2.25 [1.33, 3.20] |
| slope | C0 | -0.21 [-0.72, 0.29] | -2.18 [-2.94, -1.27] |

#### Trough

| Cell | Eligible / attempted | Unsupported | Normalization failures |
| --- | --- | --- | --- |
| trough-0.10 | 576 / 576 | 0 | 0 |
| trough-0.25 | 576 / 576 | 0 | 0 |
| trough-0.50 | 576 / 576 | 0 | 0 |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| trough-0.10 | V0 | low | 197 | 24.25 [21.81, 26.74] | 24.53 [22.08, 26.95] | -0.28 [-0.42, -0.14] | 0.00 [0.00, 0.00] |
| trough-0.10 | V0 | middle | 182 | 46.23 [42.99, 49.45] | 46.35 [43.07, 49.59] | -0.11 [-0.34, 0.11] | 0.00 [0.00, 0.00] |
| trough-0.10 | V0 | high | 197 | 78.97 [76.71, 81.27] | 78.85 [76.63, 81.18] | 0.12 [-0.11, 0.34] | 0.00 [0.00, 0.00] |
| trough-0.10 | V1 | low | 197 | 82.22 [80.11, 84.35] | 82.27 [80.14, 84.41] | -0.05 [-0.11, 0.01] | 0.23 [0.09, 0.38] |
| trough-0.10 | V1 | middle | 182 | 48.74 [45.27, 52.14] | 48.74 [45.24, 52.14] | -0.01 [-0.11, 0.09] | 0.10 [-0.12, 0.33] |
| trough-0.10 | V1 | high | 197 | 19.03 [16.79, 21.31] | 18.90 [16.66, 21.15] | 0.13 [0.01, 0.26] | 0.01 [-0.22, 0.25] |
| trough-0.10 | V2 | low | 197 | 44.26 [41.29, 47.46] | 44.67 [41.69, 47.88] | -0.41 [-0.57, -0.26] | -0.13 [-0.32, 0.04] |
| trough-0.10 | V2 | middle | 182 | 39.09 [35.93, 42.53] | 38.99 [35.88, 42.40] | 0.10 [-0.12, 0.34] | 0.22 [-0.04, 0.47] |
| trough-0.10 | V2 | high | 197 | 65.85 [62.36, 69.33] | 65.50 [61.96, 69.01] | 0.34 [-0.02, 0.74] | 0.22 [-0.13, 0.62] |
| trough-0.10 | V3 | low | 197 | 52.15 [48.92, 55.45] | 52.78 [49.54, 56.02] | -0.63 [-0.87, -0.40] | -0.35 [-0.57, -0.14] |
| trough-0.10 | V3 | middle | 182 | 47.73 [44.44, 51.16] | 47.87 [44.54, 51.29] | -0.15 [-0.38, 0.08] | -0.03 [-0.25, 0.20] |
| trough-0.10 | V3 | high | 197 | 49.48 [45.78, 53.16] | 49.18 [45.45, 52.80] | 0.30 [0.06, 0.56] | 0.18 [-0.07, 0.47] |
| trough-0.10 | C0 | low | 197 | 48.57 [43.92, 52.96] | 48.66 [43.96, 53.10] | -0.09 [-0.27, 0.10] | 0.19 [-0.06, 0.44] |
| trough-0.10 | C0 | middle | 182 | 51.09 [46.07, 55.97] | 51.17 [46.17, 56.07] | -0.08 [-0.28, 0.12] | 0.03 [-0.28, 0.34] |
| trough-0.10 | C0 | high | 197 | 49.35 [44.51, 54.15] | 49.32 [44.44, 54.04] | 0.03 [-0.14, 0.19] | -0.09 [-0.37, 0.20] |
| trough-0.25 | V0 | low | 197 | 24.05 [21.63, 26.52] | 24.53 [22.08, 26.95] | -0.48 [-0.69, -0.28] | 0.00 [0.00, 0.00] |
| trough-0.25 | V0 | middle | 182 | 46.95 [43.71, 50.27] | 46.35 [43.07, 49.59] | 0.61 [0.17, 1.02] | 0.00 [0.00, 0.00] |
| trough-0.25 | V0 | high | 197 | 80.05 [77.88, 82.24] | 78.85 [76.63, 81.18] | 1.21 [0.81, 1.64] | 0.00 [0.00, 0.00] |
| trough-0.25 | V1 | low | 197 | 82.19 [80.05, 84.34] | 82.27 [80.14, 84.41] | -0.08 [-0.17, 0.01] | 0.40 [0.20, 0.61] |
| trough-0.25 | V1 | middle | 182 | 48.97 [45.48, 52.36] | 48.74 [45.24, 52.14] | 0.23 [0.06, 0.42] | -0.38 [-0.78, 0.02] |
| trough-0.25 | V1 | high | 197 | 19.90 [17.58, 22.23] | 18.90 [16.66, 21.15] | 1.00 [0.73, 1.31] | -0.20 [-0.68, 0.23] |
| trough-0.25 | V2 | low | 197 | 43.92 [40.94, 47.07] | 44.67 [41.69, 47.88] | -0.75 [-1.02, -0.49] | -0.27 [-0.53, -0.03] |
| trough-0.25 | V2 | middle | 182 | 40.24 [37.04, 43.63] | 38.99 [35.88, 42.40] | 1.25 [0.68, 1.86] | 0.65 [0.19, 1.14] |
| trough-0.25 | V2 | high | 197 | 68.60 [65.19, 71.93] | 65.50 [61.96, 69.01] | 3.09 [2.31, 4.02] | 1.88 [1.15, 2.74] |
| trough-0.25 | V3 | low | 197 | 51.69 [48.46, 54.96] | 52.78 [49.54, 56.02] | -1.10 [-1.52, -0.69] | -0.62 [-0.94, -0.30] |
| trough-0.25 | V3 | middle | 182 | 48.77 [45.40, 52.24] | 47.87 [44.54, 51.29] | 0.90 [0.36, 1.42] | 0.29 [-0.07, 0.69] |
| trough-0.25 | V3 | high | 197 | 51.04 [47.42, 54.71] | 49.18 [45.45, 52.80] | 1.86 [1.38, 2.40] | 0.65 [0.19, 1.12] |
| trough-0.25 | C0 | low | 197 | 53.86 [49.54, 58.25] | 54.04 [49.65, 58.41] | -0.18 [-0.58, 0.19] | 0.30 [-0.11, 0.69] |
| trough-0.25 | C0 | middle | 182 | 48.90 [44.30, 53.45] | 48.95 [44.24, 53.47] | -0.05 [-0.36, 0.25] | -0.66 [-1.22, -0.11] |
| trough-0.25 | C0 | high | 197 | 49.48 [44.66, 54.22] | 49.40 [44.67, 54.09] | 0.07 [-0.25, 0.42] | -1.13 [-1.68, -0.60] |
| trough-0.50 | V0 | low | 197 | 24.15 [21.78, 26.60] | 24.53 [22.08, 26.95] | -0.38 [-0.74, -0.01] | 0.00 [0.00, 0.00] |
| trough-0.50 | V0 | middle | 182 | 50.00 [46.59, 53.29] | 46.35 [43.07, 49.59] | 3.65 [2.92, 4.40] | 0.00 [0.00, 0.00] |
| trough-0.50 | V0 | high | 197 | 83.21 [81.29, 85.15] | 78.85 [76.63, 81.18] | 4.37 [3.48, 5.34] | 0.00 [0.00, 0.00] |
| trough-0.50 | V1 | low | 197 | 82.32 [80.16, 84.46] | 82.27 [80.14, 84.41] | 0.05 [-0.09, 0.19] | 0.43 [0.10, 0.76] |
| trough-0.50 | V1 | middle | 182 | 50.24 [46.69, 53.66] | 48.74 [45.24, 52.14] | 1.49 [1.12, 1.87] | -2.16 [-2.89, -1.49] |
| trough-0.50 | V1 | high | 197 | 23.06 [20.40, 25.76] | 18.90 [16.66, 21.15] | 4.16 [3.44, 4.91] | -0.21 [-1.26, 0.76] |
| trough-0.50 | V2 | low | 197 | 44.26 [41.23, 47.45] | 44.67 [41.69, 47.88] | -0.41 [-0.87, 0.04] | -0.04 [-0.38, 0.29] |
| trough-0.50 | V2 | middle | 182 | 44.77 [41.38, 48.15] | 38.99 [35.88, 42.40] | 5.79 [4.55, 7.05] | 2.13 [1.25, 3.06] |
| trough-0.50 | V2 | high | 197 | 76.69 [73.88, 79.51] | 65.50 [61.96, 69.01] | 11.19 [9.15, 13.45] | 6.82 [5.04, 8.88] |
| trough-0.50 | V3 | low | 197 | 51.99 [48.70, 55.31] | 52.78 [49.54, 56.02] | -0.79 [-1.42, -0.18] | -0.42 [-0.85, 0.03] |
| trough-0.50 | V3 | middle | 182 | 53.24 [49.78, 56.82] | 47.87 [44.54, 51.29] | 5.37 [4.24, 6.50] | 1.71 [0.94, 2.53] |
| trough-0.50 | V3 | high | 197 | 56.17 [52.63, 59.60] | 49.18 [45.45, 52.80] | 6.99 [5.99, 8.12] | 2.62 [1.54, 3.70] |
| trough-0.50 | C0 | low | 197 | 53.66 [49.13, 58.05] | 53.31 [48.80, 57.77] | 0.35 [-0.44, 1.21] | 0.73 [-0.17, 1.66] |
| trough-0.50 | C0 | middle | 182 | 53.19 [48.01, 58.35] | 52.78 [47.56, 57.91] | 0.41 [-0.17, 1.03] | -3.24 [-4.19, -2.29] |
| trough-0.50 | C0 | high | 197 | 52.69 [48.03, 57.58] | 52.06 [47.36, 56.95] | 0.63 [0.03, 1.30] | -3.73 [-4.79, -2.65] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| trough-0.10 | V0 | 0.40 [0.13, 0.66] | 0.00 [0.00, 0.00] |
| trough-0.10 | V1 | 0.18 [0.05, 0.32] | -0.22 [-0.49, 0.06] |
| trough-0.10 | V2 | 0.75 [0.36, 1.18] | 0.35 [-0.04, 0.79] |
| trough-0.10 | V3 | 0.93 [0.60, 1.28] | 0.53 [0.20, 0.87] |
| trough-0.10 | C0 | 0.11 [-0.13, 0.34] | -0.29 [-0.56, 0.08] |
| trough-0.25 | V0 | 1.69 [1.25, 2.16] | 0.00 [0.00, 0.00] |
| trough-0.25 | V1 | 1.08 [0.79, 1.41] | -0.60 [-1.14, -0.11] |
| trough-0.25 | V2 | 3.84 [2.98, 4.83] | 2.15 [1.36, 3.04] |
| trough-0.25 | V3 | 2.95 [2.31, 3.64] | 1.27 [0.69, 1.85] |
| trough-0.25 | C0 | 0.25 [-0.24, 0.75] | -1.44 [-1.97, -0.79] |
| trough-0.50 | V0 | 4.74 [3.77, 5.80] | 0.00 [0.00, 0.00] |
| trough-0.50 | V1 | 4.11 [3.40, 4.89] | -0.63 [-1.74, 0.39] |
| trough-0.50 | V2 | 11.60 [9.54, 14.01] | 6.86 [5.06, 8.97] |
| trough-0.50 | V3 | 7.78 [6.59, 9.15] | 3.04 [1.87, 4.25] |
| trough-0.50 | C0 | 0.28 [-0.67, 1.24] | -4.46 [-5.47, -3.05] |

#### Emission

| Cell | Eligible / attempted | Unsupported | Normalization failures |
| --- | --- | --- | --- |
| emission-0.15 | 576 / 576 | 0 | 0 |
| emission-0.40 | 576 / 576 | 0 | 0 |
| emission-0.80 | 576 / 576 | 0 | 0 |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| emission-0.15 | V0 | low | 197 | 24.75 [22.30, 27.16] | 24.53 [22.08, 26.95] | 0.22 [0.04, 0.39] | 0.00 [0.00, 0.00] |
| emission-0.15 | V0 | middle | 182 | 46.84 [43.50, 50.06] | 46.35 [43.07, 49.59] | 0.50 [0.14, 0.85] | 0.00 [0.00, 0.00] |
| emission-0.15 | V0 | high | 197 | 78.98 [76.75, 81.26] | 78.85 [76.63, 81.18] | 0.13 [-0.15, 0.40] | 0.00 [0.00, 0.00] |
| emission-0.15 | V1 | low | 197 | 82.24 [80.12, 84.38] | 82.27 [80.14, 84.41] | -0.02 [-0.08, 0.02] | -0.24 [-0.41, -0.07] |
| emission-0.15 | V1 | middle | 182 | 48.74 [45.28, 52.15] | 48.74 [45.24, 52.14] | 0.00 [-0.09, 0.08] | -0.50 [-0.84, -0.15] |
| emission-0.15 | V1 | high | 197 | 18.81 [16.60, 21.05] | 18.90 [16.66, 21.15] | -0.08 [-0.23, 0.06] | -0.21 [-0.52, 0.07] |
| emission-0.15 | V2 | low | 197 | 44.88 [41.88, 48.06] | 44.67 [41.69, 47.88] | 0.21 [-0.01, 0.40] | -0.01 [-0.21, 0.19] |
| emission-0.15 | V2 | middle | 182 | 39.59 [36.49, 43.04] | 38.99 [35.88, 42.40] | 0.60 [0.25, 0.96] | 0.10 [-0.23, 0.45] |
| emission-0.15 | V2 | high | 197 | 65.82 [62.31, 69.30] | 65.50 [61.96, 69.01] | 0.31 [-0.17, 0.80] | 0.18 [-0.27, 0.63] |
| emission-0.15 | V3 | low | 197 | 53.17 [49.98, 56.29] | 52.78 [49.54, 56.02] | 0.39 [0.06, 0.73] | 0.17 [-0.11, 0.46] |
| emission-0.15 | V3 | middle | 182 | 48.36 [45.03, 51.74] | 47.87 [44.54, 51.29] | 0.49 [0.06, 0.92] | 0.00 [-0.37, 0.37] |
| emission-0.15 | V3 | high | 197 | 49.30 [45.60, 53.06] | 49.18 [45.45, 52.80] | 0.12 [-0.28, 0.52] | -0.01 [-0.37, 0.34] |
| emission-0.15 | C0 | low | 197 | 50.21 [45.28, 55.25] | 50.23 [45.29, 55.28] | -0.02 [-0.24, 0.21] | -0.24 [-0.53, 0.05] |
| emission-0.15 | C0 | middle | 182 | 47.30 [42.45, 52.09] | 47.41 [42.54, 52.14] | -0.12 [-0.43, 0.21] | -0.61 [-1.05, -0.14] |
| emission-0.15 | C0 | high | 197 | 48.89 [44.34, 53.63] | 48.90 [44.32, 53.61] | -0.01 [-0.26, 0.25] | -0.14 [-0.53, 0.24] |
| emission-0.40 | V0 | low | 197 | 25.78 [23.23, 28.30] | 24.53 [22.08, 26.95] | 1.25 [0.86, 1.66] | 0.00 [0.00, 0.00] |
| emission-0.40 | V0 | middle | 182 | 49.83 [46.43, 53.13] | 46.35 [43.07, 49.59] | 3.48 [2.68, 4.35] | 0.00 [0.00, 0.00] |
| emission-0.40 | V0 | high | 197 | 81.41 [79.34, 83.48] | 78.85 [76.63, 81.18] | 2.56 [1.83, 3.39] | 0.00 [0.00, 0.00] |
| emission-0.40 | V1 | low | 197 | 82.36 [80.26, 84.48] | 82.27 [80.14, 84.41] | 0.09 [-0.02, 0.21] | -1.16 [-1.56, -0.79] |
| emission-0.40 | V1 | middle | 182 | 49.10 [45.61, 52.49] | 48.74 [45.24, 52.14] | 0.36 [0.18, 0.54] | -3.13 [-3.96, -2.37] |
| emission-0.40 | V1 | high | 197 | 19.34 [17.14, 21.65] | 18.90 [16.66, 21.15] | 0.44 [0.19, 0.70] | -2.12 [-2.95, -1.40] |
| emission-0.40 | V2 | low | 197 | 45.87 [42.87, 49.02] | 44.67 [41.69, 47.88] | 1.20 [0.75, 1.66] | -0.05 [-0.44, 0.34] |
| emission-0.40 | V2 | middle | 182 | 43.10 [39.81, 46.49] | 38.99 [35.88, 42.40] | 4.11 [3.22, 5.05] | 0.62 [-0.13, 1.34] |
| emission-0.40 | V2 | high | 197 | 70.00 [66.78, 73.29] | 65.50 [61.96, 69.01] | 4.50 [3.25, 5.97] | 1.94 [0.84, 3.19] |
| emission-0.40 | V3 | low | 197 | 54.93 [51.74, 58.04] | 52.78 [49.54, 56.02] | 2.15 [1.41, 2.90] | 0.90 [0.35, 1.45] |
| emission-0.40 | V3 | middle | 182 | 52.48 [49.20, 55.80] | 47.87 [44.54, 51.29] | 4.61 [3.56, 5.76] | 1.13 [0.32, 2.00] |
| emission-0.40 | V3 | high | 197 | 52.90 [49.40, 56.40] | 49.18 [45.45, 52.80] | 3.72 [2.85, 4.70] | 1.16 [0.31, 2.03] |
| emission-0.40 | C0 | low | 197 | 46.29 [41.68, 51.06] | 46.08 [41.47, 50.84] | 0.20 [-0.42, 0.94] | -1.05 [-1.79, -0.22] |
| emission-0.40 | C0 | middle | 182 | 51.76 [46.87, 56.58] | 51.88 [47.13, 56.75] | -0.12 [-0.75, 0.52] | -3.61 [-4.73, -2.54] |
| emission-0.40 | C0 | high | 197 | 53.31 [48.47, 58.15] | 53.71 [48.94, 58.57] | -0.40 [-0.97, 0.17] | -2.96 [-3.91, -2.11] |
| emission-0.80 | V0 | low | 197 | 28.75 [25.97, 31.45] | 24.53 [22.08, 26.95] | 4.22 [3.35, 5.04] | 0.00 [0.00, 0.00] |
| emission-0.80 | V0 | middle | 182 | 58.14 [54.50, 61.51] | 46.35 [43.07, 49.59] | 11.79 [10.16, 13.54] | 0.00 [0.00, 0.00] |
| emission-0.80 | V0 | high | 197 | 86.75 [85.07, 88.50] | 78.85 [76.63, 81.18] | 7.91 [6.58, 9.36] | 0.00 [0.00, 0.00] |
| emission-0.80 | V1 | low | 197 | 82.79 [80.76, 84.87] | 82.27 [80.14, 84.41] | 0.52 [0.32, 0.72] | -3.70 [-4.50, -2.90] |
| emission-0.80 | V1 | middle | 182 | 50.28 [46.75, 53.73] | 48.74 [45.24, 52.14] | 1.54 [1.17, 1.93] | -10.25 [-11.94, -8.73] |
| emission-0.80 | V1 | high | 197 | 21.56 [19.05, 24.03] | 18.90 [16.66, 21.15] | 2.67 [2.13, 3.23] | -5.24 [-6.62, -4.01] |
| emission-0.80 | V2 | low | 197 | 49.34 [46.17, 52.42] | 44.67 [41.69, 47.88] | 4.67 [3.71, 5.60] | 0.45 [-0.15, 1.09] |
| emission-0.80 | V2 | middle | 182 | 54.65 [51.15, 58.06] | 38.99 [35.88, 42.40] | 15.66 [13.60, 17.92] | 3.87 [2.28, 5.55] |
| emission-0.80 | V2 | high | 197 | 81.63 [79.20, 83.99] | 65.50 [61.96, 69.01] | 16.12 [13.36, 19.26] | 8.22 [6.07, 10.69] |
| emission-0.80 | V3 | low | 197 | 59.64 [56.41, 62.80] | 52.78 [49.54, 56.02] | 6.85 [5.33, 8.34] | 2.64 [1.65, 3.66] |
| emission-0.80 | V3 | middle | 182 | 65.35 [61.99, 68.80] | 47.87 [44.54, 51.29] | 17.48 [15.26, 19.86] | 5.69 [3.86, 7.53] |
| emission-0.80 | V3 | high | 197 | 64.08 [60.70, 67.42] | 49.18 [45.45, 52.80] | 14.90 [13.09, 16.82] | 6.99 [5.34, 8.76] |
| emission-0.80 | C0 | low | 197 | 48.09 [43.51, 52.67] | 48.35 [43.72, 52.78] | -0.26 [-1.41, 0.95] | -4.48 [-5.79, -3.13] |
| emission-0.80 | C0 | middle | 182 | 47.78 [42.83, 53.09] | 48.31 [43.25, 53.85] | -0.53 [-1.86, 0.92] | -12.33 [-14.45, -10.19] |
| emission-0.80 | C0 | high | 197 | 46.57 [41.58, 51.29] | 46.47 [41.64, 51.21] | 0.10 [-1.12, 1.27] | -7.81 [-9.63, -6.13] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| emission-0.15 | V0 | -0.09 [-0.40, 0.24] | 0.00 [0.00, 0.00] |
| emission-0.15 | V1 | -0.06 [-0.21, 0.09] | -0.03 [-0.33, 0.13] |
| emission-0.15 | V2 | 0.11 [-0.43, 0.63] | 0.02 [-0.28, 0.54] |
| emission-0.15 | V3 | -0.27 [-0.79, 0.27] | 0.18 [-0.17, 0.58] |
| emission-0.15 | C0 | 0.01 [-0.32, 0.36] | -0.07 [-0.31, 0.29] |
| emission-0.40 | V0 | 1.31 [0.46, 2.25] | 0.00 [0.00, 0.00] |
| emission-0.40 | V1 | 0.35 [0.09, 0.62] | -0.97 [-1.86, -0.13] |
| emission-0.40 | V2 | 3.30 [1.95, 4.76] | 1.98 [0.84, 3.27] |
| emission-0.40 | V3 | 1.57 [0.44, 2.85] | 0.26 [-0.68, 1.25] |
| emission-0.40 | C0 | -0.61 [-1.46, 0.17] | -0.71 [-1.79, 0.53] |
| emission-0.80 | V0 | 3.69 [2.06, 5.41] | 0.00 [0.00, 0.00] |
| emission-0.80 | V1 | 2.14 [1.55, 2.76] | -1.54 [-3.16, -0.04] |
| emission-0.80 | V2 | 11.46 [8.58, 14.70] | 7.77 [5.59, 10.30] |
| emission-0.80 | V3 | 8.04 [5.67, 10.51] | 4.36 [2.48, 6.34] |
| emission-0.80 | C0 | 0.36 [-1.21, 1.80] | -3.33 [-4.90, -1.12] |

#### Doublet

| Cell | Eligible / attempted | Unsupported | Normalization failures |
| --- | --- | --- | --- |
| doublet-0.20 | 545 / 576 | 31 | 0 |
| doublet-0.45 | 545 / 576 | 31 | 0 |
| doublet-0.75 | 545 / 576 | 31 | 0 |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| doublet-0.20 | V0 | low | 186 | 24.93 [22.48, 27.49] | 24.99 [22.49, 27.61] | -0.05 [-0.28, 0.17] | 0.00 [0.00, 0.00] |
| doublet-0.20 | V0 | middle | 174 | 46.61 [43.32, 50.02] | 46.29 [42.98, 49.71] | 0.32 [-0.14, 0.76] | 0.00 [0.00, 0.00] |
| doublet-0.20 | V0 | high | 185 | 80.06 [77.84, 82.41] | 79.13 [76.79, 81.55] | 0.93 [0.60, 1.32] | 0.00 [0.00, 0.00] |
| doublet-0.20 | V1 | low | 186 | 82.03 [79.82, 84.18] | 81.99 [79.78, 84.16] | 0.04 [-0.01, 0.10] | 0.09 [-0.12, 0.30] |
| doublet-0.20 | V1 | middle | 174 | 48.77 [45.28, 52.28] | 48.72 [45.23, 52.20] | 0.05 [-0.03, 0.14] | -0.27 [-0.71, 0.15] |
| doublet-0.20 | V1 | high | 185 | 19.35 [17.06, 21.79] | 19.11 [16.85, 21.50] | 0.23 [0.11, 0.36] | -0.70 [-1.10, -0.35] |
| doublet-0.20 | V2 | low | 186 | 44.86 [41.66, 48.07] | 44.98 [41.78, 48.15] | -0.12 [-0.34, 0.11] | -0.07 [-0.29, 0.16] |
| doublet-0.20 | V2 | middle | 174 | 38.86 [35.64, 42.37] | 38.60 [35.32, 42.13] | 0.25 [-0.09, 0.58] | -0.07 [-0.46, 0.31] |
| doublet-0.20 | V2 | high | 185 | 66.99 [63.38, 70.50] | 66.34 [62.68, 69.94] | 0.65 [0.37, 0.98] | -0.28 [-0.67, 0.10] |
| doublet-0.20 | V3 | low | 186 | 53.49 [50.08, 56.95] | 53.59 [50.27, 57.01] | -0.11 [-0.45, 0.23] | -0.05 [-0.34, 0.23] |
| doublet-0.20 | V3 | middle | 174 | 48.35 [44.94, 51.84] | 47.84 [44.37, 51.34] | 0.51 [-0.13, 1.07] | 0.19 [-0.24, 0.56] |
| doublet-0.20 | V3 | high | 185 | 51.02 [47.18, 54.73] | 49.65 [45.78, 53.40] | 1.36 [0.89, 1.85] | 0.43 [-0.05, 0.89] |
| doublet-0.20 | C0 | low | 186 | 51.68 [46.92, 56.66] | 51.58 [46.75, 56.65] | 0.10 [-0.22, 0.40] | 0.15 [-0.25, 0.54] |
| doublet-0.20 | C0 | middle | 174 | 51.97 [46.93, 56.86] | 52.01 [47.01, 56.87] | -0.04 [-0.37, 0.27] | -0.36 [-0.93, 0.19] |
| doublet-0.20 | C0 | high | 185 | 51.41 [46.52, 56.60] | 51.58 [46.68, 56.75] | -0.17 [-0.48, 0.12] | -1.10 [-1.56, -0.66] |
| doublet-0.45 | V0 | low | 186 | 25.84 [23.30, 28.48] | 24.99 [22.49, 27.61] | 0.86 [0.48, 1.23] | 0.00 [0.00, 0.00] |
| doublet-0.45 | V0 | middle | 174 | 49.31 [45.96, 52.74] | 46.29 [42.98, 49.71] | 3.02 [2.25, 3.84] | 0.00 [0.00, 0.00] |
| doublet-0.45 | V0 | high | 185 | 82.67 [80.63, 84.77] | 79.13 [76.79, 81.55] | 3.54 [2.74, 4.48] | 0.00 [0.00, 0.00] |
| doublet-0.45 | V1 | low | 186 | 82.13 [79.91, 84.27] | 81.99 [79.78, 84.16] | 0.14 [0.04, 0.25] | -0.72 [-1.08, -0.35] |
| doublet-0.45 | V1 | middle | 174 | 49.02 [45.47, 52.53] | 48.72 [45.23, 52.20] | 0.30 [0.14, 0.47] | -2.72 [-3.51, -1.99] |
| doublet-0.45 | V1 | high | 185 | 20.00 [17.66, 22.40] | 19.11 [16.85, 21.50] | 0.89 [0.65, 1.14] | -2.65 [-3.60, -1.85] |
| doublet-0.45 | V2 | low | 186 | 45.52 [42.27, 48.75] | 44.98 [41.78, 48.15] | 0.54 [0.16, 0.91] | -0.32 [-0.65, 0.02] |
| doublet-0.45 | V2 | middle | 174 | 40.90 [37.63, 44.33] | 38.60 [35.32, 42.13] | 2.30 [1.57, 3.02] | -0.72 [-1.45, -0.05] |
| doublet-0.45 | V2 | high | 185 | 68.49 [64.99, 71.92] | 66.34 [62.68, 69.94] | 2.15 [1.53, 2.80] | -1.39 [-2.25, -0.53] |
| doublet-0.45 | V3 | low | 186 | 54.84 [51.42, 58.23] | 53.59 [50.27, 57.01] | 1.24 [0.56, 1.90] | 0.39 [-0.07, 0.85] |
| doublet-0.45 | V3 | middle | 174 | 51.88 [48.49, 55.39] | 47.84 [44.37, 51.34] | 4.04 [2.89, 5.14] | 1.02 [0.20, 1.79] |
| doublet-0.45 | V3 | high | 185 | 55.21 [51.61, 58.73] | 49.65 [45.78, 53.40] | 5.55 [4.63, 6.56] | 2.01 [1.11, 2.86] |
| doublet-0.45 | C0 | low | 186 | 55.95 [51.50, 60.76] | 55.83 [51.45, 60.54] | 0.12 [-0.62, 0.92] | -0.74 [-1.51, 0.11] |
| doublet-0.45 | C0 | middle | 174 | 49.69 [45.17, 54.11] | 49.74 [45.18, 54.20] | -0.06 [-0.74, 0.64] | -3.08 [-4.12, -2.04] |
| doublet-0.45 | C0 | high | 185 | 57.29 [52.09, 62.57] | 57.18 [51.91, 62.47] | 0.11 [-0.50, 0.74] | -3.43 [-4.53, -2.45] |
| doublet-0.75 | V0 | low | 186 | 27.78 [25.16, 30.55] | 24.99 [22.49, 27.61] | 2.80 [2.16, 3.52] | 0.00 [0.00, 0.00] |
| doublet-0.75 | V0 | middle | 174 | 55.30 [51.87, 58.79] | 46.29 [42.98, 49.71] | 9.01 [7.65, 10.43] | 0.00 [0.00, 0.00] |
| doublet-0.75 | V0 | high | 185 | 85.84 [84.08, 87.74] | 79.13 [76.79, 81.55] | 6.71 [5.51, 8.06] | 0.00 [0.00, 0.00] |
| doublet-0.75 | V1 | low | 186 | 82.39 [80.20, 84.49] | 81.99 [79.78, 84.16] | 0.39 [0.25, 0.56] | -2.41 [-3.09, -1.79] |
| doublet-0.75 | V1 | middle | 174 | 49.81 [46.28, 53.31] | 48.72 [45.23, 52.20] | 1.09 [0.80, 1.40] | -7.92 [-9.33, -6.64] |
| doublet-0.75 | V1 | high | 185 | 21.27 [18.75, 23.84] | 19.11 [16.85, 21.50] | 2.16 [1.78, 2.55] | -4.54 [-5.84, -3.38] |
| doublet-0.75 | V2 | low | 186 | 47.63 [44.31, 50.98] | 44.98 [41.78, 48.15] | 2.65 [1.99, 3.31] | -0.14 [-0.67, 0.35] |
| doublet-0.75 | V2 | middle | 174 | 45.68 [42.35, 49.04] | 38.60 [35.32, 42.13] | 7.08 [5.86, 8.34] | -1.93 [-3.15, -0.76] |
| doublet-0.75 | V2 | high | 185 | 71.87 [68.69, 74.89] | 66.34 [62.68, 69.94] | 5.53 [4.28, 6.92] | -1.18 [-2.56, 0.22] |
| doublet-0.75 | V3 | low | 186 | 58.18 [54.70, 61.61] | 53.59 [50.27, 57.01] | 4.59 [3.40, 5.67] | 1.79 [1.01, 2.58] |
| doublet-0.75 | V3 | middle | 174 | 60.43 [56.95, 63.84] | 47.84 [44.37, 51.34] | 12.59 [10.72, 14.52] | 3.59 [2.08, 5.09] |
| doublet-0.75 | V3 | high | 185 | 62.22 [58.86, 65.58] | 49.65 [45.78, 53.40] | 12.57 [11.03, 14.31] | 5.86 [4.49, 7.32] |
| doublet-0.75 | C0 | low | 186 | 50.06 [45.56, 54.93] | 49.86 [45.16, 54.89] | 0.20 [-0.95, 1.52] | -2.60 [-4.06, -1.07] |
| doublet-0.75 | C0 | middle | 174 | 49.67 [44.90, 54.41] | 49.73 [44.78, 54.41] | -0.05 [-1.06, 1.03] | -9.06 [-10.79, -7.32] |
| doublet-0.75 | C0 | high | 185 | 49.53 [45.13, 54.25] | 49.54 [45.12, 54.30] | -0.01 [-0.94, 0.94] | -6.72 [-8.19, -5.22] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| doublet-0.20 | V0 | 0.99 [0.58, 1.41] | 0.00 [0.00, 0.00] |
| doublet-0.20 | V1 | 0.20 [0.06, 0.34] | -0.79 [-1.21, -0.38] |
| doublet-0.20 | V2 | 0.77 [0.41, 1.16] | -0.22 [-0.65, 0.24] |
| doublet-0.20 | V3 | 1.47 [0.85, 2.08] | 0.48 [-0.08, 1.01] |
| doublet-0.20 | C0 | -0.26 [-0.68, 0.12] | -0.72 [-1.23, -0.14] |
| doublet-0.45 | V0 | 2.68 [1.78, 3.68] | 0.00 [0.00, 0.00] |
| doublet-0.45 | V1 | 0.76 [0.50, 1.03] | -1.93 [-2.92, -1.04] |
| doublet-0.45 | V2 | 1.61 [0.89, 2.37] | -1.08 [-1.99, -0.17] |
| doublet-0.45 | V3 | 4.31 [3.17, 5.53] | 1.63 [0.68, 2.57] |
| doublet-0.45 | C0 | -0.01 [-0.95, 0.84] | -2.67 [-3.36, -1.30] |
| doublet-0.75 | V0 | 3.91 [2.47, 5.37] | 0.00 [0.00, 0.00] |
| doublet-0.75 | V1 | 1.77 [1.35, 2.20] | -2.14 [-3.60, -0.76] |
| doublet-0.75 | V2 | 2.88 [1.50, 4.38] | -1.03 [-2.45, 0.46] |
| doublet-0.75 | V3 | 7.98 [6.16, 9.91] | 4.07 [2.64, 5.54] |
| doublet-0.75 | C0 | -0.21 [-1.67, 1.16] | -3.69 [-4.98, -1.50] |

#### Slope

| Cell | Eligible / attempted | Unsupported | Normalization failures |
| --- | --- | --- | --- |
| slope-0.04 | 576 / 576 | 0 | 0 |
| slope-0.10 | 576 / 576 | 0 | 0 |
| slope-0.20 | 576 / 576 | 0 | 0 |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| slope-0.04 | V0 | low | 197 | 24.64 [22.22, 27.12] | 24.53 [22.08, 26.95] | 0.11 [-0.12, 0.33] | 0.00 [0.00, 0.00] |
| slope-0.04 | V0 | middle | 182 | 45.92 [42.66, 49.12] | 46.35 [43.07, 49.59] | -0.43 [-0.83, -0.04] | 0.00 [0.00, 0.00] |
| slope-0.04 | V0 | high | 197 | 77.93 [75.61, 80.33] | 78.85 [76.63, 81.18] | -0.92 [-1.31, -0.59] | 0.00 [0.00, 0.00] |
| slope-0.04 | V1 | low | 197 | 82.19 [80.06, 84.34] | 82.27 [80.14, 84.41] | -0.08 [-0.16, 0.00] | -0.18 [-0.40, 0.03] |
| slope-0.04 | V1 | middle | 182 | 48.90 [45.44, 52.31] | 48.74 [45.24, 52.14] | 0.16 [0.02, 0.32] | 0.59 [0.23, 0.96] |
| slope-0.04 | V1 | high | 197 | 18.65 [16.46, 20.91] | 18.90 [16.66, 21.15] | -0.24 [-0.49, 0.02] | 0.67 [0.30, 1.08] |
| slope-0.04 | V2 | low | 197 | 44.86 [41.84, 48.05] | 44.67 [41.69, 47.88] | 0.19 [-0.03, 0.42] | 0.09 [-0.17, 0.32] |
| slope-0.04 | V2 | middle | 182 | 39.21 [36.07, 42.62] | 38.99 [35.88, 42.40] | 0.22 [-0.34, 0.77] | 0.65 [0.18, 1.12] |
| slope-0.04 | V2 | high | 197 | 63.79 [60.16, 67.45] | 65.50 [61.96, 69.01] | -1.71 [-2.60, -0.89] | -0.80 [-1.59, -0.04] |
| slope-0.04 | V3 | low | 197 | 53.04 [49.76, 56.26] | 52.78 [49.54, 56.02] | 0.25 [-0.04, 0.56] | 0.14 [-0.12, 0.41] |
| slope-0.04 | V3 | middle | 182 | 47.38 [44.08, 50.88] | 47.87 [44.54, 51.29] | -0.49 [-1.00, 0.00] | -0.06 [-0.44, 0.29] |
| slope-0.04 | V3 | high | 197 | 47.43 [43.68, 51.05] | 49.18 [45.45, 52.80] | -1.76 [-2.30, -1.25] | -0.84 [-1.32, -0.39] |
| slope-0.04 | C0 | low | 197 | 51.68 [46.76, 56.54] | 51.85 [46.92, 56.71] | -0.17 [-0.48, 0.13] | -0.27 [-0.66, 0.12] |
| slope-0.04 | C0 | middle | 182 | 52.49 [47.89, 57.36] | 52.67 [48.13, 57.60] | -0.18 [-0.46, 0.13] | 0.25 [-0.22, 0.74] |
| slope-0.04 | C0 | high | 197 | 47.58 [42.86, 52.27] | 47.77 [43.00, 52.53] | -0.19 [-0.48, 0.09] | 0.72 [0.28, 1.17] |
| slope-0.10 | V0 | low | 197 | 25.27 [22.73, 27.80] | 24.53 [22.08, 26.95] | 0.74 [0.32, 1.17] | 0.00 [0.00, 0.00] |
| slope-0.10 | V0 | middle | 182 | 46.20 [42.96, 49.45] | 46.35 [43.07, 49.59] | -0.15 [-0.87, 0.56] | 0.00 [0.00, 0.00] |
| slope-0.10 | V0 | high | 197 | 77.24 [74.86, 79.77] | 78.85 [76.63, 81.18] | -1.61 [-2.30, -1.01] | 0.00 [0.00, 0.00] |
| slope-0.10 | V1 | low | 197 | 82.14 [79.99, 84.28] | 82.27 [80.14, 84.41] | -0.12 [-0.26, 0.01] | -0.86 [-1.28, -0.45] |
| slope-0.10 | V1 | middle | 182 | 49.26 [45.76, 52.63] | 48.74 [45.24, 52.14] | 0.51 [0.26, 0.81] | 0.66 [0.02, 1.32] |
| slope-0.10 | V1 | high | 197 | 18.79 [16.58, 21.11] | 18.90 [16.66, 21.15] | -0.10 [-0.59, 0.40] | 1.51 [0.92, 2.15] |
| slope-0.10 | V2 | low | 197 | 45.67 [42.56, 48.74] | 44.67 [41.69, 47.88] | 1.00 [0.52, 1.50] | 0.26 [-0.10, 0.60] |
| slope-0.10 | V2 | middle | 182 | 40.42 [37.18, 43.89] | 38.99 [35.88, 42.40] | 1.43 [0.25, 2.70] | 1.58 [0.74, 2.43] |
| slope-0.10 | V2 | high | 197 | 62.56 [58.71, 66.27] | 65.50 [61.96, 69.01] | -2.94 [-4.70, -1.15] | -1.33 [-2.82, 0.24] |
| slope-0.10 | V3 | low | 197 | 54.02 [50.71, 57.31] | 52.78 [49.54, 56.02] | 1.23 [0.66, 1.86] | 0.49 [0.07, 0.93] |
| slope-0.10 | V3 | middle | 182 | 48.18 [44.82, 51.71] | 47.87 [44.54, 51.29] | 0.31 [-0.63, 1.26] | 0.46 [-0.16, 1.09] |
| slope-0.10 | V3 | high | 197 | 45.89 [42.11, 49.50] | 49.18 [45.45, 52.80] | -3.29 [-4.43, -2.21] | -1.68 [-2.51, -0.85] |
| slope-0.10 | C0 | low | 197 | 50.65 [46.05, 55.32] | 50.59 [46.03, 55.35] | 0.06 [-0.48, 0.58] | -0.68 [-1.35, 0.02] |
| slope-0.10 | C0 | middle | 182 | 49.07 [44.04, 54.21] | 49.09 [44.10, 54.07] | -0.03 [-0.58, 0.56] | 0.12 [-0.73, 1.02] |
| slope-0.10 | C0 | high | 197 | 52.35 [47.71, 57.26] | 52.48 [47.98, 57.31] | -0.14 [-0.77, 0.50] | 1.47 [0.56, 2.41] |
| slope-0.20 | V0 | low | 197 | 27.50 [24.78, 30.13] | 24.53 [22.08, 26.95] | 2.97 [2.15, 3.83] | 0.00 [0.00, 0.00] |
| slope-0.20 | V0 | middle | 182 | 48.72 [45.38, 52.07] | 46.35 [43.07, 49.59] | 2.37 [1.08, 3.63] | 0.00 [0.00, 0.00] |
| slope-0.20 | V0 | high | 197 | 78.03 [75.61, 80.51] | 78.85 [76.63, 81.18] | -0.81 [-1.89, 0.23] | 0.00 [0.00, 0.00] |
| slope-0.20 | V1 | low | 197 | 82.21 [80.04, 84.36] | 82.27 [80.14, 84.41] | -0.06 [-0.26, 0.14] | -3.03 [-3.84, -2.25] |
| slope-0.20 | V1 | middle | 182 | 50.45 [46.95, 53.85] | 48.74 [45.24, 52.14] | 1.70 [1.16, 2.29] | -0.67 [-1.78, 0.45] |
| slope-0.20 | V1 | high | 197 | 20.36 [17.92, 22.81] | 18.90 [16.66, 21.15] | 1.46 [0.60, 2.36] | 2.28 [1.26, 3.30] |
| slope-0.20 | V2 | low | 197 | 48.59 [45.42, 51.73] | 44.67 [41.69, 47.88] | 3.92 [2.99, 4.89] | 0.94 [0.37, 1.54] |
| slope-0.20 | V2 | middle | 182 | 44.82 [41.37, 48.48] | 38.99 [35.88, 42.40] | 5.83 [3.82, 7.89] | 3.46 [2.22, 4.76] |
| slope-0.20 | V2 | high | 197 | 64.13 [60.13, 67.89] | 65.50 [61.96, 69.01] | -1.37 [-4.43, 1.59] | -0.56 [-2.91, 1.88] |
| slope-0.20 | V3 | low | 197 | 57.58 [54.30, 60.87] | 52.78 [49.54, 56.02] | 4.80 [3.61, 6.01] | 1.82 [1.11, 2.56] |
| slope-0.20 | V3 | middle | 182 | 51.82 [48.32, 55.43] | 47.87 [44.54, 51.29] | 3.95 [2.20, 5.68] | 1.57 [0.61, 2.62] |
| slope-0.20 | V3 | high | 197 | 46.61 [42.84, 50.10] | 49.18 [45.45, 52.80] | -2.57 [-4.55, -0.60] | -1.76 [-3.12, -0.36] |
| slope-0.20 | C0 | low | 197 | 52.76 [48.06, 57.42] | 52.57 [47.79, 57.23] | 0.18 [-0.76, 1.16] | -2.79 [-3.97, -1.57] |
| slope-0.20 | C0 | middle | 182 | 47.17 [42.38, 52.04] | 46.69 [41.81, 51.46] | 0.48 [-0.50, 1.54] | -1.89 [-3.39, -0.35] |
| slope-0.20 | C0 | high | 197 | 49.67 [45.15, 54.16] | 49.88 [45.21, 54.50] | -0.21 [-1.09, 0.70] | 0.60 [-0.74, 2.02] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| slope-0.04 | V0 | -1.02 [-1.44, -0.62] | 0.00 [0.00, 0.00] |
| slope-0.04 | V1 | -0.16 [-0.42, 0.11] | -0.86 [-1.26, -0.43] |
| slope-0.04 | V2 | -1.91 [-2.84, -1.04] | 0.88 [0.09, 1.70] |
| slope-0.04 | V3 | -2.01 [-2.64, -1.41] | 0.98 [0.47, 1.55] |
| slope-0.04 | C0 | -0.03 [-0.45, 0.40] | -1.00 [-1.34, -0.36] |
| slope-0.10 | V0 | -2.35 [-3.13, -1.64] | 0.00 [0.00, 0.00] |
| slope-0.10 | V1 | 0.02 [-0.48, 0.53] | -2.33 [-2.95, -1.31] |
| slope-0.10 | V2 | -3.94 [-5.81, -2.08] | 1.59 [-0.02, 3.13] |
| slope-0.10 | V3 | -4.52 [-5.85, -3.26] | 2.17 [1.24, 3.13] |
| slope-0.10 | C0 | -0.20 [-0.95, 0.57] | -2.15 [-2.89, -1.06] |
| slope-0.20 | V0 | -3.79 [-5.12, -2.50] | 0.00 [0.00, 0.00] |
| slope-0.20 | V1 | 1.52 [0.64, 2.43] | -2.27 [-4.06, -0.44] |
| slope-0.20 | V2 | -5.29 [-8.44, -2.24] | 1.51 [-1.02, 3.94] |
| slope-0.20 | V3 | -7.37 [-9.64, -5.03] | 3.58 [2.02, 5.24] |
| slope-0.20 | C0 | -0.40 [-1.52, 0.83] | -3.39 [-4.66, -1.63] |

</details>

### Added noise against clean peers · shifted controls

Zero amplitude across all 576 hosts

| Method | Overall | Low | Middle | High | Outside 45–55 overall |
| --- | --- | --- | --- | --- | --- |
| V0 | 39.73 [38.67, 40.70] | 16.01 [13.77, 18.35] | 33.77 [30.69, 37.01] | 68.97 [65.95, 72.02] | Yes |
| V1 | 59.25 [58.52, 60.04] | 89.70 [88.18, 91.10] | 61.94 [58.26, 65.42] | 26.31 [23.58, 29.09] | Yes |
| V2 | 43.60 [42.05, 45.06] | 37.36 [34.02, 40.74] | 33.47 [30.42, 36.46] | 59.19 [55.64, 62.71] | Yes |
| V3 | 33.10 [31.53, 34.72] | 35.42 [31.73, 38.93] | 30.52 [27.31, 33.76] | 33.15 [29.98, 36.40] | Yes |
| C0 | 49.49 [46.10, 52.86] | 47.83 [42.87, 52.83] | 49.32 [44.63, 53.94] | 51.29 [46.33, 56.07] | No |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All | V0 | low | 2331 | 16.82 [14.53, 19.20] | 16.09 [13.85, 18.48] | 0.73 [0.53, 0.94] | 0.00 [0.00, 0.00] |
| All | V0 | middle | 2160 | 36.39 [33.43, 39.59] | 33.75 [30.65, 36.99] | 2.64 [2.23, 3.07] | 0.00 [0.00, 0.00] |
| All | V0 | high | 2328 | 71.31 [68.51, 74.16] | 69.03 [66.02, 72.09] | 2.28 [1.84, 2.79] | 0.00 [0.00, 0.00] |
| All | V1 | low | 2331 | 89.71 [88.19, 91.14] | 89.65 [88.14, 91.09] | 0.05 [0.00, 0.12] | -0.68 [-0.88, -0.48] |
| All | V1 | middle | 2160 | 62.50 [58.84, 66.03] | 61.94 [58.26, 65.44] | 0.56 [0.43, 0.71] | -2.08 [-2.50, -1.64] |
| All | V1 | high | 2328 | 27.62 [24.79, 30.49] | 26.37 [23.63, 29.15] | 1.24 [1.03, 1.45] | -1.04 [-1.55, -0.58] |
| All | V2 | low | 2331 | 38.26 [34.95, 41.70] | 37.43 [34.12, 40.82] | 0.82 [0.61, 1.03] | 0.09 [-0.13, 0.30] |
| All | V2 | middle | 2160 | 36.39 [33.36, 39.39] | 33.41 [30.30, 36.43] | 2.98 [2.50, 3.49] | 0.34 [-0.09, 0.80] |
| All | V2 | high | 2328 | 62.10 [58.96, 65.26] | 59.37 [55.86, 62.85] | 2.73 [2.01, 3.53] | 0.45 [-0.11, 1.11] |
| All | V3 | low | 2331 | 37.03 [33.34, 40.50] | 35.55 [31.81, 39.11] | 1.48 [1.15, 1.80] | 0.75 [0.50, 0.99] |
| All | V3 | middle | 2160 | 34.02 [30.95, 37.16] | 30.52 [27.30, 33.71] | 3.50 [3.03, 3.98] | 0.86 [0.44, 1.30] |
| All | V3 | high | 2328 | 35.87 [32.78, 38.99] | 33.23 [30.01, 36.39] | 2.64 [2.20, 3.11] | 0.35 [-0.17, 0.82] |
| All | C0 | low | 2331 | 49.54 [48.31, 50.82] | 49.48 [48.22, 50.75] | 0.06 [-0.13, 0.25] | -0.68 [-0.94, -0.39] |
| All | C0 | middle | 2160 | 51.15 [49.81, 52.43] | 51.07 [49.74, 52.32] | 0.08 [-0.11, 0.28] | -2.55 [-3.02, -2.07] |
| All | C0 | high | 2328 | 50.82 [49.47, 52.26] | 50.83 [49.47, 52.27] | -0.01 [-0.20, 0.18] | -2.30 [-2.84, -1.78] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| All | V0 | 1.55 [1.04, 2.10] | 0.00 [0.00, 0.00] |
| All | V1 | 1.19 [0.97, 1.41] | -0.36 [-0.92, 0.15] |
| All | V2 | 1.91 [1.18, 2.72] | 0.36 [-0.24, 1.03] |
| All | V3 | 1.16 [0.67, 1.73] | -0.39 [-0.96, 0.12] |
| All | C0 | -0.07 [-0.32, 0.18] | -1.48 [-2.03, -0.89] |

<details>
<summary>Families and strengths · Added noise against clean peers · shifted controls</summary>

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| trough | V0 | low | 591 | 15.69 [13.47, 17.98] | 16.01 [13.77, 18.35] | -0.32 [-0.55, -0.11] | 0.00 [0.00, 0.00] |
| trough | V0 | middle | 546 | 35.00 [31.85, 38.32] | 33.77 [30.69, 37.01] | 1.24 [0.89, 1.61] | 0.00 [0.00, 0.00] |
| trough | V0 | high | 591 | 71.06 [68.20, 73.96] | 68.97 [65.95, 72.02] | 2.09 [1.69, 2.57] | 0.00 [0.00, 0.00] |
| trough | V1 | low | 591 | 89.68 [88.18, 91.09] | 89.70 [88.18, 91.10] | -0.02 [-0.10, 0.05] | 0.30 [0.10, 0.52] |
| trough | V1 | middle | 546 | 62.50 [58.85, 66.02] | 61.94 [58.26, 65.42] | 0.56 [0.38, 0.75] | -0.68 [-1.01, -0.35] |
| trough | V1 | high | 591 | 28.43 [25.45, 31.34] | 26.31 [23.58, 29.09] | 2.12 [1.76, 2.47] | 0.02 [-0.50, 0.50] |
| trough | V2 | low | 591 | 36.93 [33.62, 40.32] | 37.36 [34.02, 40.74] | -0.44 [-0.67, -0.22] | -0.12 [-0.33, 0.09] |
| trough | V2 | middle | 546 | 35.32 [32.28, 38.35] | 33.47 [30.42, 36.46] | 1.85 [1.30, 2.41] | 0.61 [0.21, 1.04] |
| trough | V2 | high | 591 | 63.54 [60.41, 66.69] | 59.19 [55.64, 62.71] | 4.35 [3.57, 5.22] | 2.26 [1.61, 3.01] |
| trough | V3 | low | 591 | 34.78 [31.06, 38.29] | 35.42 [31.73, 38.93] | -0.64 [-1.04, -0.27] | -0.32 [-0.61, -0.05] |
| trough | V3 | middle | 546 | 32.09 [28.86, 35.31] | 30.52 [27.31, 33.76] | 1.57 [1.14, 1.99] | 0.33 [0.01, 0.67] |
| trough | V3 | high | 591 | 35.50 [32.37, 38.63] | 33.15 [29.98, 36.40] | 2.35 [1.96, 2.77] | 0.26 [-0.23, 0.75] |
| trough | C0 | low | 591 | 50.15 [47.39, 52.96] | 50.19 [47.42, 53.02] | -0.05 [-0.26, 0.18] | 0.27 [-0.03, 0.58] |
| trough | C0 | middle | 546 | 52.49 [49.73, 55.33] | 52.39 [49.64, 55.23] | 0.09 [-0.18, 0.39] | -1.14 [-1.57, -0.69] |
| trough | C0 | high | 591 | 52.07 [49.43, 54.77] | 52.10 [49.40, 54.83] | -0.03 [-0.26, 0.21] | -2.12 [-2.65, -1.65] |
| emission | V0 | low | 591 | 17.42 [15.07, 19.85] | 16.01 [13.77, 18.35] | 1.41 [1.04, 1.80] | 0.00 [0.00, 0.00] |
| emission | V0 | middle | 546 | 38.73 [35.59, 41.96] | 33.77 [30.69, 37.01] | 4.96 [4.15, 5.86] | 0.00 [0.00, 0.00] |
| emission | V0 | high | 591 | 72.98 [70.25, 75.70] | 68.97 [65.95, 72.02] | 4.01 [3.27, 4.83] | 0.00 [0.00, 0.00] |
| emission | V1 | low | 591 | 89.84 [88.35, 91.24] | 89.70 [88.18, 91.10] | 0.14 [0.05, 0.24] | -1.27 [-1.65, -0.91] |
| emission | V1 | middle | 546 | 62.56 [58.90, 66.07] | 61.94 [58.26, 65.42] | 0.61 [0.44, 0.82] | -4.35 [-5.23, -3.56] |
| emission | V1 | high | 591 | 27.51 [24.62, 30.45] | 26.31 [23.58, 29.09] | 1.20 [0.93, 1.48] | -2.81 [-3.60, -2.12] |
| emission | V2 | low | 591 | 38.91 [35.58, 42.31] | 37.36 [34.02, 40.74] | 1.55 [1.15, 1.93] | 0.14 [-0.17, 0.46] |
| emission | V2 | middle | 546 | 38.92 [35.74, 42.07] | 33.47 [30.42, 36.46] | 5.45 [4.57, 6.34] | 0.49 [-0.21, 1.21] |
| emission | V2 | high | 591 | 65.43 [62.43, 68.46] | 59.19 [55.64, 62.71] | 6.25 [5.03, 7.53] | 2.24 [1.45, 3.12] |
| emission | V3 | low | 591 | 38.25 [34.58, 41.81] | 35.42 [31.73, 38.93] | 2.83 [2.15, 3.52] | 1.42 [0.97, 1.86] |
| emission | V3 | middle | 546 | 36.88 [33.61, 40.05] | 30.52 [27.31, 33.76] | 6.36 [5.47, 7.30] | 1.40 [0.67, 2.18] |
| emission | V3 | high | 591 | 38.12 [35.04, 41.28] | 33.15 [29.98, 36.40] | 4.97 [4.21, 5.75] | 0.96 [0.17, 1.76] |
| emission | C0 | low | 591 | 49.68 [46.95, 52.49] | 49.56 [46.82, 52.29] | 0.12 [-0.29, 0.55] | -1.29 [-1.85, -0.70] |
| emission | C0 | middle | 546 | 49.64 [46.96, 52.26] | 49.49 [46.74, 52.10] | 0.16 [-0.30, 0.66] | -4.80 [-5.79, -3.87] |
| emission | C0 | high | 591 | 48.53 [45.62, 51.43] | 48.98 [46.06, 51.98] | -0.45 [-0.89, 0.00] | -4.46 [-5.41, -3.55] |
| doublet | V0 | low | 558 | 17.18 [14.77, 19.66] | 16.30 [13.99, 18.75] | 0.87 [0.55, 1.23] | 0.00 [0.00, 0.00] |
| doublet | V0 | middle | 522 | 37.40 [34.25, 40.67] | 33.71 [30.59, 37.03] | 3.69 [2.94, 4.51] | 0.00 [0.00, 0.00] |
| doublet | V0 | high | 555 | 73.49 [70.68, 76.27] | 69.22 [66.09, 72.30] | 4.27 [3.52, 5.08] | 0.00 [0.00, 0.00] |
| doublet | V1 | low | 558 | 89.66 [88.08, 91.11] | 89.52 [87.97, 90.99] | 0.13 [0.06, 0.22] | -0.74 [-1.08, -0.42] |
| doublet | V1 | middle | 522 | 62.43 [58.76, 66.04] | 61.94 [58.27, 65.51] | 0.49 [0.33, 0.67] | -3.20 [-4.00, -2.48] |
| doublet | V1 | high | 555 | 27.83 [24.93, 30.80] | 26.57 [23.80, 29.50] | 1.26 [1.02, 1.51] | -3.00 [-3.81, -2.29] |
| doublet | V2 | low | 558 | 38.50 [35.15, 42.02] | 37.65 [34.34, 41.09] | 0.85 [0.51, 1.20] | -0.02 [-0.35, 0.28] |
| doublet | V2 | middle | 522 | 35.88 [32.69, 39.04] | 33.22 [29.98, 36.45] | 2.66 [2.09, 3.23] | -1.03 [-1.66, -0.45] |
| doublet | V2 | high | 555 | 62.27 [58.90, 65.63] | 59.91 [56.28, 63.52] | 2.36 [1.81, 3.00] | -1.91 [-2.64, -1.21] |
| doublet | V3 | low | 558 | 37.77 [33.88, 41.60] | 35.94 [31.92, 39.74] | 1.83 [1.23, 2.44] | 0.95 [0.53, 1.38] |
| doublet | V3 | middle | 522 | 35.30 [32.04, 38.56] | 30.53 [27.30, 33.78] | 4.76 [3.83, 5.68] | 1.07 [0.39, 1.73] |
| doublet | V3 | high | 555 | 38.69 [35.40, 41.98] | 33.47 [30.10, 36.81] | 5.22 [4.54, 5.93] | 0.95 [0.07, 1.75] |
| doublet | C0 | low | 558 | 47.64 [44.76, 50.51] | 47.38 [44.53, 50.33] | 0.25 [-0.17, 0.74] | -0.62 [-1.14, -0.03] |
| doublet | C0 | middle | 522 | 49.64 [46.56, 52.66] | 49.37 [46.30, 52.44] | 0.27 [-0.11, 0.69] | -3.42 [-4.28, -2.60] |
| doublet | C0 | high | 555 | 50.97 [48.06, 54.09] | 50.65 [47.74, 53.65] | 0.32 [-0.08, 0.71] | -3.95 [-4.81, -3.16] |
| slope | V0 | low | 591 | 16.98 [14.69, 19.38] | 16.01 [13.77, 18.35] | 0.96 [0.58, 1.36] | 0.00 [0.00, 0.00] |
| slope | V0 | middle | 546 | 34.42 [31.36, 37.64] | 33.77 [30.69, 37.01] | 0.66 [-0.02, 1.36] | 0.00 [0.00, 0.00] |
| slope | V0 | high | 591 | 67.73 [64.59, 70.85] | 68.97 [65.95, 72.02] | -1.23 [-1.87, -0.61] | 0.00 [0.00, 0.00] |
| slope | V1 | low | 591 | 89.66 [88.17, 91.07] | 89.70 [88.18, 91.10] | -0.04 [-0.15, 0.08] | -1.00 [-1.38, -0.64] |
| slope | V1 | middle | 546 | 62.52 [58.86, 66.04] | 61.94 [58.26, 65.42] | 0.58 [0.33, 0.85] | -0.08 [-0.70, 0.54] |
| slope | V1 | high | 591 | 26.70 [23.92, 29.55] | 26.31 [23.58, 29.09] | 0.39 [-0.16, 1.01] | 1.63 [1.02, 2.26] |
| slope | V2 | low | 591 | 38.69 [35.29, 42.11] | 37.36 [34.02, 40.74] | 1.33 [0.90, 1.78] | 0.36 [0.05, 0.68] |
| slope | V2 | middle | 546 | 35.44 [32.38, 38.49] | 33.47 [30.42, 36.46] | 1.96 [0.94, 3.02] | 1.31 [0.71, 1.94] |
| slope | V2 | high | 591 | 57.16 [53.62, 60.69] | 59.19 [55.64, 62.71] | -2.03 [-3.61, -0.39] | -0.79 [-1.94, 0.41] |
| slope | V3 | low | 591 | 37.32 [33.64, 40.81] | 35.42 [31.73, 38.93] | 1.90 [1.23, 2.56] | 0.93 [0.51, 1.35] |
| slope | V3 | middle | 546 | 31.81 [28.60, 35.08] | 30.52 [27.31, 33.76] | 1.29 [0.28, 2.30] | 0.63 [0.10, 1.21] |
| slope | V3 | high | 591 | 31.16 [28.07, 34.37] | 33.15 [29.98, 36.40] | -1.99 [-2.90, -1.06] | -0.76 [-1.45, -0.04] |
| slope | C0 | low | 591 | 50.69 [48.21, 53.59] | 50.79 [48.28, 53.66] | -0.10 [-0.47, 0.26] | -1.07 [-1.61, -0.56] |
| slope | C0 | middle | 546 | 52.84 [50.23, 55.62] | 53.03 [50.48, 55.84] | -0.19 [-0.57, 0.17] | -0.84 [-1.64, -0.05] |
| slope | C0 | high | 591 | 51.73 [49.11, 54.39] | 51.61 [48.89, 54.35] | 0.12 [-0.26, 0.50] | 1.35 [0.59, 2.11] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| trough | V0 | 2.41 [1.96, 2.93] | 0.00 [0.00, 0.00] |
| trough | V1 | 2.14 [1.77, 2.50] | -0.28 [-0.84, 0.27] |
| trough | V2 | 4.79 [3.99, 5.71] | 2.38 [1.70, 3.15] |
| trough | V3 | 2.99 [2.42, 3.58] | 0.58 [-0.01, 1.13] |
| trough | C0 | 0.02 [-0.27, 0.32] | -2.39 [-2.82, -1.77] |
| emission | V0 | 2.60 [1.75, 3.55] | 0.00 [0.00, 0.00] |
| emission | V1 | 1.06 [0.76, 1.36] | -1.54 [-2.43, -0.73] |
| emission | V2 | 4.70 [3.51, 5.99] | 2.10 [1.27, 3.02] |
| emission | V3 | 2.14 [1.22, 3.20] | -0.46 [-1.40, 0.41] |
| emission | C0 | -0.58 [-1.12, -0.04] | -2.02 [-3.09, -1.05] |
| doublet | V0 | 3.39 [2.53, 4.25] | 0.00 [0.00, 0.00] |
| doublet | V1 | 1.13 [0.87, 1.38] | -2.26 [-3.16, -1.44] |
| doublet | V2 | 1.51 [0.86, 2.23] | -1.89 [-2.73, -1.10] |
| doublet | V3 | 3.39 [2.47, 4.28] | 0.00 [-1.00, 0.90] |
| doublet | C0 | 0.06 [-0.51, 0.62] | -3.33 [-4.12, -2.25] |
| slope | V0 | -2.20 [-2.92, -1.45] | 0.00 [0.00, 0.00] |
| slope | V1 | 0.43 [-0.14, 1.05] | -1.77 [-2.80, -0.63] |
| slope | V2 | -3.35 [-4.96, -1.69] | 1.16 [-0.04, 2.32] |
| slope | V3 | -3.89 [-4.97, -2.68] | 1.69 [0.87, 2.47] |
| slope | C0 | 0.22 [-0.24, 0.69] | -1.97 [-2.71, -1.13] |

#### Trough

| Cell | Eligible / attempted | Unsupported | Normalization failures |
| --- | --- | --- | --- |
| trough-0.10 | 576 / 576 | 0 | 0 |
| trough-0.25 | 576 / 576 | 0 | 0 |
| trough-0.50 | 576 / 576 | 0 | 0 |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| trough-0.10 | V0 | low | 197 | 15.75 [13.52, 18.07] | 16.01 [13.77, 18.35] | -0.26 [-0.41, -0.14] | 0.00 [0.00, 0.00] |
| trough-0.10 | V0 | middle | 182 | 33.72 [30.62, 37.03] | 33.77 [30.69, 37.01] | -0.05 [-0.22, 0.14] | 0.00 [0.00, 0.00] |
| trough-0.10 | V0 | high | 197 | 69.06 [66.04, 72.10] | 68.97 [65.95, 72.02] | 0.10 [-0.10, 0.28] | 0.00 [0.00, 0.00] |
| trough-0.10 | V1 | low | 197 | 89.66 [88.15, 91.09] | 89.70 [88.18, 91.10] | -0.04 [-0.10, 0.01] | 0.22 [0.09, 0.37] |
| trough-0.10 | V1 | middle | 182 | 61.93 [58.28, 65.43] | 61.94 [58.26, 65.42] | -0.01 [-0.11, 0.09] | 0.04 [-0.15, 0.22] |
| trough-0.10 | V1 | high | 197 | 26.52 [23.73, 29.37] | 26.31 [23.58, 29.09] | 0.21 [0.08, 0.36] | 0.11 [-0.09, 0.32] |
| trough-0.10 | V2 | low | 197 | 37.00 [33.69, 40.45] | 37.36 [34.02, 40.74] | -0.36 [-0.50, -0.23] | -0.10 [-0.28, 0.08] |
| trough-0.10 | V2 | middle | 182 | 33.46 [30.46, 36.46] | 33.47 [30.42, 36.46] | -0.01 [-0.25, 0.23] | 0.03 [-0.22, 0.29] |
| trough-0.10 | V2 | high | 197 | 59.54 [55.99, 63.00] | 59.19 [55.64, 62.71] | 0.35 [0.02, 0.71] | 0.26 [-0.06, 0.60] |
| trough-0.10 | V3 | low | 197 | 34.96 [31.24, 38.43] | 35.42 [31.73, 38.93] | -0.47 [-0.69, -0.26] | -0.21 [-0.40, -0.02] |
| trough-0.10 | V3 | middle | 182 | 30.42 [27.21, 33.62] | 30.52 [27.31, 33.76] | -0.10 [-0.27, 0.07] | -0.06 [-0.25, 0.14] |
| trough-0.10 | V3 | high | 197 | 33.28 [30.12, 36.47] | 33.15 [29.98, 36.40] | 0.13 [-0.06, 0.32] | 0.04 [-0.17, 0.26] |
| trough-0.10 | C0 | low | 197 | 47.82 [42.94, 52.83] | 47.83 [42.87, 52.83] | -0.01 [-0.16, 0.13] | 0.25 [0.06, 0.46] |
| trough-0.10 | C0 | middle | 182 | 49.26 [44.56, 53.90] | 49.32 [44.63, 53.94] | -0.06 [-0.24, 0.11] | -0.02 [-0.27, 0.24] |
| trough-0.10 | C0 | high | 197 | 51.25 [46.28, 56.04] | 51.29 [46.33, 56.07] | -0.04 [-0.21, 0.12] | -0.13 [-0.40, 0.11] |
| trough-0.25 | V0 | low | 197 | 15.56 [13.32, 17.85] | 16.01 [13.77, 18.35] | -0.45 [-0.70, -0.23] | 0.00 [0.00, 0.00] |
| trough-0.25 | V0 | middle | 182 | 34.33 [31.21, 37.65] | 33.77 [30.69, 37.01] | 0.57 [0.23, 0.92] | 0.00 [0.00, 0.00] |
| trough-0.25 | V0 | high | 197 | 70.18 [67.22, 73.18] | 68.97 [65.95, 72.02] | 1.21 [0.85, 1.62] | 0.00 [0.00, 0.00] |
| trough-0.25 | V1 | low | 197 | 89.62 [88.13, 91.04] | 89.70 [88.18, 91.10] | -0.07 [-0.17, 0.01] | 0.38 [0.16, 0.62] |
| trough-0.25 | V1 | middle | 182 | 62.19 [58.50, 65.72] | 61.94 [58.26, 65.42] | 0.25 [0.06, 0.44] | -0.32 [-0.66, 0.01] |
| trough-0.25 | V1 | high | 197 | 27.47 [24.56, 30.41] | 26.31 [23.58, 29.09] | 1.16 [0.84, 1.50] | -0.05 [-0.51, 0.35] |
| trough-0.25 | V2 | low | 197 | 36.75 [33.44, 40.15] | 37.36 [34.02, 40.74] | -0.61 [-0.86, -0.40] | -0.16 [-0.41, 0.09] |
| trough-0.25 | V2 | middle | 182 | 34.36 [31.30, 37.37] | 33.47 [30.42, 36.46] | 0.88 [0.42, 1.37] | 0.32 [-0.09, 0.71] |
| trough-0.25 | V2 | high | 197 | 61.98 [58.59, 65.33] | 59.19 [55.64, 62.71] | 2.79 [2.10, 3.53] | 1.58 [0.97, 2.25] |
| trough-0.25 | V3 | low | 197 | 34.52 [30.82, 37.99] | 35.42 [31.73, 38.93] | -0.90 [-1.30, -0.54] | -0.45 [-0.76, -0.18] |
| trough-0.25 | V3 | middle | 182 | 31.20 [28.00, 34.37] | 30.52 [27.31, 33.76] | 0.68 [0.27, 1.11] | 0.12 [-0.22, 0.45] |
| trough-0.25 | V3 | high | 197 | 34.56 [31.45, 37.67] | 33.15 [29.98, 36.40] | 1.41 [1.03, 1.81] | 0.20 [-0.23, 0.62] |
| trough-0.25 | C0 | low | 197 | 53.69 [49.06, 58.20] | 53.68 [49.13, 58.20] | 0.01 [-0.26, 0.34] | 0.47 [0.11, 0.86] |
| trough-0.25 | C0 | middle | 182 | 54.60 [49.81, 58.88] | 54.48 [49.67, 58.80] | 0.11 [-0.21, 0.45] | -0.46 [-0.90, 0.03] |
| trough-0.25 | C0 | high | 197 | 51.78 [46.81, 56.69] | 51.83 [46.86, 56.85] | -0.05 [-0.36, 0.28] | -1.26 [-1.78, -0.79] |
| trough-0.50 | V0 | low | 197 | 15.77 [13.56, 18.08] | 16.01 [13.77, 18.35] | -0.24 [-0.60, 0.11] | 0.00 [0.00, 0.00] |
| trough-0.50 | V0 | middle | 182 | 36.96 [33.75, 40.30] | 33.77 [30.69, 37.01] | 3.19 [2.50, 3.89] | 0.00 [0.00, 0.00] |
| trough-0.50 | V0 | high | 197 | 73.94 [71.26, 76.63] | 68.97 [65.95, 72.02] | 4.97 [4.10, 5.98] | 0.00 [0.00, 0.00] |
| trough-0.50 | V1 | low | 197 | 89.75 [88.26, 91.17] | 89.70 [88.18, 91.10] | 0.05 [-0.06, 0.18] | 0.30 [-0.03, 0.64] |
| trough-0.50 | V1 | middle | 182 | 63.39 [59.69, 66.91] | 61.94 [58.26, 65.42] | 1.44 [1.10, 1.81] | -1.75 [-2.42, -1.08] |
| trough-0.50 | V1 | high | 197 | 31.29 [28.07, 34.51] | 26.31 [23.58, 29.09] | 4.98 [4.21, 5.73] | 0.01 [-1.20, 1.07] |
| trough-0.50 | V2 | low | 197 | 37.02 [33.71, 40.37] | 37.36 [34.02, 40.74] | -0.34 [-0.74, 0.04] | -0.10 [-0.42, 0.21] |
| trough-0.50 | V2 | middle | 182 | 38.15 [34.99, 41.33] | 33.47 [30.42, 36.46] | 4.67 [3.64, 5.74] | 1.48 [0.69, 2.33] |
| trough-0.50 | V2 | high | 197 | 69.10 [66.19, 72.04] | 59.19 [55.64, 62.71] | 9.91 [8.30, 11.77] | 4.94 [3.62, 6.43] |
| trough-0.50 | V3 | low | 197 | 34.87 [31.14, 38.36] | 35.42 [31.73, 38.93] | -0.55 [-1.19, 0.07] | -0.31 [-0.77, 0.13] |
| trough-0.50 | V3 | middle | 182 | 34.63 [31.36, 37.94] | 30.52 [27.31, 33.76] | 4.12 [3.28, 4.97] | 0.92 [0.27, 1.61] |
| trough-0.50 | V3 | high | 197 | 38.67 [35.48, 41.76] | 33.15 [29.98, 36.40] | 5.51 [4.71, 6.38] | 0.54 [-0.55, 1.58] |
| trough-0.50 | C0 | low | 197 | 48.93 [44.31, 54.01] | 49.08 [44.36, 54.08] | -0.15 [-0.69, 0.46] | 0.10 [-0.53, 0.81] |
| trough-0.50 | C0 | middle | 182 | 53.61 [49.02, 58.11] | 53.37 [48.71, 57.92] | 0.23 [-0.45, 0.99] | -2.96 [-3.91, -1.90] |
| trough-0.50 | C0 | high | 197 | 53.19 [48.41, 57.99] | 53.19 [48.42, 58.06] | 0.00 [-0.60, 0.61] | -4.97 [-6.18, -3.89] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| trough-0.10 | V0 | 0.36 [0.13, 0.60] | 0.00 [0.00, 0.00] |
| trough-0.10 | V1 | 0.25 [0.10, 0.41] | -0.11 [-0.35, 0.13] |
| trough-0.10 | V2 | 0.72 [0.36, 1.08] | 0.36 [0.00, 0.74] |
| trough-0.10 | V3 | 0.60 [0.32, 0.90] | 0.24 [-0.04, 0.53] |
| trough-0.10 | C0 | -0.03 [-0.25, 0.19] | -0.33 [-0.53, 0.00] |
| trough-0.25 | V0 | 1.66 [1.22, 2.13] | 0.00 [0.00, 0.00] |
| trough-0.25 | V1 | 1.23 [0.91, 1.57] | -0.43 [-0.95, 0.05] |
| trough-0.25 | V2 | 3.40 [2.69, 4.19] | 1.73 [1.08, 2.47] |
| trough-0.25 | V3 | 2.31 [1.76, 2.90] | 0.65 [0.13, 1.18] |
| trough-0.25 | C0 | -0.06 [-0.48, 0.35] | -1.60 [-2.03, -0.94] |
| trough-0.50 | V0 | 5.21 [4.31, 6.29] | 0.00 [0.00, 0.00] |
| trough-0.50 | V1 | 4.93 [4.16, 5.70] | -0.29 [-1.50, 0.88] |
| trough-0.50 | V2 | 10.25 [8.56, 12.18] | 5.04 [3.69, 6.63] |
| trough-0.50 | V3 | 6.07 [5.01, 7.14] | 0.85 [-0.33, 1.96] |
| trough-0.50 | C0 | 0.15 [-0.60, 0.89] | -5.07 [-6.05, -3.78] |

#### Emission

| Cell | Eligible / attempted | Unsupported | Normalization failures |
| --- | --- | --- | --- |
| emission-0.15 | 576 / 576 | 0 | 0 |
| emission-0.40 | 576 / 576 | 0 | 0 |
| emission-0.80 | 576 / 576 | 0 | 0 |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| emission-0.15 | V0 | low | 197 | 16.10 [13.84, 18.45] | 16.01 [13.77, 18.35] | 0.09 [-0.07, 0.24] | 0.00 [0.00, 0.00] |
| emission-0.15 | V0 | middle | 182 | 34.15 [31.07, 37.39] | 33.77 [30.69, 37.01] | 0.38 [0.08, 0.67] | 0.00 [0.00, 0.00] |
| emission-0.15 | V0 | high | 197 | 68.98 [66.01, 72.02] | 68.97 [65.95, 72.02] | 0.01 [-0.28, 0.29] | 0.00 [0.00, 0.00] |
| emission-0.15 | V1 | low | 197 | 89.71 [88.20, 91.12] | 89.70 [88.18, 91.10] | 0.01 [-0.04, 0.07] | -0.07 [-0.23, 0.08] |
| emission-0.15 | V1 | middle | 182 | 62.00 [58.36, 65.48] | 61.94 [58.26, 65.42] | 0.06 [-0.03, 0.16] | -0.33 [-0.60, -0.03] |
| emission-0.15 | V1 | high | 197 | 26.30 [23.53, 29.15] | 26.31 [23.58, 29.09] | -0.01 [-0.15, 0.12] | -0.02 [-0.31, 0.26] |
| emission-0.15 | V2 | low | 197 | 37.49 [34.19, 40.88] | 37.36 [34.02, 40.74] | 0.12 [-0.05, 0.29] | 0.04 [-0.15, 0.22] |
| emission-0.15 | V2 | middle | 182 | 33.87 [30.80, 36.94] | 33.47 [30.42, 36.46] | 0.40 [0.07, 0.73] | 0.01 [-0.31, 0.36] |
| emission-0.15 | V2 | high | 197 | 59.38 [55.78, 62.85] | 59.19 [55.64, 62.71] | 0.19 [-0.21, 0.60] | 0.18 [-0.19, 0.55] |
| emission-0.15 | V3 | low | 197 | 35.68 [31.99, 39.22] | 35.42 [31.73, 38.93] | 0.26 [0.00, 0.51] | 0.17 [-0.06, 0.39] |
| emission-0.15 | V3 | middle | 182 | 30.89 [27.62, 34.11] | 30.52 [27.31, 33.76] | 0.37 [0.02, 0.72] | -0.02 [-0.32, 0.33] |
| emission-0.15 | V3 | high | 197 | 33.25 [30.04, 36.52] | 33.15 [29.98, 36.40] | 0.09 [-0.21, 0.40] | 0.08 [-0.21, 0.39] |
| emission-0.15 | C0 | low | 197 | 50.87 [46.19, 55.64] | 50.87 [46.22, 55.66] | 0.00 [-0.22, 0.21] | -0.09 [-0.36, 0.19] |
| emission-0.15 | C0 | middle | 182 | 50.03 [45.00, 55.03] | 50.12 [44.99, 55.06] | -0.09 [-0.32, 0.14] | -0.47 [-0.83, -0.09] |
| emission-0.15 | C0 | high | 197 | 49.37 [44.52, 53.99] | 49.47 [44.69, 54.12] | -0.10 [-0.34, 0.14] | -0.11 [-0.46, 0.26] |
| emission-0.40 | V0 | low | 197 | 16.89 [14.57, 19.32] | 16.01 [13.77, 18.35] | 0.87 [0.52, 1.25] | 0.00 [0.00, 0.00] |
| emission-0.40 | V0 | middle | 182 | 36.87 [33.66, 40.16] | 33.77 [30.69, 37.01] | 3.11 [2.39, 3.85] | 0.00 [0.00, 0.00] |
| emission-0.40 | V0 | high | 197 | 71.73 [68.87, 74.61] | 68.97 [65.95, 72.02] | 2.76 [2.06, 3.56] | 0.00 [0.00, 0.00] |
| emission-0.40 | V1 | low | 197 | 89.75 [88.28, 91.17] | 89.70 [88.18, 91.10] | 0.05 [-0.05, 0.15] | -0.82 [-1.18, -0.48] |
| emission-0.40 | V1 | middle | 182 | 62.26 [58.63, 65.77] | 61.94 [58.26, 65.42] | 0.32 [0.15, 0.53] | -2.79 [-3.52, -2.10] |
| emission-0.40 | V1 | high | 197 | 26.84 [24.04, 29.77] | 26.31 [23.58, 29.09] | 0.53 [0.26, 0.78] | -2.23 [-3.01, -1.56] |
| emission-0.40 | V2 | low | 197 | 38.31 [34.98, 41.73] | 37.36 [34.02, 40.74] | 0.94 [0.60, 1.29] | 0.07 [-0.28, 0.43] |
| emission-0.40 | V2 | middle | 182 | 36.70 [33.54, 39.88] | 33.47 [30.42, 36.46] | 3.23 [2.46, 3.98] | 0.12 [-0.56, 0.77] |
| emission-0.40 | V2 | high | 197 | 63.10 [59.79, 66.46] | 59.19 [55.64, 62.71] | 3.91 [2.85, 5.07] | 1.15 [0.29, 2.08] |
| emission-0.40 | V3 | low | 197 | 37.22 [33.56, 40.79] | 35.42 [31.73, 38.93] | 1.80 [1.17, 2.39] | 0.92 [0.50, 1.34] |
| emission-0.40 | V3 | middle | 182 | 34.24 [30.84, 37.50] | 30.52 [27.31, 33.76] | 3.72 [2.89, 4.57] | 0.61 [-0.04, 1.26] |
| emission-0.40 | V3 | high | 197 | 35.91 [32.79, 39.17] | 33.15 [29.98, 36.40] | 2.76 [2.09, 3.51] | 0.00 [-0.79, 0.78] |
| emission-0.40 | C0 | low | 197 | 47.88 [43.34, 52.27] | 47.62 [43.02, 52.11] | 0.26 [-0.27, 0.81] | -0.61 [-1.27, 0.06] |
| emission-0.40 | C0 | middle | 182 | 49.89 [45.02, 54.86] | 49.95 [45.14, 55.07] | -0.06 [-0.63, 0.55] | -3.17 [-4.08, -2.15] |
| emission-0.40 | C0 | high | 197 | 46.60 [42.13, 51.28] | 46.79 [42.28, 51.49] | -0.19 [-0.69, 0.36] | -2.95 [-3.87, -2.03] |
| emission-0.80 | V0 | low | 197 | 19.28 [16.73, 21.81] | 16.01 [13.77, 18.35] | 3.27 [2.52, 4.04] | 0.00 [0.00, 0.00] |
| emission-0.80 | V0 | middle | 182 | 45.16 [41.80, 48.55] | 33.77 [30.69, 37.01] | 11.39 [9.75, 13.21] | 0.00 [0.00, 0.00] |
| emission-0.80 | V0 | high | 197 | 78.23 [75.75, 80.61] | 68.97 [65.95, 72.02] | 9.26 [7.82, 10.86] | 0.00 [0.00, 0.00] |
| emission-0.80 | V1 | low | 197 | 90.05 [88.58, 91.45] | 89.70 [88.18, 91.10] | 0.35 [0.20, 0.52] | -2.91 [-3.65, -2.20] |
| emission-0.80 | V1 | middle | 182 | 63.40 [59.74, 66.96] | 61.94 [58.26, 65.42] | 1.46 [1.12, 1.84] | -9.93 [-11.73, -8.33] |
| emission-0.80 | V1 | high | 197 | 29.39 [26.37, 32.45] | 26.31 [23.58, 29.09] | 3.08 [2.53, 3.63] | -6.18 [-7.74, -4.86] |
| emission-0.80 | V2 | low | 197 | 40.94 [37.52, 44.30] | 37.36 [34.02, 40.74] | 3.57 [2.83, 4.32] | 0.31 [-0.28, 0.91] |
| emission-0.80 | V2 | middle | 182 | 46.20 [42.81, 49.56] | 33.47 [30.42, 36.46] | 12.73 [11.02, 14.51] | 1.33 [-0.20, 2.81] |
| emission-0.80 | V2 | high | 197 | 73.83 [71.18, 76.49] | 59.19 [55.64, 62.71] | 14.64 [12.13, 17.28] | 5.38 [3.72, 7.31] |
| emission-0.80 | V3 | low | 197 | 41.86 [38.08, 45.43] | 35.42 [31.73, 38.93] | 6.43 [5.10, 7.72] | 3.16 [2.31, 4.04] |
| emission-0.80 | V3 | middle | 182 | 45.53 [42.00, 48.88] | 30.52 [27.31, 33.76] | 15.01 [13.23, 16.91] | 3.61 [1.99, 5.23] |
| emission-0.80 | V3 | high | 197 | 45.21 [42.18, 48.30] | 33.15 [29.98, 36.40] | 12.06 [10.60, 13.59] | 2.80 [1.15, 4.45] |
| emission-0.80 | C0 | low | 197 | 50.29 [45.35, 55.19] | 50.18 [45.54, 55.13] | 0.11 [-1.01, 1.23] | -3.16 [-4.50, -1.78] |
| emission-0.80 | C0 | middle | 182 | 49.02 [44.44, 53.35] | 48.39 [43.40, 52.97] | 0.63 [-0.56, 1.98] | -10.77 [-12.83, -8.71] |
| emission-0.80 | C0 | high | 197 | 49.61 [44.88, 54.44] | 50.67 [45.81, 55.51] | -1.06 [-2.28, 0.18] | -10.32 [-12.37, -8.35] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| emission-0.15 | V0 | -0.07 [-0.40, 0.26] | 0.00 [0.00, 0.00] |
| emission-0.15 | V1 | -0.02 [-0.16, 0.13] | -0.06 [-0.35, 0.10] |
| emission-0.15 | V2 | 0.07 [-0.40, 0.52] | 0.00 [-0.27, 0.44] |
| emission-0.15 | V3 | -0.16 [-0.54, 0.24] | 0.09 [-0.23, 0.39] |
| emission-0.15 | C0 | -0.10 [-0.40, 0.21] | 0.03 [-0.31, 0.30] |
| emission-0.40 | V0 | 1.88 [1.09, 2.77] | 0.00 [0.00, 0.00] |
| emission-0.40 | V1 | 0.48 [0.20, 0.75] | -1.41 [-2.26, -0.62] |
| emission-0.40 | V2 | 2.97 [1.89, 4.14] | 1.08 [0.16, 2.02] |
| emission-0.40 | V3 | 0.97 [0.09, 1.92] | -0.92 [-1.81, -0.07] |
| emission-0.40 | C0 | -0.45 [-1.12, 0.27] | -1.43 [-2.40, -0.44] |
| emission-0.80 | V0 | 5.99 [4.27, 7.87] | 0.00 [0.00, 0.00] |
| emission-0.80 | V1 | 2.73 [2.14, 3.31] | -3.27 [-5.02, -1.66] |
| emission-0.80 | V2 | 11.06 [8.57, 13.76] | 5.07 [3.39, 7.05] |
| emission-0.80 | V3 | 5.63 [3.84, 7.63] | -0.36 [-2.20, 1.41] |
| emission-0.80 | C0 | -1.17 [-2.60, 0.28] | -4.82 [-7.00, -2.66] |

#### Doublet

| Cell | Eligible / attempted | Unsupported | Normalization failures |
| --- | --- | --- | --- |
| doublet-0.20 | 545 / 576 | 31 | 0 |
| doublet-0.45 | 545 / 576 | 31 | 0 |
| doublet-0.75 | 545 / 576 | 31 | 0 |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| doublet-0.20 | V0 | low | 186 | 16.29 [13.97, 18.70] | 16.30 [13.99, 18.75] | -0.01 [-0.20, 0.17] | 0.00 [0.00, 0.00] |
| doublet-0.20 | V0 | middle | 174 | 33.89 [30.83, 37.26] | 33.71 [30.59, 37.03] | 0.18 [-0.22, 0.55] | 0.00 [0.00, 0.00] |
| doublet-0.20 | V0 | high | 185 | 70.17 [67.08, 73.19] | 69.22 [66.09, 72.30] | 0.95 [0.61, 1.29] | 0.00 [0.00, 0.00] |
| doublet-0.20 | V1 | low | 186 | 89.57 [87.99, 91.04] | 89.52 [87.97, 90.99] | 0.05 [-0.01, 0.11] | 0.06 [-0.13, 0.25] |
| doublet-0.20 | V1 | middle | 174 | 61.99 [58.31, 65.54] | 61.94 [58.27, 65.51] | 0.04 [-0.06, 0.15] | -0.13 [-0.50, 0.25] |
| doublet-0.20 | V1 | high | 185 | 26.89 [24.06, 29.83] | 26.57 [23.80, 29.50] | 0.33 [0.19, 0.48] | -0.62 [-0.99, -0.28] |
| doublet-0.20 | V2 | low | 186 | 37.63 [34.29, 41.13] | 37.65 [34.34, 41.09] | -0.01 [-0.21, 0.19] | 0.00 [-0.22, 0.23] |
| doublet-0.20 | V2 | middle | 174 | 33.47 [30.30, 36.69] | 33.22 [29.98, 36.45] | 0.25 [-0.05, 0.54] | 0.08 [-0.27, 0.42] |
| doublet-0.20 | V2 | high | 185 | 60.46 [56.89, 63.99] | 59.91 [56.28, 63.52] | 0.55 [0.30, 0.83] | -0.40 [-0.76, -0.05] |
| doublet-0.20 | V3 | low | 186 | 35.93 [31.98, 39.76] | 35.94 [31.92, 39.74] | -0.01 [-0.29, 0.25] | 0.00 [-0.23, 0.23] |
| doublet-0.20 | V3 | middle | 174 | 30.93 [27.68, 34.23] | 30.53 [27.30, 33.78] | 0.39 [-0.17, 0.93] | 0.22 [-0.14, 0.59] |
| doublet-0.20 | V3 | high | 185 | 34.59 [31.09, 37.97] | 33.47 [30.10, 36.81] | 1.12 [0.77, 1.50] | 0.17 [-0.26, 0.56] |
| doublet-0.20 | C0 | low | 186 | 46.43 [41.55, 51.29] | 46.59 [41.72, 51.47] | -0.16 [-0.48, 0.15] | -0.15 [-0.51, 0.21] |
| doublet-0.20 | C0 | middle | 174 | 46.97 [41.87, 52.25] | 46.96 [41.86, 52.28] | 0.01 [-0.26, 0.28] | -0.17 [-0.62, 0.27] |
| doublet-0.20 | C0 | high | 185 | 51.05 [46.45, 55.86] | 50.73 [46.09, 55.49] | 0.32 [0.03, 0.63] | -0.63 [-1.08, -0.17] |
| doublet-0.45 | V0 | low | 186 | 16.82 [14.44, 19.28] | 16.30 [13.99, 18.75] | 0.52 [0.19, 0.85] | 0.00 [0.00, 0.00] |
| doublet-0.45 | V0 | middle | 174 | 36.40 [33.25, 39.75] | 33.71 [30.59, 37.03] | 2.69 [1.89, 3.50] | 0.00 [0.00, 0.00] |
| doublet-0.45 | V0 | high | 185 | 73.04 [70.14, 75.88] | 69.22 [66.09, 72.30] | 3.82 [3.04, 4.70] | 0.00 [0.00, 0.00] |
| doublet-0.45 | V1 | low | 186 | 89.61 [88.05, 91.07] | 89.52 [87.97, 90.99] | 0.09 [0.01, 0.17] | -0.43 [-0.76, -0.11] |
| doublet-0.45 | V1 | middle | 174 | 62.32 [58.64, 65.94] | 61.94 [58.27, 65.51] | 0.37 [0.21, 0.58] | -2.32 [-3.11, -1.55] |
| doublet-0.45 | V1 | high | 185 | 27.58 [24.72, 30.49] | 26.57 [23.80, 29.50] | 1.01 [0.77, 1.25] | -2.81 [-3.68, -2.05] |
| doublet-0.45 | V2 | low | 186 | 38.15 [34.75, 41.70] | 37.65 [34.34, 41.09] | 0.51 [0.17, 0.85] | -0.01 [-0.36, 0.33] |
| doublet-0.45 | V2 | middle | 174 | 35.13 [31.94, 38.27] | 33.22 [29.98, 36.45] | 1.90 [1.36, 2.46] | -0.79 [-1.42, -0.14] |
| doublet-0.45 | V2 | high | 185 | 61.78 [58.38, 65.21] | 59.91 [56.28, 63.52] | 1.87 [1.37, 2.46] | -1.95 [-2.78, -1.17] |
| doublet-0.45 | V3 | low | 186 | 37.09 [33.16, 40.98] | 35.94 [31.92, 39.74] | 1.15 [0.54, 1.76] | 0.63 [0.18, 1.07] |
| doublet-0.45 | V3 | middle | 174 | 33.83 [30.61, 37.15] | 30.53 [27.30, 33.78] | 3.29 [2.35, 4.22] | 0.60 [-0.02, 1.22] |
| doublet-0.45 | V3 | high | 185 | 37.73 [34.31, 41.10] | 33.47 [30.10, 36.81] | 4.26 [3.54, 5.02] | 0.44 [-0.50, 1.27] |
| doublet-0.45 | C0 | low | 186 | 45.32 [40.65, 50.26] | 45.07 [40.31, 50.12] | 0.25 [-0.33, 0.81] | -0.27 [-0.94, 0.39] |
| doublet-0.45 | C0 | middle | 174 | 49.23 [44.50, 54.08] | 48.95 [44.25, 53.79] | 0.28 [-0.25, 0.81] | -2.41 [-3.39, -1.47] |
| doublet-0.45 | C0 | high | 185 | 51.78 [46.87, 56.60] | 51.46 [46.51, 56.30] | 0.32 [-0.34, 1.01] | -3.50 [-4.56, -2.48] |
| doublet-0.75 | V0 | low | 186 | 18.42 [15.86, 21.02] | 16.30 [13.99, 18.75] | 2.12 [1.58, 2.73] | 0.00 [0.00, 0.00] |
| doublet-0.75 | V0 | middle | 174 | 41.91 [38.69, 45.23] | 33.71 [30.59, 37.03] | 8.19 [6.89, 9.67] | 0.00 [0.00, 0.00] |
| doublet-0.75 | V0 | high | 185 | 77.25 [74.73, 79.80] | 69.22 [66.09, 72.30] | 8.03 [6.75, 9.44] | 0.00 [0.00, 0.00] |
| doublet-0.75 | V1 | low | 186 | 89.79 [88.21, 91.23] | 89.52 [87.97, 90.99] | 0.27 [0.14, 0.40] | -1.85 [-2.44, -1.31] |
| doublet-0.75 | V1 | middle | 174 | 62.99 [59.28, 66.64] | 61.94 [58.27, 65.51] | 1.05 [0.77, 1.36] | -7.15 [-8.61, -5.87] |
| doublet-0.75 | V1 | high | 185 | 29.02 [26.04, 32.04] | 26.57 [23.80, 29.50] | 2.45 [2.02, 2.88] | -5.58 [-7.01, -4.34] |
| doublet-0.75 | V2 | low | 186 | 39.70 [36.23, 43.21] | 37.65 [34.34, 41.09] | 2.06 [1.51, 2.64] | -0.06 [-0.62, 0.46] |
| doublet-0.75 | V2 | middle | 174 | 39.04 [35.84, 42.30] | 33.22 [29.98, 36.45] | 5.82 [4.81, 6.83] | -2.38 [-3.56, -1.29] |
| doublet-0.75 | V2 | high | 185 | 64.56 [61.36, 67.68] | 59.91 [56.28, 63.52] | 4.65 [3.66, 5.79] | -3.38 [-4.65, -2.15] |
| doublet-0.75 | V3 | low | 186 | 40.29 [36.36, 44.20] | 35.94 [31.92, 39.74] | 4.34 [3.31, 5.39] | 2.22 [1.48, 2.99] |
| doublet-0.75 | V3 | middle | 174 | 41.14 [37.84, 44.46] | 30.53 [27.30, 33.78] | 10.60 [9.04, 12.17] | 2.41 [1.08, 3.60] |
| doublet-0.75 | V3 | high | 185 | 43.74 [40.54, 47.02] | 33.47 [30.10, 36.81] | 10.27 [9.09, 11.53] | 2.24 [0.74, 3.64] |
| doublet-0.75 | C0 | low | 186 | 51.17 [46.49, 55.90] | 50.50 [45.76, 55.28] | 0.67 [-0.41, 1.88] | -1.45 [-2.67, -0.07] |
| doublet-0.75 | C0 | middle | 174 | 52.71 [47.73, 57.46] | 52.19 [47.24, 56.92] | 0.52 [-0.49, 1.60] | -7.67 [-9.45, -6.09] |
| doublet-0.75 | C0 | high | 185 | 50.07 [45.11, 54.97] | 49.76 [44.74, 54.66] | 0.31 [-0.67, 1.34] | -7.72 [-9.31, -6.24] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| doublet-0.20 | V0 | 0.96 [0.58, 1.37] | 0.00 [0.00, 0.00] |
| doublet-0.20 | V1 | 0.28 [0.13, 0.45] | -0.68 [-1.09, -0.29] |
| doublet-0.20 | V2 | 0.56 [0.25, 0.91] | -0.40 [-0.82, 0.01] |
| doublet-0.20 | V3 | 1.13 [0.68, 1.60] | 0.17 [-0.31, 0.63] |
| doublet-0.20 | C0 | 0.48 [0.08, 0.91] | -0.48 [-1.03, 0.09] |
| doublet-0.45 | V0 | 3.31 [2.43, 4.22] | 0.00 [0.00, 0.00] |
| doublet-0.45 | V1 | 0.92 [0.67, 1.18] | -2.38 [-3.29, -1.52] |
| doublet-0.45 | V2 | 1.36 [0.73, 2.05] | -1.94 [-2.85, -1.08] |
| doublet-0.45 | V3 | 3.11 [2.16, 4.03] | -0.20 [-1.23, 0.75] |
| doublet-0.45 | C0 | 0.07 [-0.73, 0.89] | -3.24 [-3.96, -1.95] |
| doublet-0.75 | V0 | 5.91 [4.43, 7.48] | 0.00 [0.00, 0.00] |
| doublet-0.75 | V1 | 2.18 [1.74, 2.64] | -3.73 [-5.24, -2.27] |
| doublet-0.75 | V2 | 2.60 [1.43, 3.83] | -3.32 [-4.69, -1.97] |
| doublet-0.75 | V3 | 5.93 [4.36, 7.48] | 0.02 [-1.63, 1.58] |
| doublet-0.75 | C0 | -0.36 [-1.79, 1.06] | -5.55 [-7.02, -3.46] |

#### Slope

| Cell | Eligible / attempted | Unsupported | Normalization failures |
| --- | --- | --- | --- |
| slope-0.04 | 576 / 576 | 0 | 0 |
| slope-0.10 | 576 / 576 | 0 | 0 |
| slope-0.20 | 576 / 576 | 0 | 0 |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| slope-0.04 | V0 | low | 197 | 16.08 [13.87, 18.43] | 16.01 [13.77, 18.35] | 0.07 [-0.11, 0.24] | 0.00 [0.00, 0.00] |
| slope-0.04 | V0 | middle | 182 | 33.40 [30.34, 36.66] | 33.77 [30.69, 37.01] | -0.37 [-0.71, -0.03] | 0.00 [0.00, 0.00] |
| slope-0.04 | V0 | high | 197 | 67.98 [64.92, 71.05] | 68.97 [65.95, 72.02] | -0.98 [-1.30, -0.68] | 0.00 [0.00, 0.00] |
| slope-0.04 | V1 | low | 197 | 89.67 [88.17, 91.09] | 89.70 [88.18, 91.10] | -0.02 [-0.10, 0.05] | -0.09 [-0.27, 0.09] |
| slope-0.04 | V1 | middle | 182 | 62.00 [58.32, 65.50] | 61.94 [58.26, 65.42] | 0.06 [-0.10, 0.22] | 0.43 [0.07, 0.77] |
| slope-0.04 | V1 | high | 197 | 26.11 [23.36, 28.97] | 26.31 [23.58, 29.09] | -0.20 [-0.44, 0.05] | 0.78 [0.43, 1.13] |
| slope-0.04 | V2 | low | 197 | 37.51 [34.17, 40.90] | 37.36 [34.02, 40.74] | 0.14 [-0.07, 0.35] | 0.07 [-0.13, 0.29] |
| slope-0.04 | V2 | middle | 182 | 33.39 [30.31, 36.42] | 33.47 [30.42, 36.46] | -0.09 [-0.54, 0.38] | 0.28 [-0.11, 0.68] |
| slope-0.04 | V2 | high | 197 | 57.43 [53.81, 61.02] | 59.19 [55.64, 62.71] | -1.76 [-2.53, -0.98] | -0.77 [-1.47, -0.07] |
| slope-0.04 | V3 | low | 197 | 35.59 [31.89, 39.11] | 35.42 [31.73, 38.93] | 0.17 [-0.10, 0.45] | 0.10 [-0.13, 0.33] |
| slope-0.04 | V3 | middle | 182 | 30.10 [26.96, 33.31] | 30.52 [27.31, 33.76] | -0.42 [-0.94, 0.08] | -0.05 [-0.42, 0.33] |
| slope-0.04 | V3 | high | 197 | 31.82 [28.68, 34.99] | 33.15 [29.98, 36.40] | -1.33 [-1.72, -0.95] | -0.35 [-0.74, 0.05] |
| slope-0.04 | C0 | low | 197 | 48.74 [43.67, 53.61] | 48.75 [43.72, 53.60] | -0.01 [-0.30, 0.26] | -0.08 [-0.40, 0.24] |
| slope-0.04 | C0 | middle | 182 | 51.21 [46.63, 55.78] | 51.24 [46.72, 55.82] | -0.03 [-0.30, 0.21] | 0.34 [-0.08, 0.75] |
| slope-0.04 | C0 | high | 197 | 48.51 [43.87, 53.29] | 48.43 [43.81, 53.17] | 0.08 [-0.22, 0.39] | 1.06 [0.65, 1.48] |
| slope-0.10 | V0 | low | 197 | 16.57 [14.30, 18.97] | 16.01 [13.77, 18.35] | 0.56 [0.19, 0.95] | 0.00 [0.00, 0.00] |
| slope-0.10 | V0 | middle | 182 | 33.74 [30.70, 37.02] | 33.77 [30.69, 37.01] | -0.03 [-0.69, 0.65] | 0.00 [0.00, 0.00] |
| slope-0.10 | V0 | high | 197 | 67.20 [64.02, 70.36] | 68.97 [65.95, 72.02] | -1.77 [-2.40, -1.14] | 0.00 [0.00, 0.00] |
| slope-0.10 | V1 | low | 197 | 89.66 [88.16, 91.04] | 89.70 [88.18, 91.10] | -0.04 [-0.17, 0.10] | -0.60 [-0.98, -0.24] |
| slope-0.10 | V1 | middle | 182 | 62.27 [58.57, 65.77] | 61.94 [58.26, 65.42] | 0.33 [0.08, 0.60] | 0.36 [-0.26, 0.94] |
| slope-0.10 | V1 | high | 197 | 26.19 [23.48, 29.02] | 26.31 [23.58, 29.09] | -0.12 [-0.68, 0.50] | 1.65 [1.01, 2.31] |
| slope-0.10 | V2 | low | 197 | 38.18 [34.81, 41.60] | 37.36 [34.02, 40.74] | 0.82 [0.43, 1.24] | 0.26 [-0.09, 0.63] |
| slope-0.10 | V2 | middle | 182 | 34.47 [31.38, 37.57] | 33.47 [30.42, 36.46] | 1.00 [-0.01, 2.03] | 1.02 [0.38, 1.73] |
| slope-0.10 | V2 | high | 197 | 56.21 [52.54, 59.95] | 59.19 [55.64, 62.71] | -2.98 [-4.63, -1.31] | -1.21 [-2.46, 0.08] |
| slope-0.10 | V3 | low | 197 | 36.42 [32.73, 39.94] | 35.42 [31.73, 38.93] | 0.99 [0.40, 1.59] | 0.43 [0.03, 0.83] |
| slope-0.10 | V3 | middle | 182 | 31.01 [27.80, 34.28] | 30.52 [27.31, 33.76] | 0.49 [-0.45, 1.49] | 0.52 [-0.05, 1.11] |
| slope-0.10 | V3 | high | 197 | 30.64 [27.52, 33.88] | 33.15 [29.98, 36.40] | -2.51 [-3.40, -1.60] | -0.74 [-1.45, 0.01] |
| slope-0.10 | C0 | low | 197 | 54.24 [49.44, 59.21] | 54.35 [49.60, 59.35] | -0.11 [-0.58, 0.37] | -0.67 [-1.27, -0.09] |
| slope-0.10 | C0 | middle | 182 | 51.72 [47.05, 56.46] | 51.34 [46.63, 56.04] | 0.38 [-0.18, 0.95] | 0.40 [-0.53, 1.31] |
| slope-0.10 | C0 | high | 197 | 58.00 [53.75, 62.24] | 57.77 [53.51, 62.04] | 0.23 [-0.39, 0.84] | 1.99 [1.13, 2.87] |
| slope-0.20 | V0 | low | 197 | 18.28 [15.90, 20.80] | 16.01 [13.77, 18.35] | 2.26 [1.58, 2.98] | 0.00 [0.00, 0.00] |
| slope-0.20 | V0 | middle | 182 | 36.14 [32.94, 39.38] | 33.77 [30.69, 37.01] | 2.37 [1.19, 3.55] | 0.00 [0.00, 0.00] |
| slope-0.20 | V0 | high | 197 | 68.02 [64.88, 71.08] | 68.97 [65.95, 72.02] | -0.95 [-2.12, 0.19] | 0.00 [0.00, 0.00] |
| slope-0.20 | V1 | low | 197 | 89.66 [88.15, 91.08] | 89.70 [88.18, 91.10] | -0.04 [-0.22, 0.14] | -2.31 [-2.99, -1.66] |
| slope-0.20 | V1 | middle | 182 | 63.30 [59.59, 66.79] | 61.94 [58.26, 65.42] | 1.36 [0.92, 1.83] | -1.01 [-2.04, -0.01] |
| slope-0.20 | V1 | high | 197 | 27.81 [24.97, 30.73] | 26.31 [23.58, 29.09] | 1.50 [0.54, 2.60] | 2.45 [1.42, 3.51] |
| slope-0.20 | V2 | low | 197 | 40.38 [36.88, 43.86] | 37.36 [34.02, 40.74] | 3.02 [2.23, 3.85] | 0.75 [0.23, 1.32] |
| slope-0.20 | V2 | middle | 182 | 38.46 [35.18, 41.62] | 33.47 [30.42, 36.46] | 4.98 [3.24, 6.72] | 2.61 [1.61, 3.72] |
| slope-0.20 | V2 | high | 197 | 57.84 [54.17, 61.57] | 59.19 [55.64, 62.71] | -1.35 [-4.04, 1.49] | -0.40 [-2.30, 1.65] |
| slope-0.20 | V3 | low | 197 | 39.96 [36.26, 43.52] | 35.42 [31.73, 38.93] | 4.53 [3.28, 5.76] | 2.27 [1.45, 3.07] |
| slope-0.20 | V3 | middle | 182 | 34.33 [30.94, 37.73] | 30.52 [27.31, 33.76] | 3.81 [2.09, 5.59] | 1.44 [0.53, 2.38] |
| slope-0.20 | V3 | high | 197 | 31.02 [27.76, 34.34] | 33.15 [29.98, 36.40] | -2.13 [-3.72, -0.51] | -1.18 [-2.37, -0.01] |
| slope-0.20 | C0 | low | 197 | 49.09 [44.42, 53.96] | 49.28 [44.66, 54.25] | -0.19 [-1.11, 0.70] | -2.45 [-3.66, -1.29] |
| slope-0.20 | C0 | middle | 182 | 55.60 [51.08, 60.39] | 56.51 [51.95, 61.37] | -0.90 [-1.91, 0.04] | -3.27 [-4.85, -1.72] |
| slope-0.20 | C0 | high | 197 | 48.68 [44.10, 53.46] | 48.62 [44.18, 53.38] | 0.06 [-0.91, 0.97] | 1.01 [-0.51, 2.56] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| slope-0.04 | V0 | -1.05 [-1.39, -0.71] | 0.00 [0.00, 0.00] |
| slope-0.04 | V1 | -0.18 [-0.42, 0.07] | -0.87 [-1.24, -0.48] |
| slope-0.04 | V2 | -1.90 [-2.68, -1.09] | 0.85 [0.15, 1.57] |
| slope-0.04 | V3 | -1.50 [-1.96, -1.01] | 0.45 [-0.02, 0.90] |
| slope-0.04 | C0 | 0.09 [-0.29, 0.47] | -0.96 [-1.30, -0.41] |
| slope-0.10 | V0 | -2.33 [-3.04, -1.62] | 0.00 [0.00, 0.00] |
| slope-0.10 | V1 | -0.08 [-0.65, 0.55] | -2.25 [-2.83, -1.26] |
| slope-0.10 | V2 | -3.80 [-5.43, -2.09] | 1.47 [0.17, 2.74] |
| slope-0.10 | V3 | -3.50 [-4.53, -2.40] | 1.17 [0.32, 1.99] |
| slope-0.10 | C0 | 0.34 [-0.42, 1.07] | -1.99 [-2.78, -0.98] |
| slope-0.20 | V0 | -3.22 [-4.56, -1.86] | 0.00 [0.00, 0.00] |
| slope-0.20 | V1 | 1.54 [0.54, 2.66] | -1.67 [-3.77, 0.40] |
| slope-0.20 | V2 | -4.37 [-7.16, -1.45] | 1.15 [-0.88, 3.05] |
| slope-0.20 | V3 | -6.66 [-8.70, -4.58] | 3.45 [2.07, 4.81] |
| slope-0.20 | C0 | 0.24 [-0.94, 1.40] | -2.97 [-4.19, -1.24] |

</details>

### Native noise against clean peers

Zero amplitude across all 576 hosts

| Method | Overall | Low | Middle | High | Outside 45–55 overall |
| --- | --- | --- | --- | --- | --- |
| V0 | 50.00 [49.97, 50.03] | 24.11 [21.68, 26.56] | 46.29 [43.15, 49.60] | 79.32 [77.09, 81.61] | No |
| V1 | 50.00 [49.97, 50.03] | 81.97 [79.81, 84.05] | 47.95 [44.57, 51.24] | 19.92 [17.73, 22.32] | No |
| V2 | 50.00 [49.97, 50.03] | 38.82 [35.83, 41.78] | 38.35 [35.28, 41.63] | 71.94 [68.93, 74.97] | No |
| V3 | 50.00 [49.97, 50.03] | 50.62 [47.39, 53.93] | 49.53 [46.11, 52.90] | 49.81 [46.49, 53.20] | No |
| C0 | 49.45 [46.33, 52.90] | 50.76 [46.44, 55.17] | 47.41 [42.78, 52.09] | 50.04 [45.45, 55.19] | No |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All | V0 | low | 2331 | 25.59 [23.03, 28.16] | 24.28 [21.84, 26.72] | 1.31 [1.03, 1.60] | 0.00 [0.00, 0.00] |
| All | V0 | middle | 2160 | 49.59 [46.48, 52.85] | 46.38 [43.20, 49.67] | 3.22 [2.74, 3.71] | 0.00 [0.00, 0.00] |
| All | V0 | high | 2328 | 81.07 [79.01, 83.18] | 79.36 [77.15, 81.65] | 1.71 [1.34, 2.13] | 0.00 [0.00, 0.00] |
| All | V1 | low | 2331 | 81.93 [79.80, 84.05] | 81.91 [79.75, 84.02] | 0.01 [-0.04, 0.07] | -1.30 [-1.57, -1.02] |
| All | V1 | middle | 2160 | 48.85 [45.47, 52.21] | 47.98 [44.63, 51.29] | 0.88 [0.71, 1.06] | -2.34 [-2.84, -1.87] |
| All | V1 | high | 2328 | 21.53 [19.23, 23.95] | 20.00 [17.76, 22.40] | 1.52 [1.27, 1.78] | -0.19 [-0.63, 0.21] |
| All | V2 | low | 2331 | 40.52 [37.50, 43.45] | 38.97 [35.99, 41.97] | 1.54 [1.24, 1.86] | 0.23 [-0.01, 0.48] |
| All | V2 | middle | 2160 | 42.03 [39.03, 45.23] | 38.39 [35.27, 41.63] | 3.64 [3.09, 4.23] | 0.42 [-0.10, 0.93] |
| All | V2 | high | 2328 | 74.31 [71.73, 76.99] | 72.01 [68.97, 75.01] | 2.30 [1.65, 3.05] | 0.59 [0.07, 1.19] |
| All | V3 | low | 2331 | 53.26 [50.00, 56.48] | 50.91 [47.65, 54.21] | 2.35 [1.88, 2.81] | 1.04 [0.72, 1.36] |
| All | V3 | middle | 2160 | 54.09 [50.71, 57.39] | 49.65 [46.17, 53.03] | 4.44 [3.84, 5.05] | 1.22 [0.74, 1.69] |
| All | V3 | high | 2328 | 52.82 [49.64, 56.05] | 49.87 [46.54, 53.25] | 2.96 [2.47, 3.52] | 1.24 [0.84, 1.68] |
| All | C0 | low | 2331 | 50.20 [48.85, 51.52] | 50.12 [48.81, 51.43] | 0.08 [-0.12, 0.28] | -1.23 [-1.58, -0.88] |
| All | C0 | middle | 2160 | 49.88 [48.43, 51.33] | 49.99 [48.55, 51.38] | -0.11 [-0.31, 0.09] | -3.33 [-3.85, -2.80] |
| All | C0 | high | 2328 | 49.92 [48.70, 51.24] | 49.90 [48.68, 51.24] | 0.01 [-0.18, 0.20] | -1.70 [-2.17, -1.25] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| All | V0 | 0.41 [-0.10, 0.91] | 0.00 [0.00, 0.00] |
| All | V1 | 1.51 [1.25, 1.78] | 1.10 [0.60, 1.52] |
| All | V2 | 0.76 [0.03, 1.54] | 0.36 [-0.20, 0.98] |
| All | V3 | 0.61 [-0.09, 1.35] | 0.20 [-0.29, 0.76] |
| All | C0 | -0.07 [-0.32, 0.19] | -0.34 [-0.82, 0.15] |

<details>
<summary>Families and strengths · Native noise against clean peers</summary>

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| trough | V0 | low | 591 | 23.55 [21.17, 25.94] | 24.11 [21.68, 26.56] | -0.55 [-0.83, -0.29] | 0.00 [0.00, 0.00] |
| trough | V0 | middle | 546 | 48.13 [44.95, 51.39] | 46.29 [43.15, 49.60] | 1.84 [1.40, 2.31] | 0.00 [0.00, 0.00] |
| trough | V0 | high | 591 | 80.94 [78.88, 83.04] | 79.32 [77.09, 81.61] | 1.62 [1.26, 2.01] | 0.00 [0.00, 0.00] |
| trough | V1 | low | 591 | 81.85 [79.68, 83.95] | 81.97 [79.81, 84.05] | -0.12 [-0.23, -0.02] | 0.44 [0.20, 0.69] |
| trough | V1 | middle | 546 | 48.79 [45.40, 52.14] | 47.95 [44.57, 51.24] | 0.84 [0.60, 1.09] | -0.99 [-1.41, -0.59] |
| trough | V1 | high | 591 | 22.62 [20.15, 25.09] | 19.92 [17.73, 22.32] | 2.69 [2.18, 3.24] | 1.07 [0.54, 1.60] |
| trough | V2 | low | 591 | 38.18 [35.22, 41.10] | 38.82 [35.83, 41.78] | -0.65 [-1.00, -0.32] | -0.09 [-0.36, 0.17] |
| trough | V2 | middle | 546 | 40.80 [37.63, 44.13] | 38.35 [35.28, 41.63] | 2.45 [1.85, 3.05] | 0.61 [0.13, 1.11] |
| trough | V2 | high | 591 | 75.86 [73.32, 78.48] | 71.94 [68.93, 74.97] | 3.93 [3.15, 4.87] | 2.30 [1.66, 3.10] |
| trough | V3 | low | 591 | 49.49 [46.21, 52.77] | 50.62 [47.39, 53.93] | -1.13 [-1.58, -0.72] | -0.58 [-0.89, -0.30] |
| trough | V3 | middle | 546 | 51.85 [48.44, 55.20] | 49.53 [46.11, 52.90] | 2.32 [1.76, 2.88] | 0.48 [0.08, 0.88] |
| trough | V3 | high | 591 | 52.65 [49.39, 55.95] | 49.81 [46.49, 53.20] | 2.84 [2.40, 3.34] | 1.22 [0.80, 1.67] |
| trough | C0 | low | 591 | 48.78 [46.23, 51.58] | 48.64 [46.10, 51.48] | 0.14 [-0.14, 0.43] | 0.69 [0.32, 1.08] |
| trough | C0 | middle | 546 | 50.23 [47.36, 53.14] | 50.20 [47.34, 53.07] | 0.04 [-0.24, 0.33] | -1.80 [-2.35, -1.27] |
| trough | C0 | high | 591 | 49.93 [47.60, 52.41] | 49.67 [47.30, 52.14] | 0.26 [-0.01, 0.51] | -1.36 [-1.85, -0.89] |
| emission | V0 | low | 591 | 26.62 [23.96, 29.29] | 24.11 [21.68, 26.56] | 2.51 [1.96, 3.13] | 0.00 [0.00, 0.00] |
| emission | V0 | middle | 546 | 52.01 [48.79, 55.27] | 46.29 [43.15, 49.60] | 5.72 [4.85, 6.66] | 0.00 [0.00, 0.00] |
| emission | V0 | high | 591 | 82.52 [80.57, 84.51] | 79.32 [77.09, 81.61] | 3.20 [2.57, 3.89] | 0.00 [0.00, 0.00] |
| emission | V1 | low | 591 | 82.21 [80.08, 84.28] | 81.97 [79.81, 84.05] | 0.24 [0.13, 0.37] | -2.27 [-2.85, -1.75] |
| emission | V1 | middle | 546 | 48.92 [45.49, 52.26] | 47.95 [44.57, 51.24] | 0.97 [0.76, 1.21] | -4.75 [-5.64, -3.94] |
| emission | V1 | high | 591 | 21.44 [19.09, 23.81] | 19.92 [17.73, 22.32] | 1.51 [1.14, 1.90] | -1.68 [-2.36, -1.09] |
| emission | V2 | low | 591 | 41.62 [38.56, 44.57] | 38.82 [35.83, 41.78] | 2.79 [2.20, 3.37] | 0.28 [-0.12, 0.68] |
| emission | V2 | middle | 546 | 45.15 [42.01, 48.41] | 38.35 [35.28, 41.63] | 6.80 [5.76, 7.92] | 1.08 [0.26, 1.91] |
| emission | V2 | high | 591 | 77.12 [74.75, 79.56] | 71.94 [68.93, 74.97] | 5.18 [4.09, 6.43] | 1.99 [1.18, 2.94] |
| emission | V3 | low | 591 | 55.17 [51.81, 58.50] | 50.62 [47.39, 53.93] | 4.55 [3.57, 5.49] | 2.04 [1.42, 2.66] |
| emission | V3 | middle | 546 | 57.60 [54.37, 60.84] | 49.53 [46.11, 52.90] | 8.06 [6.89, 9.22] | 2.35 [1.53, 3.16] |
| emission | V3 | high | 591 | 55.45 [52.30, 58.62] | 49.81 [46.49, 53.20] | 5.64 [4.88, 6.47] | 2.45 [1.77, 3.15] |
| emission | C0 | low | 591 | 50.81 [48.22, 53.53] | 50.55 [47.88, 53.39] | 0.25 [-0.25, 0.77] | -2.26 [-3.05, -1.49] |
| emission | C0 | middle | 546 | 47.97 [44.99, 50.91] | 48.14 [45.26, 51.13] | -0.17 [-0.66, 0.30] | -5.89 [-7.01, -4.86] |
| emission | C0 | high | 591 | 49.98 [47.32, 52.77] | 50.30 [47.70, 52.97] | -0.32 [-0.76, 0.13] | -3.51 [-4.31, -2.70] |
| doublet | V0 | low | 558 | 26.33 [23.67, 29.06] | 24.79 [22.24, 27.39] | 1.54 [1.06, 2.06] | 0.00 [0.00, 0.00] |
| doublet | V0 | middle | 522 | 51.30 [48.10, 54.70] | 46.64 [43.43, 50.04] | 4.67 [3.83, 5.47] | 0.00 [0.00, 0.00] |
| doublet | V0 | high | 555 | 82.78 [80.84, 84.94] | 79.47 [77.20, 81.85] | 3.31 [2.63, 4.07] | 0.00 [0.00, 0.00] |
| doublet | V1 | low | 558 | 81.90 [79.66, 84.04] | 81.75 [79.50, 83.89] | 0.15 [0.08, 0.23] | -1.39 [-1.87, -0.94] |
| doublet | V1 | middle | 522 | 48.76 [45.31, 52.20] | 48.07 [44.71, 51.41] | 0.69 [0.52, 0.89] | -3.97 [-4.76, -3.21] |
| doublet | V1 | high | 555 | 21.80 [19.36, 24.36] | 20.24 [17.88, 22.70] | 1.56 [1.27, 1.88] | -1.75 [-2.51, -1.09] |
| doublet | V2 | low | 558 | 40.65 [37.64, 43.76] | 39.42 [36.43, 42.49] | 1.23 [0.84, 1.62] | -0.31 [-0.66, 0.03] |
| doublet | V2 | middle | 522 | 41.46 [38.17, 44.98] | 38.50 [35.25, 41.85] | 2.96 [2.40, 3.55] | -1.71 [-2.48, -1.02] |
| doublet | V2 | high | 555 | 73.84 [70.89, 76.78] | 72.24 [69.09, 75.41] | 1.60 [1.10, 2.17] | -1.71 [-2.37, -1.05] |
| doublet | V3 | low | 558 | 54.59 [51.11, 58.16] | 51.79 [48.43, 55.33] | 2.81 [1.89, 3.70] | 1.27 [0.70, 1.85] |
| doublet | V3 | middle | 522 | 56.59 [53.19, 60.01] | 50.01 [46.40, 53.52] | 6.59 [5.50, 7.74] | 1.92 [1.21, 2.66] |
| doublet | V3 | high | 555 | 55.89 [52.58, 59.18] | 50.03 [46.51, 53.51] | 5.86 [5.06, 6.73] | 2.55 [1.87, 3.25] |
| doublet | C0 | low | 558 | 51.82 [48.98, 54.67] | 51.76 [49.00, 54.59] | 0.06 [-0.38, 0.52] | -1.48 [-2.18, -0.79] |
| doublet | C0 | middle | 522 | 51.55 [48.86, 54.41] | 51.68 [49.01, 54.62] | -0.14 [-0.57, 0.31] | -4.80 [-5.72, -3.90] |
| doublet | C0 | high | 555 | 48.94 [46.14, 51.74] | 48.99 [46.21, 51.72] | -0.05 [-0.49, 0.36] | -3.37 [-4.20, -2.58] |
| slope | V0 | low | 591 | 25.85 [23.26, 28.44] | 24.11 [21.68, 26.56] | 1.74 [1.14, 2.33] | 0.00 [0.00, 0.00] |
| slope | V0 | middle | 546 | 46.93 [43.79, 50.13] | 46.29 [43.15, 49.60] | 0.64 [-0.14, 1.38] | 0.00 [0.00, 0.00] |
| slope | V0 | high | 591 | 78.05 [75.65, 80.44] | 79.32 [77.09, 81.61] | -1.27 [-1.84, -0.75] | 0.00 [0.00, 0.00] |
| slope | V1 | low | 591 | 81.75 [79.55, 83.87] | 81.97 [79.81, 84.05] | -0.22 [-0.39, -0.07] | -1.97 [-2.52, -1.39] |
| slope | V1 | middle | 546 | 48.94 [45.61, 52.27] | 47.95 [44.57, 51.24] | 1.00 [0.62, 1.43] | 0.35 [-0.32, 1.04] |
| slope | V1 | high | 591 | 20.25 [17.89, 22.70] | 19.92 [17.73, 22.32] | 0.33 [-0.37, 1.07] | 1.59 [1.03, 2.21] |
| slope | V2 | low | 591 | 41.62 [38.60, 44.69] | 38.82 [35.83, 41.78] | 2.79 [2.11, 3.52] | 1.05 [0.67, 1.48] |
| slope | V2 | middle | 546 | 40.70 [37.54, 44.00] | 38.35 [35.28, 41.63] | 2.35 [1.09, 3.65] | 1.70 [0.89, 2.54] |
| slope | V2 | high | 591 | 70.44 [67.36, 73.60] | 71.94 [68.93, 74.97] | -1.49 [-2.83, -0.19] | -0.22 [-1.20, 0.70] |
| slope | V3 | low | 591 | 53.79 [50.49, 57.15] | 50.62 [47.39, 53.93] | 3.17 [2.26, 4.10] | 1.43 [0.93, 1.99] |
| slope | V3 | middle | 546 | 50.32 [46.80, 53.85] | 49.53 [46.11, 52.90] | 0.79 [-0.36, 1.85] | 0.15 [-0.45, 0.77] |
| slope | V3 | high | 591 | 47.31 [43.96, 50.57] | 49.81 [46.49, 53.20] | -2.50 [-3.51, -1.54] | -1.24 [-1.93, -0.54] |
| slope | C0 | low | 591 | 49.39 [46.90, 52.04] | 49.52 [47.04, 52.14] | -0.13 [-0.56, 0.27] | -1.88 [-2.62, -1.12] |
| slope | C0 | middle | 546 | 49.76 [47.05, 52.27] | 49.94 [47.29, 52.46] | -0.18 [-0.53, 0.20] | -0.82 [-1.65, 0.05] |
| slope | C0 | high | 591 | 50.82 [48.23, 53.59] | 50.65 [47.99, 53.46] | 0.17 [-0.22, 0.60] | 1.43 [0.81, 2.10] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| trough | V0 | 2.18 [1.72, 2.64] | 0.00 [0.00, 0.00] |
| trough | V1 | 2.81 [2.30, 3.36] | 0.64 [0.02, 1.19] |
| trough | V2 | 4.57 [3.70, 5.61] | 2.40 [1.65, 3.26] |
| trough | V3 | 3.97 [3.34, 4.67] | 1.79 [1.26, 2.36] |
| trough | C0 | 0.12 [-0.27, 0.47] | -2.06 [-2.53, -1.45] |
| emission | V0 | 0.69 [-0.28, 1.58] | 0.00 [0.00, 0.00] |
| emission | V1 | 1.27 [0.88, 1.68] | 0.58 [-0.28, 1.23] |
| emission | V2 | 2.39 [1.17, 3.72] | 1.71 [0.77, 2.70] |
| emission | V3 | 1.09 [-0.16, 2.36] | 0.40 [-0.43, 1.29] |
| emission | C0 | -0.57 [-1.16, 0.02] | -0.11 [-1.16, 0.78] |
| doublet | V0 | 1.77 [0.87, 2.66] | 0.00 [0.00, 0.00] |
| doublet | V1 | 1.41 [1.11, 1.73] | -0.36 [-1.23, 0.49] |
| doublet | V2 | 0.37 [-0.26, 1.03] | -1.40 [-2.16, -0.55] |
| doublet | V3 | 3.05 [1.88, 4.35] | 1.28 [0.39, 2.20] |
| doublet | C0 | -0.11 [-0.65, 0.43] | -1.66 [-2.52, -0.54] |
| slope | V0 | -3.01 [-3.79, -2.23] | 0.00 [0.00, 0.00] |
| slope | V1 | 0.55 [-0.15, 1.28] | -2.46 [-3.55, -1.23] |
| slope | V2 | -4.29 [-5.84, -2.85] | 1.28 [0.29, 2.38] |
| slope | V3 | -5.68 [-7.03, -4.38] | 2.67 [1.82, 3.55] |
| slope | C0 | 0.30 [-0.22, 0.85] | -2.71 [-3.58, -1.77] |

#### Trough

| Cell | Eligible / attempted | Unsupported | Normalization failures |
| --- | --- | --- | --- |
| trough-0.10 | 576 / 576 | 0 | 0 |
| trough-0.25 | 576 / 576 | 0 | 0 |
| trough-0.50 | 576 / 576 | 0 | 0 |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| trough-0.10 | V0 | low | 197 | 23.66 [21.28, 26.06] | 24.11 [21.68, 26.56] | -0.45 [-0.62, -0.28] | 0.00 [0.00, 0.00] |
| trough-0.10 | V0 | middle | 182 | 46.32 [43.16, 49.64] | 46.29 [43.15, 49.60] | 0.03 [-0.16, 0.22] | 0.00 [0.00, 0.00] |
| trough-0.10 | V0 | high | 197 | 79.33 [77.12, 81.58] | 79.32 [77.09, 81.61] | 0.01 [-0.18, 0.15] | 0.00 [0.00, 0.00] |
| trough-0.10 | V1 | low | 197 | 81.83 [79.66, 83.92] | 81.97 [79.81, 84.05] | -0.14 [-0.24, -0.07] | 0.31 [0.13, 0.49] |
| trough-0.10 | V1 | middle | 182 | 47.88 [44.48, 51.15] | 47.95 [44.57, 51.24] | -0.07 [-0.18, 0.05] | -0.10 [-0.29, 0.10] |
| trough-0.10 | V1 | high | 197 | 20.16 [17.90, 22.54] | 19.92 [17.73, 22.32] | 0.23 [0.07, 0.41] | 0.22 [0.01, 0.45] |
| trough-0.10 | V2 | low | 197 | 38.26 [35.31, 41.16] | 38.82 [35.83, 41.78] | -0.57 [-0.77, -0.38] | -0.12 [-0.34, 0.09] |
| trough-0.10 | V2 | middle | 182 | 38.39 [35.27, 41.61] | 38.35 [35.28, 41.63] | 0.03 [-0.25, 0.33] | 0.00 [-0.29, 0.28] |
| trough-0.10 | V2 | high | 197 | 72.42 [69.43, 75.41] | 71.94 [68.93, 74.97] | 0.49 [0.24, 0.77] | 0.48 [0.23, 0.77] |
| trough-0.10 | V3 | low | 197 | 49.78 [46.57, 53.12] | 50.62 [47.39, 53.93] | -0.84 [-1.11, -0.60] | -0.39 [-0.63, -0.18] |
| trough-0.10 | V3 | middle | 182 | 49.53 [46.06, 52.93] | 49.53 [46.11, 52.90] | 0.00 [-0.28, 0.28] | -0.03 [-0.28, 0.20] |
| trough-0.10 | V3 | high | 197 | 50.02 [46.60, 53.40] | 49.81 [46.49, 53.20] | 0.21 [0.01, 0.42] | 0.20 [0.01, 0.43] |
| trough-0.10 | C0 | low | 197 | 50.81 [46.43, 55.22] | 50.76 [46.44, 55.17] | 0.05 [-0.10, 0.23] | 0.50 [0.28, 0.73] |
| trough-0.10 | C0 | middle | 182 | 47.28 [42.68, 51.98] | 47.41 [42.78, 52.09] | -0.13 [-0.33, 0.06] | -0.16 [-0.45, 0.11] |
| trough-0.10 | C0 | high | 197 | 50.03 [45.47, 55.21] | 50.04 [45.45, 55.19] | 0.00 [-0.18, 0.15] | -0.01 [-0.25, 0.22] |
| trough-0.25 | V0 | low | 197 | 23.33 [20.95, 25.73] | 24.11 [21.68, 26.56] | -0.77 [-1.06, -0.50] | 0.00 [0.00, 0.00] |
| trough-0.25 | V0 | middle | 182 | 47.23 [44.06, 50.54] | 46.29 [43.15, 49.60] | 0.93 [0.55, 1.35] | 0.00 [0.00, 0.00] |
| trough-0.25 | V0 | high | 197 | 80.31 [78.14, 82.51] | 79.32 [77.09, 81.61] | 0.99 [0.69, 1.35] | 0.00 [0.00, 0.00] |
| trough-0.25 | V1 | low | 197 | 81.79 [79.63, 83.88] | 81.97 [79.81, 84.05] | -0.18 [-0.32, -0.07] | 0.59 [0.33, 0.87] |
| trough-0.25 | V1 | middle | 182 | 48.27 [44.89, 51.60] | 47.95 [44.57, 51.24] | 0.33 [0.09, 0.56] | -0.61 [-1.00, -0.23] |
| trough-0.25 | V1 | high | 197 | 21.42 [19.04, 23.82] | 19.92 [17.73, 22.32] | 1.49 [1.09, 1.94] | 0.50 [0.04, 0.97] |
| trough-0.25 | V2 | low | 197 | 37.89 [34.93, 40.83] | 38.82 [35.83, 41.78] | -0.93 [-1.30, -0.61] | -0.16 [-0.49, 0.15] |
| trough-0.25 | V2 | middle | 182 | 39.60 [36.42, 42.95] | 38.35 [35.28, 41.63] | 1.24 [0.68, 1.85] | 0.31 [-0.20, 0.83] |
| trough-0.25 | V2 | high | 197 | 74.72 [72.04, 77.47] | 71.94 [68.93, 74.97] | 2.78 [2.10, 3.60] | 1.79 [1.18, 2.51] |
| trough-0.25 | V3 | low | 197 | 49.13 [45.91, 52.44] | 50.62 [47.39, 53.93] | -1.49 [-1.95, -1.08] | -0.71 [-1.06, -0.41] |
| trough-0.25 | V3 | middle | 182 | 50.69 [47.20, 54.14] | 49.53 [46.11, 52.90] | 1.16 [0.66, 1.70] | 0.22 [-0.17, 0.64] |
| trough-0.25 | V3 | high | 197 | 51.53 [48.20, 54.89] | 49.81 [46.49, 53.20] | 1.72 [1.32, 2.17] | 0.72 [0.34, 1.10] |
| trough-0.25 | C0 | low | 197 | 46.70 [42.17, 51.33] | 46.63 [42.05, 51.28] | 0.07 [-0.28, 0.43] | 0.84 [0.40, 1.32] |
| trough-0.25 | C0 | middle | 182 | 49.92 [45.04, 54.70] | 50.14 [45.25, 54.92] | -0.23 [-0.57, 0.09] | -1.16 [-1.67, -0.67] |
| trough-0.25 | C0 | high | 197 | 50.92 [46.20, 55.23] | 50.55 [45.89, 54.81] | 0.37 [0.05, 0.73] | -0.62 [-1.08, -0.17] |
| trough-0.50 | V0 | low | 197 | 23.66 [21.23, 26.11] | 24.11 [21.68, 26.56] | -0.44 [-0.87, -0.03] | 0.00 [0.00, 0.00] |
| trough-0.50 | V0 | middle | 182 | 50.83 [47.59, 54.11] | 46.29 [43.15, 49.60] | 4.54 [3.69, 5.46] | 0.00 [0.00, 0.00] |
| trough-0.50 | V0 | high | 197 | 83.18 [81.29, 85.12] | 79.32 [77.09, 81.61] | 3.86 [3.09, 4.74] | 0.00 [0.00, 0.00] |
| trough-0.50 | V1 | low | 197 | 81.94 [79.77, 84.02] | 81.97 [79.81, 84.05] | -0.03 [-0.18, 0.13] | 0.42 [0.04, 0.82] |
| trough-0.50 | V1 | middle | 182 | 50.22 [46.73, 53.63] | 47.95 [44.57, 51.24] | 2.27 [1.74, 2.78] | -2.27 [-3.19, -1.43] |
| trough-0.50 | V1 | high | 197 | 26.28 [23.44, 29.17] | 19.92 [17.73, 22.32] | 6.36 [5.27, 7.53] | 2.50 [1.34, 3.62] |
| trough-0.50 | V2 | low | 197 | 38.38 [35.36, 41.35] | 38.82 [35.83, 41.78] | -0.44 [-1.04, 0.17] | 0.00 [-0.39, 0.41] |
| trough-0.50 | V2 | middle | 182 | 44.43 [41.13, 47.77] | 38.35 [35.28, 41.63] | 6.07 [4.98, 7.25] | 1.53 [0.57, 2.49] |
| trough-0.50 | V2 | high | 197 | 80.44 [78.19, 82.73] | 71.94 [68.93, 74.97] | 8.51 [6.89, 10.49] | 4.65 [3.37, 6.26] |
| trough-0.50 | V3 | low | 197 | 49.56 [46.27, 52.87] | 50.62 [47.39, 53.93] | -1.06 [-1.84, -0.33] | -0.62 [-1.12, -0.16] |
| trough-0.50 | V3 | middle | 182 | 55.32 [51.79, 58.78] | 49.53 [46.11, 52.90] | 5.79 [4.71, 6.86] | 1.25 [0.45, 2.04] |
| trough-0.50 | V3 | high | 197 | 56.40 [53.27, 59.56] | 49.81 [46.49, 53.20] | 6.59 [5.69, 7.61] | 2.73 [1.84, 3.69] |
| trough-0.50 | C0 | low | 197 | 48.83 [44.08, 54.11] | 48.53 [43.85, 53.77] | 0.30 [-0.46, 1.10] | 0.74 [-0.09, 1.62] |
| trough-0.50 | C0 | middle | 182 | 53.50 [48.59, 58.66] | 53.03 [48.15, 58.31] | 0.47 [-0.28, 1.26] | -4.07 [-5.35, -2.88] |
| trough-0.50 | C0 | high | 197 | 48.84 [44.16, 53.58] | 48.44 [43.82, 53.10] | 0.40 [-0.30, 1.11] | -3.46 [-4.62, -2.35] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| trough-0.10 | V0 | 0.45 [0.21, 0.68] | 0.00 [0.00, 0.00] |
| trough-0.10 | V1 | 0.37 [0.19, 0.56] | -0.08 [-0.36, 0.20] |
| trough-0.10 | V2 | 1.05 [0.73, 1.41] | 0.60 [0.25, 0.97] |
| trough-0.10 | V3 | 1.05 [0.73, 1.40] | 0.59 [0.29, 0.94] |
| trough-0.10 | C0 | -0.05 [-0.30, 0.15] | -0.40 [-0.62, -0.05] |
| trough-0.25 | V0 | 1.77 [1.34, 2.22] | 0.00 [0.00, 0.00] |
| trough-0.25 | V1 | 1.68 [1.25, 2.12] | -0.09 [-0.63, 0.43] |
| trough-0.25 | V2 | 3.71 [2.92, 4.65] | 1.95 [1.21, 2.79] |
| trough-0.25 | V3 | 3.20 [2.60, 3.87] | 1.44 [0.93, 1.97] |
| trough-0.25 | C0 | 0.30 [-0.13, 0.74] | -1.46 [-2.06, -0.84] |
| trough-0.50 | V0 | 4.31 [3.40, 5.29] | 0.00 [0.00, 0.00] |
| trough-0.50 | V1 | 6.39 [5.27, 7.57] | 2.08 [0.80, 3.29] |
| trough-0.50 | V2 | 8.95 [7.16, 11.05] | 4.64 [3.24, 6.34] |
| trough-0.50 | V3 | 7.65 [6.46, 8.98] | 3.35 [2.32, 4.43] |
| trough-0.50 | C0 | 0.10 [-0.91, 1.08] | -4.20 [-5.02, -2.78] |

#### Emission

| Cell | Eligible / attempted | Unsupported | Normalization failures |
| --- | --- | --- | --- |
| emission-0.15 | 576 / 576 | 0 | 0 |
| emission-0.40 | 576 / 576 | 0 | 0 |
| emission-0.80 | 576 / 576 | 0 | 0 |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| emission-0.15 | V0 | low | 197 | 24.29 [21.79, 26.78] | 24.11 [21.68, 26.56] | 0.18 [-0.06, 0.41] | 0.00 [0.00, 0.00] |
| emission-0.15 | V0 | middle | 182 | 46.86 [43.68, 50.13] | 46.29 [43.15, 49.60] | 0.57 [0.22, 0.91] | 0.00 [0.00, 0.00] |
| emission-0.15 | V0 | high | 197 | 79.39 [77.14, 81.66] | 79.32 [77.09, 81.61] | 0.07 [-0.18, 0.33] | 0.00 [0.00, 0.00] |
| emission-0.15 | V1 | low | 197 | 81.95 [79.78, 84.05] | 81.97 [79.81, 84.05] | -0.02 [-0.09, 0.05] | -0.20 [-0.43, 0.03] |
| emission-0.15 | V1 | middle | 182 | 48.00 [44.57, 51.30] | 47.95 [44.57, 51.24] | 0.05 [-0.04, 0.16] | -0.51 [-0.84, -0.18] |
| emission-0.15 | V1 | high | 197 | 19.87 [17.64, 22.22] | 19.92 [17.73, 22.32] | -0.06 [-0.20, 0.08] | -0.12 [-0.39, 0.13] |
| emission-0.15 | V2 | low | 197 | 39.09 [36.07, 42.08] | 38.82 [35.83, 41.78] | 0.26 [0.04, 0.49] | 0.08 [-0.16, 0.32] |
| emission-0.15 | V2 | middle | 182 | 38.90 [35.78, 42.10] | 38.35 [35.28, 41.63] | 0.55 [0.19, 0.93] | -0.02 [-0.42, 0.37] |
| emission-0.15 | V2 | high | 197 | 72.26 [69.27, 75.22] | 71.94 [68.93, 74.97] | 0.32 [-0.03, 0.71] | 0.25 [-0.06, 0.58] |
| emission-0.15 | V3 | low | 197 | 51.17 [47.93, 54.52] | 50.62 [47.39, 53.93] | 0.55 [0.11, 0.97] | 0.37 [0.05, 0.70] |
| emission-0.15 | V3 | middle | 182 | 50.18 [46.79, 53.59] | 49.53 [46.11, 52.90] | 0.65 [0.19, 1.14] | 0.08 [-0.29, 0.48] |
| emission-0.15 | V3 | high | 197 | 49.88 [46.53, 53.22] | 49.81 [46.49, 53.20] | 0.07 [-0.20, 0.35] | 0.00 [-0.27, 0.28] |
| emission-0.15 | C0 | low | 197 | 49.89 [45.36, 54.48] | 49.82 [45.24, 54.39] | 0.07 [-0.20, 0.35] | -0.11 [-0.45, 0.25] |
| emission-0.15 | C0 | middle | 182 | 46.07 [41.22, 51.01] | 45.98 [41.12, 50.94] | 0.09 [-0.20, 0.38] | -0.48 [-0.94, -0.02] |
| emission-0.15 | C0 | high | 197 | 47.00 [42.37, 51.53] | 46.98 [42.32, 51.48] | 0.01 [-0.24, 0.25] | -0.06 [-0.41, 0.31] |
| emission-0.40 | V0 | low | 197 | 25.70 [23.09, 28.35] | 24.11 [21.68, 26.56] | 1.60 [1.11, 2.14] | 0.00 [0.00, 0.00] |
| emission-0.40 | V0 | middle | 182 | 50.07 [46.81, 53.42] | 46.29 [43.15, 49.60] | 3.77 [2.94, 4.73] | 0.00 [0.00, 0.00] |
| emission-0.40 | V0 | high | 197 | 81.56 [79.51, 83.67] | 79.32 [77.09, 81.61] | 2.24 [1.60, 2.95] | 0.00 [0.00, 0.00] |
| emission-0.40 | V1 | low | 197 | 82.10 [79.96, 84.18] | 81.97 [79.81, 84.05] | 0.13 [0.01, 0.25] | -1.47 [-1.98, -1.01] |
| emission-0.40 | V1 | middle | 182 | 48.45 [45.04, 51.74] | 47.95 [44.57, 51.24] | 0.50 [0.30, 0.73] | -3.27 [-4.15, -2.50] |
| emission-0.40 | V1 | high | 197 | 20.71 [18.44, 23.07] | 19.92 [17.73, 22.32] | 0.78 [0.46, 1.12] | -1.46 [-2.20, -0.84] |
| emission-0.40 | V2 | low | 197 | 40.53 [37.49, 43.51] | 38.82 [35.83, 41.78] | 1.71 [1.18, 2.26] | 0.11 [-0.32, 0.55] |
| emission-0.40 | V2 | middle | 182 | 42.31 [39.16, 45.70] | 38.35 [35.28, 41.63] | 3.96 [3.03, 4.92] | 0.18 [-0.66, 1.01] |
| emission-0.40 | V2 | high | 197 | 75.52 [72.83, 78.19] | 71.94 [68.93, 74.97] | 3.59 [2.58, 4.81] | 1.35 [0.47, 2.33] |
| emission-0.40 | V3 | low | 197 | 53.70 [50.36, 57.05] | 50.62 [47.39, 53.93] | 3.07 [2.11, 4.01] | 1.48 [0.84, 2.11] |
| emission-0.40 | V3 | middle | 182 | 54.34 [51.02, 57.72] | 49.53 [46.11, 52.90] | 4.81 [3.77, 5.89] | 1.04 [0.29, 1.84] |
| emission-0.40 | V3 | high | 197 | 53.11 [49.80, 56.37] | 49.81 [46.49, 53.20] | 3.30 [2.60, 4.17] | 1.06 [0.37, 1.75] |
| emission-0.40 | C0 | low | 197 | 51.96 [47.22, 56.84] | 51.90 [47.06, 56.84] | 0.06 [-0.54, 0.67] | -1.54 [-2.30, -0.70] |
| emission-0.40 | C0 | middle | 182 | 52.09 [47.49, 56.78] | 52.38 [47.67, 57.17] | -0.29 [-0.91, 0.35] | -4.06 [-5.24, -3.01] |
| emission-0.40 | C0 | high | 197 | 50.54 [45.53, 55.47] | 51.03 [46.12, 56.01] | -0.49 [-1.11, 0.15] | -2.73 [-3.62, -1.89] |
| emission-0.80 | V0 | low | 197 | 29.86 [26.91, 32.88] | 24.11 [21.68, 26.56] | 5.75 [4.70, 6.96] | 0.00 [0.00, 0.00] |
| emission-0.80 | V0 | middle | 182 | 59.10 [55.67, 62.43] | 46.29 [43.15, 49.60] | 12.81 [11.14, 14.62] | 0.00 [0.00, 0.00] |
| emission-0.80 | V0 | high | 197 | 86.60 [84.94, 88.33] | 79.32 [77.09, 81.61] | 7.28 [6.05, 8.63] | 0.00 [0.00, 0.00] |
| emission-0.80 | V1 | low | 197 | 82.59 [80.48, 84.63] | 81.97 [79.81, 84.05] | 0.62 [0.42, 0.87] | -5.14 [-6.29, -4.11] |
| emission-0.80 | V1 | middle | 182 | 50.30 [46.82, 53.67] | 47.95 [44.57, 51.24] | 2.36 [1.90, 2.85] | -10.45 [-12.19, -8.92] |
| emission-0.80 | V1 | high | 197 | 23.73 [21.15, 26.26] | 19.92 [17.73, 22.32] | 3.81 [3.06, 4.60] | -3.47 [-4.75, -2.36] |
| emission-0.80 | V2 | low | 197 | 45.23 [41.96, 48.27] | 38.82 [35.83, 41.78] | 6.40 [5.26, 7.58] | 0.65 [-0.19, 1.42] |
| emission-0.80 | V2 | middle | 182 | 54.24 [50.80, 57.69] | 38.35 [35.28, 41.63] | 15.89 [13.79, 18.13] | 3.08 [1.42, 4.76] |
| emission-0.80 | V2 | high | 197 | 83.58 [81.55, 85.64] | 71.94 [68.93, 74.97] | 11.64 [9.45, 14.18] | 4.36 [2.80, 6.27] |
| emission-0.80 | V3 | low | 197 | 60.66 [57.10, 64.22] | 50.62 [47.39, 53.93] | 10.04 [8.34, 11.74] | 4.28 [3.15, 5.39] |
| emission-0.80 | V3 | middle | 182 | 68.27 [64.95, 71.52] | 49.53 [46.11, 52.90] | 18.73 [16.49, 20.96] | 5.92 [4.23, 7.61] |
| emission-0.80 | V3 | high | 197 | 63.37 [60.40, 66.32] | 49.81 [46.49, 53.20] | 13.56 [12.03, 15.16] | 6.28 [5.00, 7.64] |
| emission-0.80 | C0 | low | 197 | 50.57 [45.80, 55.14] | 49.93 [45.17, 54.64] | 0.64 [-0.75, 2.09] | -5.12 [-6.98, -3.36] |
| emission-0.80 | C0 | middle | 182 | 45.76 [40.88, 50.84] | 46.07 [41.30, 51.20] | -0.31 [-1.64, 0.96] | -13.12 [-15.45, -10.95] |
| emission-0.80 | C0 | high | 197 | 52.41 [47.68, 57.21] | 52.88 [48.31, 57.74] | -0.48 [-1.55, 0.71] | -7.75 [-9.55, -6.01] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| emission-0.15 | V0 | -0.11 [-0.45, 0.24] | 0.00 [0.00, 0.00] |
| emission-0.15 | V1 | -0.04 [-0.20, 0.12] | -0.07 [-0.38, 0.11] |
| emission-0.15 | V2 | 0.06 [-0.39, 0.50] | -0.06 [-0.32, 0.41] |
| emission-0.15 | V3 | -0.48 [-1.01, 0.05] | 0.37 [-0.12, 0.78] |
| emission-0.15 | C0 | -0.06 [-0.40, 0.29] | -0.06 [-0.35, 0.31] |
| emission-0.40 | V0 | 0.65 [-0.23, 1.50] | 0.00 [0.00, 0.00] |
| emission-0.40 | V1 | 0.65 [0.31, 1.04] | 0.01 [-0.83, 0.64] |
| emission-0.40 | V2 | 1.88 [0.70, 3.15] | 1.23 [0.25, 2.28] |
| emission-0.40 | V3 | 0.23 [-1.03, 1.51] | -0.42 [-0.99, 0.88] |
| emission-0.40 | C0 | -0.55 [-1.35, 0.20] | -0.10 [-1.18, 0.96] |
| emission-0.80 | V0 | 1.52 [-0.39, 3.34] | 0.00 [0.00, 0.00] |
| emission-0.80 | V1 | 3.19 [2.38, 4.06] | 1.67 [0.01, 3.05] |
| emission-0.80 | V2 | 5.24 [2.75, 7.95] | 3.71 [1.90, 5.71] |
| emission-0.80 | V3 | 3.52 [1.28, 5.86] | 2.00 [0.15, 3.74] |
| emission-0.80 | C0 | -1.11 [-2.69, 0.56] | -0.41 [-2.50, 1.69] |

#### Doublet

| Cell | Eligible / attempted | Unsupported | Normalization failures |
| --- | --- | --- | --- |
| doublet-0.20 | 545 / 576 | 31 | 0 |
| doublet-0.45 | 545 / 576 | 31 | 0 |
| doublet-0.75 | 545 / 576 | 31 | 0 |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| doublet-0.20 | V0 | low | 186 | 24.65 [22.13, 27.25] | 24.79 [22.24, 27.39] | -0.14 [-0.42, 0.12] | 0.00 [0.00, 0.00] |
| doublet-0.20 | V0 | middle | 174 | 47.11 [43.93, 50.48] | 46.64 [43.43, 50.04] | 0.48 [0.08, 0.89] | 0.00 [0.00, 0.00] |
| doublet-0.20 | V0 | high | 185 | 80.20 [77.98, 82.58] | 79.47 [77.20, 81.85] | 0.73 [0.38, 1.09] | 0.00 [0.00, 0.00] |
| doublet-0.20 | V1 | low | 186 | 81.74 [79.51, 83.91] | 81.75 [79.50, 83.89] | -0.01 [-0.07, 0.05] | 0.13 [-0.13, 0.41] |
| doublet-0.20 | V1 | middle | 174 | 48.14 [44.76, 51.50] | 48.07 [44.71, 51.41] | 0.07 [-0.02, 0.17] | -0.41 [-0.81, -0.03] |
| doublet-0.20 | V1 | high | 185 | 20.58 [18.21, 23.10] | 20.24 [17.88, 22.70] | 0.34 [0.18, 0.53] | -0.39 [-0.77, -0.03] |
| doublet-0.20 | V2 | low | 186 | 39.36 [36.41, 42.39] | 39.42 [36.43, 42.49] | -0.06 [-0.30, 0.17] | 0.08 [-0.18, 0.34] |
| doublet-0.20 | V2 | middle | 174 | 38.80 [35.60, 42.22] | 38.50 [35.25, 41.85] | 0.30 [0.04, 0.58] | -0.18 [-0.56, 0.20] |
| doublet-0.20 | V2 | high | 185 | 72.58 [69.47, 75.75] | 72.24 [69.09, 75.41] | 0.34 [0.11, 0.58] | -0.39 [-0.75, -0.05] |
| doublet-0.20 | V3 | low | 186 | 51.56 [48.09, 55.11] | 51.79 [48.43, 55.33] | -0.23 [-0.70, 0.25] | -0.09 [-0.44, 0.26] |
| doublet-0.20 | V3 | middle | 174 | 50.57 [46.85, 54.19] | 50.01 [46.40, 53.52] | 0.57 [-0.02, 1.12] | 0.09 [-0.32, 0.47] |
| doublet-0.20 | V3 | high | 185 | 51.33 [47.83, 54.78] | 50.03 [46.51, 53.51] | 1.29 [0.88, 1.71] | 0.56 [0.19, 0.94] |
| doublet-0.20 | C0 | low | 186 | 50.58 [45.86, 55.30] | 50.69 [46.00, 55.43] | -0.11 [-0.48, 0.27] | 0.02 [-0.43, 0.50] |
| doublet-0.20 | C0 | middle | 174 | 51.99 [46.91, 57.08] | 52.05 [46.88, 57.03] | -0.06 [-0.36, 0.24] | -0.54 [-1.04, -0.05] |
| doublet-0.20 | C0 | high | 185 | 49.84 [44.78, 54.83] | 50.14 [45.09, 55.08] | -0.29 [-0.67, 0.07] | -1.03 [-1.54, -0.53] |
| doublet-0.45 | V0 | low | 186 | 25.70 [23.05, 28.41] | 24.79 [22.24, 27.39] | 0.91 [0.42, 1.44] | 0.00 [0.00, 0.00] |
| doublet-0.45 | V0 | middle | 174 | 50.39 [47.22, 53.78] | 46.64 [43.43, 50.04] | 3.75 [2.90, 4.62] | 0.00 [0.00, 0.00] |
| doublet-0.45 | V0 | high | 185 | 82.46 [80.49, 84.67] | 79.47 [77.20, 81.85] | 2.99 [2.27, 3.83] | 0.00 [0.00, 0.00] |
| doublet-0.45 | V1 | low | 186 | 81.83 [79.59, 83.98] | 81.75 [79.50, 83.89] | 0.08 [0.00, 0.16] | -0.83 [-1.34, -0.35] |
| doublet-0.45 | V1 | middle | 174 | 48.56 [45.10, 51.99] | 48.07 [44.71, 51.41] | 0.49 [0.31, 0.69] | -3.26 [-4.10, -2.45] |
| doublet-0.45 | V1 | high | 185 | 21.52 [19.06, 24.08] | 20.24 [17.88, 22.70] | 1.28 [0.97, 1.62] | -1.71 [-2.56, -0.99] |
| doublet-0.45 | V2 | low | 186 | 40.16 [37.13, 43.26] | 39.42 [36.43, 42.49] | 0.74 [0.32, 1.15] | -0.17 [-0.62, 0.23] |
| doublet-0.45 | V2 | middle | 174 | 40.68 [37.35, 44.18] | 38.50 [35.25, 41.85] | 2.17 [1.62, 2.76] | -1.58 [-2.43, -0.76] |
| doublet-0.45 | V2 | high | 185 | 73.51 [70.49, 76.54] | 72.24 [69.09, 75.41] | 1.27 [0.81, 1.80] | -1.72 [-2.44, -1.01] |
| doublet-0.45 | V3 | low | 186 | 53.50 [49.98, 57.06] | 51.79 [48.43, 55.33] | 1.71 [0.78, 2.63] | 0.80 [0.20, 1.40] |
| doublet-0.45 | V3 | middle | 174 | 54.87 [51.27, 58.30] | 50.01 [46.40, 53.52] | 4.86 [3.74, 5.96] | 1.12 [0.34, 1.89] |
| doublet-0.45 | V3 | high | 185 | 54.96 [51.59, 58.26] | 50.03 [46.51, 53.51] | 4.92 [4.06, 5.87] | 1.93 [1.11, 2.71] |
| doublet-0.45 | C0 | low | 186 | 50.09 [45.08, 55.35] | 49.66 [44.74, 54.93] | 0.43 [-0.36, 1.27] | -0.48 [-1.46, 0.51] |
| doublet-0.45 | C0 | middle | 174 | 50.17 [45.16, 55.30] | 50.50 [45.58, 55.65] | -0.33 [-0.86, 0.17] | -4.08 [-5.07, -3.10] |
| doublet-0.45 | C0 | high | 185 | 49.17 [44.20, 53.97] | 48.53 [43.58, 53.32] | 0.64 [-0.02, 1.30] | -2.35 [-3.37, -1.38] |
| doublet-0.75 | V0 | low | 186 | 28.64 [25.73, 31.52] | 24.79 [22.24, 27.39] | 3.85 [3.02, 4.72] | 0.00 [0.00, 0.00] |
| doublet-0.75 | V0 | middle | 174 | 56.41 [53.06, 59.91] | 46.64 [43.43, 50.04] | 9.77 [8.39, 11.18] | 0.00 [0.00, 0.00] |
| doublet-0.75 | V0 | high | 185 | 85.67 [83.92, 87.56] | 79.47 [77.20, 81.85] | 6.21 [5.09, 7.42] | 0.00 [0.00, 0.00] |
| doublet-0.75 | V1 | low | 186 | 82.12 [79.87, 84.26] | 81.75 [79.50, 83.89] | 0.38 [0.25, 0.52] | -3.47 [-4.33, -2.68] |
| doublet-0.75 | V1 | middle | 174 | 49.59 [46.09, 53.08] | 48.07 [44.71, 51.41] | 1.52 [1.19, 1.90] | -8.25 [-9.67, -6.93] |
| doublet-0.75 | V1 | high | 185 | 23.29 [20.74, 25.92] | 20.24 [17.88, 22.70] | 3.05 [2.58, 3.59] | -3.16 [-4.39, -2.09] |
| doublet-0.75 | V2 | low | 186 | 42.44 [39.37, 45.59] | 39.42 [36.43, 42.49] | 3.01 [2.36, 3.66] | -0.84 [-1.45, -0.23] |
| doublet-0.75 | V2 | middle | 174 | 44.89 [41.57, 48.43] | 38.50 [35.25, 41.85] | 6.39 [5.39, 7.49] | -3.38 [-4.70, -2.12] |
| doublet-0.75 | V2 | high | 185 | 75.41 [72.66, 78.29] | 72.24 [69.09, 75.41] | 3.18 [2.26, 4.21] | -3.03 [-4.15, -1.84] |
| doublet-0.75 | V3 | low | 186 | 58.73 [55.14, 62.16] | 51.79 [48.43, 55.33] | 6.94 [5.41, 8.43] | 3.09 [2.09, 4.14] |
| doublet-0.75 | V3 | middle | 174 | 64.33 [60.76, 67.64] | 50.01 [46.40, 53.52] | 14.32 [12.50, 16.29] | 4.55 [3.21, 5.97] |
| doublet-0.75 | V3 | high | 185 | 61.39 [58.23, 64.54] | 50.03 [46.51, 53.51] | 11.36 [10.03, 12.74] | 5.15 [4.01, 6.38] |
| doublet-0.75 | C0 | low | 186 | 54.80 [50.01, 59.72] | 54.94 [50.04, 59.98] | -0.14 [-1.13, 0.86] | -3.99 [-5.30, -2.65] |
| doublet-0.75 | C0 | middle | 174 | 52.48 [47.47, 57.42] | 52.50 [47.36, 57.63] | -0.02 [-1.18, 1.17] | -9.79 [-11.52, -8.04] |
| doublet-0.75 | C0 | high | 185 | 47.80 [43.15, 52.90] | 48.31 [43.73, 53.42] | -0.51 [-1.50, 0.52] | -6.72 [-8.17, -5.26] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| doublet-0.20 | V0 | 0.87 [0.41, 1.33] | 0.00 [0.00, 0.00] |
| doublet-0.20 | V1 | 0.35 [0.18, 0.53] | -0.52 [-1.00, -0.06] |
| doublet-0.20 | V2 | 0.40 [0.05, 0.76] | -0.47 [-0.90, -0.04] |
| doublet-0.20 | V3 | 1.52 [0.90, 2.18] | 0.65 [0.13, 1.15] |
| doublet-0.20 | C0 | -0.18 [-0.68, 0.31] | -0.69 [-1.18, -0.02] |
| doublet-0.45 | V0 | 2.08 [1.14, 3.04] | 0.00 [0.00, 0.00] |
| doublet-0.45 | V1 | 1.20 [0.87, 1.53] | -0.88 [-1.85, 0.05] |
| doublet-0.45 | V2 | 0.54 [-0.07, 1.16] | -1.55 [-2.37, -0.69] |
| doublet-0.45 | V3 | 3.21 [1.96, 4.62] | 1.13 [0.15, 2.11] |
| doublet-0.45 | C0 | 0.20 [-0.78, 1.15] | -1.88 [-2.70, -0.49] |
| doublet-0.75 | V0 | 2.36 [0.84, 3.85] | 0.00 [0.00, 0.00] |
| doublet-0.75 | V1 | 2.67 [2.16, 3.23] | 0.32 [-1.14, 1.69] |
| doublet-0.75 | V2 | 0.16 [-0.95, 1.33] | -2.19 [-3.32, -0.12] |
| doublet-0.75 | V3 | 4.42 [2.51, 6.46] | 2.06 [0.52, 3.66] |
| doublet-0.75 | C0 | -0.37 [-1.60, 0.87] | -1.99 [-3.50, 0.06] |

#### Slope

| Cell | Eligible / attempted | Unsupported | Normalization failures |
| --- | --- | --- | --- |
| slope-0.04 | 576 / 576 | 0 | 0 |
| slope-0.10 | 576 / 576 | 0 | 0 |
| slope-0.20 | 576 / 576 | 0 | 0 |

| Condition | Method | SNR | Pairs | Signal | Sham | Lift | Change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| slope-0.04 | V0 | low | 197 | 24.28 [21.83, 26.70] | 24.11 [21.68, 26.56] | 0.18 [-0.10, 0.46] | 0.00 [0.00, 0.00] |
| slope-0.04 | V0 | middle | 182 | 45.79 [42.61, 49.12] | 46.29 [43.15, 49.60] | -0.50 [-0.90, -0.13] | 0.00 [0.00, 0.00] |
| slope-0.04 | V0 | high | 197 | 78.42 [76.10, 80.81] | 79.32 [77.09, 81.61] | -0.89 [-1.24, -0.61] | 0.00 [0.00, 0.00] |
| slope-0.04 | V1 | low | 197 | 81.81 [79.64, 83.94] | 81.97 [79.81, 84.05] | -0.16 [-0.27, -0.06] | -0.33 [-0.63, -0.06] |
| slope-0.04 | V1 | middle | 182 | 48.15 [44.75, 51.48] | 47.95 [44.57, 51.24] | 0.20 [0.03, 0.40] | 0.70 [0.35, 1.09] |
| slope-0.04 | V1 | high | 197 | 19.57 [17.38, 21.92] | 19.92 [17.73, 22.32] | -0.35 [-0.69, -0.03] | 0.54 [0.20, 0.92] |
| slope-0.04 | V2 | low | 197 | 39.27 [36.28, 42.20] | 38.82 [35.83, 41.78] | 0.44 [0.14, 0.77] | 0.27 [-0.01, 0.54] |
| slope-0.04 | V2 | middle | 182 | 38.02 [34.97, 41.23] | 38.35 [35.28, 41.63] | -0.33 [-0.95, 0.28] | 0.17 [-0.37, 0.69] |
| slope-0.04 | V2 | high | 197 | 70.22 [67.01, 73.47] | 71.94 [68.93, 74.97] | -1.71 [-2.46, -1.03] | -0.82 [-1.43, -0.26] |
| slope-0.04 | V3 | low | 197 | 51.09 [47.79, 54.36] | 50.62 [47.39, 53.93] | 0.47 [0.02, 0.94] | 0.29 [0.00, 0.63] |
| slope-0.04 | V3 | middle | 182 | 48.71 [45.11, 52.20] | 49.53 [46.11, 52.90] | -0.82 [-1.37, -0.32] | -0.32 [-0.74, 0.09] |
| slope-0.04 | V3 | high | 197 | 48.20 [44.85, 51.55] | 49.81 [46.49, 53.20] | -1.61 [-2.09, -1.14] | -0.71 [-1.09, -0.31] |
| slope-0.04 | C0 | low | 197 | 48.79 [44.31, 53.53] | 48.78 [44.41, 53.50] | 0.02 [-0.31, 0.34] | -0.16 [-0.60, 0.27] |
| slope-0.04 | C0 | middle | 182 | 46.54 [41.63, 51.74] | 46.62 [41.68, 51.78] | -0.08 [-0.42, 0.28] | 0.42 [-0.09, 0.96] |
| slope-0.04 | C0 | high | 197 | 49.23 [44.56, 53.96] | 49.22 [44.60, 53.95] | 0.01 [-0.30, 0.31] | 0.91 [0.50, 1.36] |
| slope-0.10 | V0 | low | 197 | 25.13 [22.60, 27.61] | 24.11 [21.68, 26.56] | 1.02 [0.45, 1.58] | 0.00 [0.00, 0.00] |
| slope-0.10 | V0 | middle | 182 | 46.14 [42.89, 49.36] | 46.29 [43.15, 49.60] | -0.15 [-0.96, 0.60] | 0.00 [0.00, 0.00] |
| slope-0.10 | V0 | high | 197 | 77.55 [75.06, 80.03] | 79.32 [77.09, 81.61] | -1.77 [-2.37, -1.23] | 0.00 [0.00, 0.00] |
| slope-0.10 | V1 | low | 197 | 81.69 [79.51, 83.81] | 81.97 [79.81, 84.05] | -0.28 [-0.46, -0.12] | -1.30 [-1.87, -0.73] |
| slope-0.10 | V1 | middle | 182 | 48.66 [45.28, 51.97] | 47.95 [44.57, 51.24] | 0.71 [0.36, 1.12] | 0.86 [0.16, 1.60] |
| slope-0.10 | V1 | high | 197 | 19.52 [17.24, 21.98] | 19.92 [17.73, 22.32] | -0.40 [-1.06, 0.26] | 1.37 [0.75, 2.03] |
| slope-0.10 | V2 | low | 197 | 40.72 [37.70, 43.83] | 38.82 [35.83, 41.78] | 1.89 [1.26, 2.59] | 0.87 [0.45, 1.35] |
| slope-0.10 | V2 | middle | 182 | 39.45 [36.19, 42.82] | 38.35 [35.28, 41.63] | 1.10 [-0.14, 2.40] | 1.25 [0.38, 2.16] |
| slope-0.10 | V2 | high | 197 | 69.14 [65.80, 72.49] | 71.94 [68.93, 74.97] | -2.80 [-4.24, -1.46] | -1.03 [-2.10, -0.03] |
| slope-0.10 | V3 | low | 197 | 52.63 [49.26, 55.99] | 50.62 [47.39, 53.93] | 2.01 [1.12, 2.97] | 0.99 [0.45, 1.60] |
| slope-0.10 | V3 | middle | 182 | 49.25 [45.70, 52.83] | 49.53 [46.11, 52.90] | -0.28 [-1.41, 0.76] | -0.13 [-0.74, 0.52] |
| slope-0.10 | V3 | high | 197 | 46.53 [43.17, 49.86] | 49.81 [46.49, 53.20] | -3.28 [-4.25, -2.36] | -1.51 [-2.24, -0.74] |
| slope-0.10 | C0 | low | 197 | 50.66 [46.05, 54.92] | 50.58 [45.87, 54.86] | 0.08 [-0.53, 0.70] | -0.94 [-1.80, -0.04] |
| slope-0.10 | C0 | middle | 182 | 52.47 [47.49, 57.02] | 52.45 [47.39, 57.04] | 0.02 [-0.63, 0.66] | 0.17 [-0.81, 1.13] |
| slope-0.10 | C0 | high | 197 | 51.93 [47.22, 56.73] | 51.60 [46.93, 56.49] | 0.33 [-0.28, 0.91] | 2.10 [1.28, 2.89] |
| slope-0.20 | V0 | low | 197 | 28.14 [25.25, 30.96] | 24.11 [21.68, 26.56] | 4.03 [2.95, 5.09] | 0.00 [0.00, 0.00] |
| slope-0.20 | V0 | middle | 182 | 48.87 [45.52, 52.15] | 46.29 [43.15, 49.60] | 2.58 [1.23, 3.85] | 0.00 [0.00, 0.00] |
| slope-0.20 | V0 | high | 197 | 78.18 [75.79, 80.68] | 79.32 [77.09, 81.61] | -1.14 [-2.09, -0.24] | 0.00 [0.00, 0.00] |
| slope-0.20 | V1 | low | 197 | 81.73 [79.53, 83.86] | 81.97 [79.81, 84.05] | -0.24 [-0.52, 0.03] | -4.27 [-5.28, -3.26] |
| slope-0.20 | V1 | middle | 182 | 50.03 [46.59, 53.44] | 47.95 [44.57, 51.24] | 2.08 [1.40, 2.84] | -0.50 [-1.60, 0.64] |
| slope-0.20 | V1 | high | 197 | 21.66 [18.95, 24.38] | 19.92 [17.73, 22.32] | 1.73 [0.52, 3.01] | 2.87 [1.87, 3.93] |
| slope-0.20 | V2 | low | 197 | 44.87 [41.61, 48.09] | 38.82 [35.83, 41.78] | 6.05 [4.82, 7.35] | 2.02 [1.31, 2.79] |
| slope-0.20 | V2 | middle | 182 | 44.63 [41.08, 48.27] | 38.35 [35.28, 41.63] | 6.27 [4.17, 8.38] | 3.70 [2.40, 5.10] |
| slope-0.20 | V2 | high | 197 | 71.97 [68.70, 75.14] | 71.94 [68.93, 74.97] | 0.03 [-2.25, 2.30] | 1.17 [-0.44, 2.88] |
| slope-0.20 | V3 | low | 197 | 57.65 [54.20, 61.11] | 50.62 [47.39, 53.93] | 7.03 [5.53, 8.56] | 3.00 [2.15, 3.99] |
| slope-0.20 | V3 | middle | 182 | 53.01 [49.25, 56.66] | 49.53 [46.11, 52.90] | 3.48 [1.51, 5.31] | 0.90 [-0.09, 1.92] |
| slope-0.20 | V3 | high | 197 | 47.19 [43.72, 50.47] | 49.81 [46.49, 53.20] | -2.63 [-4.40, -0.92] | -1.49 [-2.59, -0.38] |
| slope-0.20 | C0 | low | 197 | 48.71 [44.05, 53.37] | 49.21 [44.40, 53.86] | -0.50 [-1.56, 0.51] | -4.53 [-6.05, -3.05] |
| slope-0.20 | C0 | middle | 182 | 50.28 [45.95, 54.91] | 50.76 [46.44, 55.51] | -0.48 [-1.38, 0.43] | -3.06 [-4.66, -1.37] |
| slope-0.20 | C0 | high | 197 | 51.30 [46.77, 56.00] | 51.14 [46.46, 55.85] | 0.16 [-0.81, 1.28] | 1.30 [0.08, 2.67] |

| Condition | Method | Gap | Absolute change in gap |
| --- | --- | --- | --- |
| slope-0.04 | V0 | -1.07 [-1.50, -0.67] | 0.00 [0.00, 0.00] |
| slope-0.04 | V1 | -0.20 [-0.56, 0.13] | -0.87 [-1.30, -0.41] |
| slope-0.04 | V2 | -2.16 [-2.98, -1.39] | 1.09 [0.46, 1.77] |
| slope-0.04 | V3 | -2.08 [-2.74, -1.46] | 1.01 [0.51, 1.51] |
| slope-0.04 | C0 | 0.00 [-0.43, 0.41] | -1.07 [-1.39, -0.40] |
| slope-0.10 | V0 | -2.79 [-3.56, -2.00] | 0.00 [0.00, 0.00] |
| slope-0.10 | V1 | -0.12 [-0.82, 0.55] | -2.67 [-3.29, -1.64] |
| slope-0.10 | V2 | -4.69 [-6.32, -3.27] | 1.90 [0.86, 3.09] |
| slope-0.10 | V3 | -5.29 [-6.64, -4.00] | 2.50 [1.59, 3.49] |
| slope-0.10 | C0 | 0.25 [-0.56, 1.03] | -2.54 [-3.30, -1.42] |
| slope-0.20 | V0 | -5.17 [-6.49, -3.81] | 0.00 [0.00, 0.00] |
| slope-0.20 | V1 | 1.97 [0.71, 3.27] | -3.19 [-5.34, -0.96] |
| slope-0.20 | V2 | -6.01 [-8.63, -3.49] | 0.84 [-0.93, 2.61] |
| slope-0.20 | V3 | -9.66 [-12.02, -7.41] | 4.49 [3.09, 5.99] |
| slope-0.20 | C0 | 0.66 [-0.56, 2.01] | -4.51 [-6.08, -2.54] |

</details>

## Simulation record

The [plan](plan.md) fixes the seed sequence. Each line couples the auxiliary permutation index with the same row number in the independent tile-swap table for compact display. The two streams are separate. Full precision is preserved in the execution evidence.

<details>
<summary>All 999 auxiliary C0 checks and all 999 conditional tile swaps</summary>

```text
index rho median swap_V0 swap_V1 swap_V2 swap_V3 swap_C0
1 0.0134302 50.3496503 0.1438071 0.0357685 0.1332635 0.2006974 -0.0473649
2 0.0000970 49.6503497 -0.0390056 0.0197469 0.0532794 -0.0542471 0.0207379
3 0.0223497 49.6503497 -0.0002517 0.0192453 -0.0672901 0.0154910 0.0335324
4 0.0299381 51.0489510 -0.0550364 0.0307002 -0.0802175 -0.0061678 -0.0217799
5 0.0306760 49.6503497 -0.3042730 -0.0135749 -0.2317505 -0.4239136 -0.0119716
6 0.0076998 49.6503497 -0.2301627 -0.0089640 -0.6037556 -0.5123711 0.0300103
7 -0.0007001 51.0489510 0.0017765 0.0659159 0.2639759 0.2238670 -0.0329966
8 -0.0328826 48.9510490 -0.1412944 0.0072072 -0.1163754 -0.1919676 -0.0002535
9 0.0364634 51.0489510 0.2373550 0.0600334 0.2371183 0.1996717 0.0831763
10 -0.0137848 49.6503497 0.2392582 0.0810245 0.3431169 0.2982470 -0.0215844
11 -0.0421764 51.0489510 0.0214481 0.0072235 0.1465971 0.1242875 0.0731463
12 0.0349226 49.6503497 0.2633018 0.0985296 0.1596132 0.3021270 0.0132805
13 -0.0175863 51.7482517 -0.2033033 -0.0762699 -0.4985872 -0.4210598 -0.0343793
14 0.0680663 51.0489510 0.2330590 0.0433818 0.2846974 0.2421151 0.0429616
15 0.0170797 50.3496503 -0.1231796 -0.0206357 -0.1749007 -0.2819331 0.0083966
16 -0.0246237 51.0489510 0.1192630 -0.0405345 0.0514772 -0.0666220 -0.0650067
17 -0.0271643 50.3496503 0.1432673 0.0205619 0.3621082 0.2938699 0.0706098
18 -0.0695626 49.6503497 -0.1289458 -0.0484501 0.0462530 -0.0351908 -0.0616829
19 -0.0326045 50.3496503 -0.2402428 -0.0112128 -0.4775687 -0.3980317 0.0616047
20 0.0040791 49.6503497 0.2084395 -0.0200335 0.2321893 0.2000745 -0.0790984
21 0.0387405 50.3496503 -0.1100276 -0.0600219 -0.1697463 -0.2281859 0.0266224
22 0.0139951 51.7482517 0.0168803 -0.0160048 0.0160236 0.0291722 0.0308193
23 0.0721184 50.3496503 -0.0680084 -0.0795141 -0.0630873 -0.2256737 0.0121539
24 -0.0220853 48.9510490 -0.1138198 -0.0169638 -0.1697976 -0.0500371 -0.0083710
25 0.0184399 50.3496503 0.1123425 0.0315864 0.1154291 0.0382224 0.0513223
26 0.0056028 51.7482517 0.0573547 -0.0173024 0.0385495 -0.0054262 0.0063940
27 0.0278021 50.3496503 0.0202704 0.0358097 -0.0069939 0.0878323 0.0314295
28 -0.0277523 51.0489510 -0.0163765 0.0109596 -0.0348416 -0.2192944 -0.0332747
29 0.0772241 51.7482517 -0.0102876 -0.0354559 -0.0555048 -0.1105637 0.0245708
30 -0.0427476 48.9510490 0.0956801 0.0282884 0.0787773 -0.0470216 -0.0538744
31 0.0300540 49.6503497 0.0669707 0.0248668 -0.1018263 -0.0505572 0.0170122
32 -0.0262187 51.0489510 -0.0893206 -0.0154487 -0.2334698 -0.3072779 -0.1309534
33 0.0029352 48.9510490 -0.2141697 -0.0519597 -0.4018371 -0.2635471 0.0305910
34 -0.0040322 49.6503497 0.0077188 0.0732682 0.0810993 0.0588026 0.0089532
35 -0.0050767 50.3496503 0.1967570 0.0316217 0.3057994 0.2186421 0.0522835
36 0.0022157 51.0489510 -0.1643868 -0.0098194 -0.0197371 0.0881988 -0.0125540
37 0.0286760 49.6503497 0.0465317 -0.0053872 -0.2095227 -0.0340328 0.0073675
38 -0.0057879 49.6503497 -0.0553134 -0.0285387 -0.0553856 0.0534979 0.0329996
39 -0.0445750 48.9510490 0.0182815 0.0401807 -0.0101515 0.0041055 0.0483364
40 -0.0632227 49.6503497 0.0304192 0.0450024 0.1469064 0.0659016 0.0545637
41 -0.0606880 50.3496503 0.1720926 0.0344029 0.5299034 0.2987267 -0.0169329
42 0.0585991 49.6503497 -0.0664093 0.0018716 -0.2173759 -0.0963011 0.0156838
43 -0.0104348 50.3496503 0.1382863 0.0253108 0.1182593 0.1209330 -0.0332996
44 0.0282431 49.6503497 -0.0223065 0.0551638 0.2382808 -0.0458974 -0.0586080
45 -0.0164040 50.3496503 -0.1028772 -0.0334179 0.0072304 -0.1028934 0.0597200
46 -0.0005009 50.3496503 -0.0207319 -0.0733911 0.0041778 -0.0489299 -0.0405608
47 -0.0527429 49.6503497 0.0840693 0.0081814 0.2107427 0.1564093 -0.0168607
48 0.0434808 51.0489510 -0.2132716 -0.0398632 -0.4145591 -0.3302805 0.0780111
49 -0.0329983 48.9510490 -0.0657473 0.0047887 -0.1298471 -0.1154081 0.0182136
50 -0.0119107 48.2517483 -0.0051607 0.0578900 -0.0933301 0.1509412 -0.0446333
51 0.0276715 50.3496503 -0.0366231 -0.0267454 -0.0184384 -0.0222805 0.0757701
52 0.0302598 49.6503497 0.2275241 -0.0337844 0.1007482 0.0911318 -0.0670712
53 -0.0299518 50.3496503 -0.3068815 -0.0800157 -0.3919085 -0.4496562 0.0089760
54 0.0279870 48.2517483 0.2072763 0.0346186 0.2560466 0.1236010 -0.0114305
55 -0.0501032 49.6503497 -0.0515149 0.0082189 0.2950477 0.0710068 -0.0351795
56 0.0099679 49.6503497 -0.0039674 -0.0053679 0.3521273 0.0709301 -0.0115226
57 0.0416259 51.0489510 0.0540418 0.0109088 0.0694714 0.1294294 -0.0149318
58 0.0106735 49.6503497 -0.0647044 0.0392707 0.2791001 0.1495365 -0.0173224
59 -0.0712765 51.0489510 -0.0134212 0.0280382 0.3805197 0.1430707 -0.0228510
60 0.0008801 49.6503497 0.1687274 0.0875292 0.3140079 0.2365898 0.0536366
61 0.0108600 50.3496503 0.0019080 -0.0158006 -0.1017833 0.0395311 0.0428903
62 0.0270670 48.9510490 -0.0057655 -0.0354663 0.0269305 -0.0669911 -0.0378581
63 -0.0381892 49.6503497 0.0415110 0.0211306 0.0592591 0.1797969 0.1027856
64 -0.0249890 51.0489510 0.0275990 0.0222363 0.1119116 0.1511324 0.0014625
65 -0.0068777 51.0489510 0.2476166 0.0683373 0.0973573 0.1885296 0.0476781
66 0.0379012 49.6503497 0.0565847 0.0244918 0.1626190 0.1763056 -0.0868452
67 0.0173310 49.6503497 0.3376894 0.0756945 0.2600122 0.4558199 -0.0522240
68 0.0456769 48.9510490 0.1333885 0.0340970 -0.0362962 0.2303055 -0.0760181
69 0.0538521 50.3496503 -0.3330804 -0.1214290 -0.5120373 -0.5036450 0.0745557
70 -0.0170402 49.6503497 0.1535798 0.0240477 -0.0686167 0.0574365 0.1034053
71 -0.0012659 51.0489510 0.0038802 -0.0051540 0.1313537 0.1062417 0.0140585
72 0.0477856 51.0489510 -0.1638652 -0.0151112 -0.2790908 -0.3172387 0.0003411
73 -0.0082394 50.3496503 -0.0781367 0.0127128 0.0263283 0.0468445 -0.0922162
74 0.0058648 49.6503497 -0.1131916 -0.0459826 0.0495789 -0.1011816 -0.0855797
75 0.0556816 51.0489510 -0.1187451 0.0304682 -0.0503812 0.1331247 -0.0907194
76 -0.0047805 50.3496503 -0.0757665 -0.0379943 0.0407823 0.0777678 0.0134389
77 0.0377521 49.6503497 -0.0130543 -0.0065934 -0.1450125 -0.1751378 -0.0324479
78 0.0093134 50.3496503 0.0827334 0.0480357 0.1094464 0.2221928 -0.0489699
79 -0.0231058 51.0489510 -0.2026803 -0.0402449 -0.0930186 -0.1342873 -0.0498400
80 0.0520312 51.0489510 0.0738752 -0.0689674 0.1083288 0.1977994 0.0721448
81 0.0638089 50.3496503 -0.0753986 -0.0363161 -0.1214307 -0.1728873 -0.0361720
82 0.0477097 50.3496503 0.0004270 -0.0510660 -0.0927688 -0.1213412 -0.0110301
83 -0.0198683 51.0489510 -0.0940610 -0.0557526 -0.1725049 -0.1756481 -0.0560687
84 0.0460430 49.6503497 -0.0672424 0.0088508 -0.2901462 -0.1332119 0.0253462
85 0.0463971 48.9510490 0.1121394 0.0923635 0.1120698 0.1223468 -0.0147491
86 0.0212905 50.3496503 0.0536015 0.0357302 0.1009182 0.1039211 0.0230879
87 0.0030639 51.0489510 0.2878437 0.0067152 0.2814877 0.2819412 -0.0043089
88 -0.0962377 48.9510490 -0.1995653 0.0174807 -0.1228549 -0.2054575 -0.0357105
89 -0.0398427 49.6503497 0.0108972 -0.0097456 0.2592692 0.1274353 0.1144844
90 0.0101946 50.3496503 0.0298296 -0.0062329 0.0612387 0.1278561 -0.0090848
91 0.0126044 50.3496503 0.0906790 0.0323966 0.1666013 -0.0700214 -0.0328630
92 0.0126169 51.0489510 -0.0425784 -0.0080492 0.0245172 0.0884510 -0.0341626
93 0.0292087 51.7482517 0.1891897 0.0581202 0.3042278 0.2410303 -0.0267234
94 0.0882712 51.7482517 0.1137054 0.0156262 -0.0707760 -0.0299347 0.0288066
95 0.0323217 48.9510490 -0.1307450 -0.0784430 0.0886153 -0.2146331 -0.0165195
96 -0.0428544 48.9510490 -0.0644805 -0.0827546 -0.1462930 -0.0462631 -0.0241089
97 0.0108578 51.0489510 0.0986288 -0.0320494 0.0902504 0.1283501 -0.0174265
98 0.0717954 48.9510490 0.0024552 0.0342618 -0.1567106 -0.1204403 -0.0011152
99 0.0231413 49.6503497 -0.0163531 -0.0307117 -0.1455441 -0.2660090 -0.0047719
100 -0.0441002 51.7482517 -0.0311417 -0.0081624 0.0258386 -0.0283814 -0.0835236
101 0.0192683 51.0489510 0.0059730 0.0438440 0.0682458 0.0158630 -0.0222715
102 0.0453619 49.6503497 -0.0370412 -0.0096449 -0.0319638 -0.0111870 0.0226351
103 0.0462161 50.3496503 0.0566214 0.0258094 -0.0545514 0.1698568 0.0013445
104 0.0503500 49.6503497 -0.0891966 0.0053957 -0.1075785 0.0327886 -0.0065208
105 0.0501937 50.3496503 -0.0909000 -0.0146066 -0.0471901 0.0557977 -0.0430888
106 -0.0486069 48.9510490 0.1835286 0.0038412 0.1016418 0.1515246 -0.0548839
107 0.0335925 49.6503497 0.1127865 0.0367111 0.1950984 0.0908352 -0.0038647
108 -0.0065324 51.0489510 -0.2448982 -0.0761500 -0.1624887 -0.2848229 0.0028351
109 -0.0763139 49.6503497 -0.0490627 0.0925592 0.2605253 0.0988883 -0.0302546
110 0.0198689 50.3496503 -0.1096032 -0.0463152 -0.1761631 -0.0871223 -0.0261518
111 0.0581714 49.6503497 -0.0339541 -0.0240392 -0.3533206 -0.1236865 -0.0038378
112 0.0321867 51.7482517 0.0063276 -0.0036140 -0.1382598 -0.0828086 -0.0657842
113 -0.0801278 50.3496503 -0.0982118 0.0159484 0.0762293 -0.0433818 0.0002243
114 0.0124974 50.3496503 0.0216181 0.0308335 0.1263519 -0.1019557 -0.0650990
115 -0.0125963 49.6503497 -0.2268714 -0.0931480 -0.2720058 -0.3912640 -0.0854991
116 -0.0080089 50.3496503 -0.1807113 -0.0481642 -0.2684590 -0.3766933 -0.0349930
117 0.0078597 49.6503497 0.1864271 0.0260003 0.3145311 0.2415621 -0.0196566
118 0.0168966 51.7482517 0.2273771 0.0699186 0.0959246 0.1873371 0.0280552
119 0.0445998 51.0489510 0.0099394 -0.0035286 -0.0014058 -0.0914242 -0.0274491
120 0.0380629 50.3496503 -0.0565312 0.0011350 0.0350016 0.0782904 0.0748425
121 0.0046261 49.6503497 -0.0378992 -0.0299599 0.0800775 -0.0198351 -0.0282410
122 -0.0059802 49.6503497 0.0669317 0.0017027 0.1333746 0.1091376 -0.0229323
123 0.0605771 50.3496503 -0.1353804 0.0060258 -0.0356057 -0.0957209 -0.0172676
124 -0.0379869 47.5524476 0.0204189 -0.0460765 -0.2489850 -0.1157175 -0.0096181
125 -0.0328493 49.6503497 0.1882645 0.0102041 0.0951126 -0.0022791 -0.0351740
126 -0.0228544 48.9510490 -0.1899301 -0.0628807 -0.3266000 -0.4191265 0.0261283
127 0.0043557 48.9510490 0.0033374 0.0112474 0.0234131 0.0270603 0.0599947
128 0.0091976 51.0489510 -0.3744377 -0.0410743 -0.4670902 -0.4868182 0.0237809
129 -0.0123978 51.0489510 -0.0936058 -0.0238944 -0.0473929 -0.1170801 0.0079659
130 -0.0050654 50.3496503 0.0304767 0.0021601 -0.1227383 -0.0745975 -0.0364031
131 0.0053425 48.9510490 0.1806850 0.0837882 0.1746100 0.2917144 -0.0152763
132 -0.0611865 49.6503497 0.0706878 -0.0113068 -0.1666911 -0.0647803 0.0870884
133 -0.0262336 50.3496503 -0.0993583 -0.1146147 0.0826430 -0.0625414 -0.0427776
134 0.1012272 49.6503497 -0.0090015 0.0033099 -0.1302017 0.1470924 0.0233441
135 -0.0172081 49.6503497 0.0547235 -0.0103240 -0.0137069 0.2066778 0.0378835
136 0.0759136 49.6503497 0.0072900 -0.0221854 0.0671535 0.0684427 0.0382398
137 0.0882244 50.3496503 -0.0500844 -0.0032917 -0.0761387 -0.1597801 -0.0065150
138 0.0274187 51.0489510 0.1818627 0.0645485 0.2891025 0.6466536 -0.0493098
139 0.0311971 48.9510490 -0.3103110 -0.0664108 0.0362394 -0.4076143 0.0037631
140 0.0760782 49.6503497 -0.0846061 -0.0203298 -0.2119883 -0.1161837 0.0141562
141 -0.0071656 48.9510490 0.0767348 -0.0268520 0.1932041 0.1153156 0.0039174
142 0.0619644 48.9510490 0.1450149 0.0054406 0.2380120 -0.0636585 0.0657335
143 0.0769846 49.6503497 0.0393858 -0.0042804 0.0794705 0.0521236 0.0347140
144 0.0825787 49.6503497 0.0347426 -0.0159674 -0.0929563 0.0908357 -0.0038036
145 0.0199203 49.6503497 0.0714007 0.0324159 0.2685162 0.1491483 -0.0062794
146 0.0389221 49.6503497 0.0914539 0.0056556 0.3563680 0.3081743 -0.0296901
147 -0.0269210 51.0489510 -0.2067706 -0.0604199 -0.2970730 -0.2965687 -0.0104882
148 -0.0058875 48.9510490 0.1487718 0.0313284 -0.0529879 0.1529585 0.0539623
149 -0.0383958 49.6503497 -0.0805028 0.0567940 0.0475930 -0.2484151 0.0058155
150 0.0112195 48.9510490 -0.0821034 -0.0275748 -0.0335852 0.1559365 0.0705340
151 0.0121381 49.6503497 -0.1512549 -0.0216935 0.1418013 0.0072085 -0.0246567
152 -0.0510387 50.3496503 -0.0106737 0.0051455 -0.2910484 -0.0823102 -0.0008232
153 -0.0055062 48.9510490 0.1136943 0.0014985 0.0310969 -0.0095705 0.0035320
154 -0.0044715 49.6503497 0.0345013 -0.0362671 -0.0511854 0.0510686 0.0012487
155 0.0735132 49.6503497 -0.0898938 -0.0665496 -0.0934875 -0.0664128 0.0823519
156 0.0330005 49.6503497 -0.1079072 -0.1193213 -0.2450421 -0.2621618 0.0275742
157 0.0139058 48.9510490 0.2525167 0.0391430 0.4683615 0.3283036 0.0427032
158 0.0350484 49.6503497 0.2915331 0.0202359 0.1565476 0.3460835 -0.0095864
159 0.0182559 48.9510490 -0.2281701 0.0027096 -0.2797572 -0.0239176 0.0543064
160 0.1002080 50.3496503 -0.0660692 0.0010217 -0.0758053 -0.0189244 0.0615229
161 0.0492146 50.3496503 0.2558522 0.0504390 -0.0163622 0.2366075 0.0043033
162 0.0658261 49.6503497 -0.0577048 0.0441106 0.1584919 -0.1284847 -0.0170319
163 -0.0251122 46.8531469 0.1211962 -0.0253327 -0.0992701 0.0193433 0.0413011
164 0.1039471 48.9510490 -0.1723135 -0.0378283 -0.2295655 -0.0755502 -0.0498088
165 0.0246677 49.6503497 -0.1856537 -0.1326069 -0.1735344 -0.2592271 0.0036261
166 0.0190339 51.7482517 0.1593772 0.0398796 0.1816226 0.2190969 0.1220865
167 0.0064544 50.3496503 -0.2579707 -0.0850283 -0.1555485 -0.3607017 0.0187113
168 0.0381384 50.3496503 -0.0015319 -0.0403140 0.0242451 0.0536896 -0.0152401
169 -0.0385484 48.2517483 -0.0126541 -0.0229930 0.1260798 0.0475659 0.0810275
170 0.0208841 49.6503497 0.1450806 -0.0490723 0.0149369 0.0900664 -0.0151588
171 0.0574408 51.7482517 -0.0621560 -0.0904637 -0.0360980 -0.0705443 -0.0533511
172 -0.0077235 48.2517483 0.0242694 0.0165658 -0.2443979 0.0002992 0.0205423
173 0.0626387 51.0489510 0.0760750 0.0014264 0.1515049 0.0565277 -0.0430886
174 -0.0331661 49.6503497 -0.0589181 -0.0145933 0.1230829 0.0906356 -0.0575315
175 -0.0008436 49.6503497 0.0179191 0.0501186 0.0003826 0.2136782 -0.0534451
176 -0.0190303 49.6503497 -0.0277612 -0.0381736 -0.2119783 -0.0941117 0.0805148
177 0.0061442 50.3496503 -0.1164057 0.0410524 -0.1917376 0.0280339 0.0618787
178 -0.0387805 49.6503497 0.0501293 0.0534452 0.0993336 0.0924216 -0.0171375
179 -0.0191102 51.0489510 0.0595897 0.0001051 0.0498614 0.0849403 -0.0045929
180 0.0674287 50.3496503 -0.0499314 0.0537232 -0.1415544 0.1034685 -0.0474303
181 -0.0021193 48.9510490 0.0851319 0.0543477 0.0321124 0.0566298 -0.0288644
182 -0.0156890 51.0489510 -0.2051281 -0.0054629 -0.1843983 -0.1564535 -0.0562913
183 0.0073315 50.3496503 0.0338356 -0.0019251 -0.1529433 0.0753117 -0.0147532
184 0.0075293 51.0489510 0.0714259 -0.0006612 0.2464392 0.0987502 -0.0065755
185 0.0422140 49.6503497 0.0778144 -0.0024957 -0.0510469 0.1865006 -0.0019380
186 -0.0542039 49.6503497 0.0183279 -0.0461196 -0.1010723 -0.2073500 -0.0015901
187 -0.0261024 51.0489510 0.0106221 0.0105713 -0.0398204 0.1095941 -0.0063971
188 0.0288563 48.9510490 -0.0438800 -0.0501598 -0.3808884 -0.2403440 -0.0217521
189 0.0315438 48.9510490 -0.0497777 -0.0514774 -0.0303715 -0.1584227 -0.0966912
190 0.0186409 50.3496503 -0.0137130 0.0324341 -0.0027472 0.0124818 -0.0414865
191 0.0122353 49.6503497 0.0950144 0.0323383 -0.0682963 -0.0744110 0.0021071
192 0.0369654 51.0489510 0.0951447 -0.0039945 0.0895465 0.0768805 0.0103365
193 -0.0107266 50.3496503 -0.0768127 -0.0076924 0.0706787 -0.1010153 -0.0339057
194 -0.0184668 49.6503497 -0.1152566 0.0040272 0.0689185 -0.1270687 -0.0148328
195 0.0561978 49.6503497 0.1234810 0.0496277 0.2516737 0.3057803 0.0646484
196 0.0757046 49.6503497 0.1671487 0.0346532 0.2102578 0.3072274 0.0149678
197 0.0711018 48.9510490 -0.0770333 -0.0439198 -0.0218626 -0.1125177 -0.0317018
198 0.0222056 51.0489510 -0.0147232 -0.0132901 0.0095608 -0.0632043 -0.0063916
199 0.0212598 49.6503497 -0.0100266 -0.0541769 -0.2351680 -0.2479690 -0.0508992
200 0.0001648 49.6503497 -0.0144507 0.0715796 -0.0569773 -0.0302172 0.0070780
201 -0.1116679 48.2517483 0.1465286 0.0714749 0.2586370 0.2024507 -0.0544989
202 -0.0241440 49.6503497 0.1540907 0.0900917 0.2172949 0.3919009 -0.0040798
203 -0.0041161 48.9510490 0.0128683 0.0427373 0.3460540 0.3637374 0.0455848
204 0.0561059 48.9510490 0.1779791 0.0851155 0.2167978 0.2430860 0.0001894
205 -0.0370836 49.6503497 0.0692473 0.0241706 0.1504550 0.1579488 -0.0099888
206 0.0514350 50.3496503 0.1113018 -0.0098684 0.1054953 0.0748884 -0.0436819
207 0.0492786 48.9510490 -0.1334260 -0.0864399 -0.2929816 -0.2286102 0.1347361
208 0.0468173 49.6503497 0.2478866 0.0171057 0.4855819 0.3635467 0.0431896
209 0.0661801 51.0489510 -0.0399969 0.0427737 0.0223000 -0.1300077 0.0482591
210 0.0218844 49.6503497 0.0682207 -0.0179314 -0.0158354 0.0079757 0.0730309
211 0.0122196 50.3496503 -0.0127796 0.0554994 -0.1046744 -0.0544775 0.0242832
212 0.0067682 50.3496503 -0.1969854 -0.0464158 -0.1243816 -0.2569809 -0.0198643
213 -0.0043719 51.7482517 -0.0524011 0.0147102 -0.0997446 -0.0109611 0.1164589
214 0.0350691 51.0489510 -0.1707018 -0.0126370 0.0794902 -0.0098415 -0.0321707
215 -0.0567970 49.6503497 -0.0762339 -0.0318991 -0.1600045 -0.0901080 0.0301085
216 -0.0441430 51.0489510 0.2306773 -0.0369354 0.1913229 0.2934004 -0.0195712
217 -0.0450143 49.6503497 -0.0032951 -0.0438737 -0.0861720 0.0168931 -0.0420191
218 -0.0038347 49.6503497 -0.0347211 0.0063796 -0.0111462 -0.1001777 -0.0177358
219 0.0525686 48.9510490 -0.0577820 -0.0354184 0.0573957 -0.2323933 -0.0282616
220 0.0753211 49.6503497 -0.1460348 -0.0119071 -0.0806107 -0.1784068 0.0514309
221 -0.0395373 51.7482517 0.0417181 0.0127310 -0.0903306 -0.0056979 0.0079186
222 -0.0288314 51.7482517 -0.1243342 -0.0636689 0.1606958 0.1884169 -0.0497815
223 0.0361290 51.0489510 -0.0689135 -0.0017814 0.1420326 0.0434551 -0.0537219
224 0.0218731 50.3496503 0.1703083 0.0671663 0.3673562 0.3278974 0.0218044
225 0.0059693 49.6503497 -0.0292270 0.0044519 -0.0520906 -0.0772573 0.0323913
226 0.0464169 51.0489510 -0.0973638 -0.0123252 -0.3789533 -0.0639362 0.0538787
227 0.0072978 50.3496503 -0.2843538 -0.0031833 -0.2558075 -0.3562939 -0.0645328
228 0.0123837 51.0489510 0.1551020 0.0444232 0.1120122 0.0082996 0.0202306
229 -0.0279124 48.9510490 0.1057669 -0.0180907 0.0839763 0.1899919 0.0269306
230 -0.0495871 49.6503497 0.0321831 0.0097715 0.0290965 0.1458232 0.0320298
231 0.0352676 49.6503497 -0.0513671 -0.0235328 -0.1058498 0.0029685 -0.0437966
232 0.0449488 49.6503497 -0.1225410 -0.0170262 0.0074193 0.0686269 -0.0142035
233 -0.0330430 51.0489510 0.1811190 0.0300223 0.1079475 0.1948535 0.1248385
234 -0.0401030 48.2517483 -0.0798624 0.0052001 0.0452283 -0.0316863 -0.0244082
235 0.0623813 48.9510490 -0.1855349 -0.0801412 -0.6461847 -0.4320519 -0.0212917
236 -0.0301786 48.9510490 0.0697311 0.0076052 0.0812834 0.2587008 -0.0014755
237 -0.0176073 50.3496503 0.0505908 0.0354050 0.1726152 -0.0511204 -0.0167293
238 0.0759419 51.0489510 0.1686398 0.0633975 0.0585396 0.3670413 0.0992767
239 0.0646421 48.9510490 0.0092261 -0.0267569 -0.2616625 -0.2596674 0.1425809
240 0.0450251 50.3496503 0.0840559 0.0172620 0.1971445 0.1672102 -0.0017510
241 0.0714059 48.9510490 -0.0025945 0.0324129 0.0573430 -0.0912193 -0.0102277
242 0.0483696 51.7482517 0.0160457 -0.0432704 0.1225809 0.1041676 -0.0094971
243 0.0069606 51.0489510 0.0088474 0.0192338 -0.0028122 0.1274234 0.0063489
244 0.0125997 51.0489510 0.1082492 0.0336299 -0.0152773 0.0610149 -0.0363060
245 0.0492862 51.0489510 -0.2188196 -0.0627771 -0.1861759 -0.1501940 -0.0522032
246 0.0402759 49.6503497 0.1662424 -0.0231244 0.1649098 0.1257406 -0.0362887
247 0.0062307 50.3496503 -0.2428588 0.0184954 -0.0754682 -0.1377016 -0.0179885
248 0.0063315 50.3496503 0.1222150 0.0272968 0.0969010 0.0849226 -0.0984651
249 0.0051342 49.6503497 0.0140946 0.0527635 -0.1326680 0.0723636 -0.0115229
250 -0.0827880 51.0489510 -0.0289983 0.0171202 0.0457529 -0.0199584 0.0405585
251 0.0290590 51.0489510 0.1692026 0.0104034 0.0889729 0.2033804 0.0550248
252 0.0492885 48.9510490 -0.1150368 -0.0217414 -0.3370161 -0.1251739 0.0065559
253 -0.0379341 48.9510490 -0.1050748 0.0731234 -0.1789721 -0.1004122 0.0298078
254 0.0423318 49.6503497 -0.1366323 -0.0289088 0.2149619 -0.0566632 0.0389038
255 -0.0153526 49.6503497 -0.1024592 -0.0222478 0.0958811 -0.0570161 0.0471191
256 -0.0748158 50.3496503 0.3256286 0.0426203 0.2053719 0.0961032 0.0613955
257 0.0519388 51.0489510 0.0523867 -0.0716955 0.0081533 0.0389525 0.0703885
258 -0.0305645 49.6503497 -0.2690785 -0.0161066 -0.1343892 -0.1222096 -0.1104934
259 0.0170094 49.6503497 0.1060706 -0.0014628 -0.0766778 0.0123387 -0.0344299
260 -0.0318766 50.3496503 0.0173656 0.0217692 0.1741162 0.1823656 -0.0054658
261 0.0213513 50.3496503 -0.0122832 0.0340116 0.0217475 0.0261991 0.0071005
262 0.0037395 49.6503497 0.1223145 0.0489390 0.0001825 0.1873194 0.0564479
263 0.0949250 50.3496503 -0.1846357 -0.0381554 -0.3256191 -0.3307434 -0.0488788
264 -0.0065252 50.3496503 0.0971114 0.0327437 0.2653711 0.1301604 0.1159051
265 -0.0556605 50.3496503 0.2551056 0.0755582 0.3753423 0.3907076 -0.0125278
266 0.0805103 50.3496503 0.1823015 0.0860812 0.1334447 0.2918908 0.0027458
267 0.0934876 49.6503497 0.2136043 0.0028198 0.4131821 0.4199081 0.0234191
268 0.0159166 50.3496503 0.0938883 0.0011138 0.2101089 0.0923321 -0.0280156
269 -0.0493372 49.6503497 0.1165393 0.0940877 0.3253206 0.2489935 -0.0797927
270 0.0226046 49.6503497 0.0120434 0.0263159 -0.0107114 0.0557359 -0.0373296
271 0.0209811 48.9510490 -0.0028536 0.0359381 0.0095508 -0.0180062 -0.0284361
272 -0.0660482 50.3496503 0.0494952 -0.0391641 -0.0663219 -0.0415529 -0.0606953
273 0.0237902 48.9510490 -0.0199589 -0.0068418 0.1277104 -0.0700426 0.0041650
274 0.0592674 51.0489510 0.2678982 0.0363131 0.2805655 0.3745327 -0.0293169
275 -0.0339504 48.2517483 -0.1507759 -0.0172141 -0.4591765 -0.3146606 -0.0597350
276 -0.0356306 49.6503497 0.0322789 0.0333010 -0.1002904 0.1500733 -0.1119537
277 -0.0349933 51.0489510 -0.0921879 -0.0337105 -0.1877757 -0.2488643 -0.0824389
278 0.0125792 52.4475524 -0.0728913 0.0114545 -0.0659383 0.0648635 -0.0112296
279 -0.0500756 50.3496503 -0.2078637 -0.0932572 -0.3300566 -0.2171756 0.0747920
280 0.0557482 49.6503497 0.1179353 0.0126378 0.1498446 0.0414194 -0.0219190
281 0.0305505 48.9510490 0.0075595 0.0640227 0.0873983 -0.0444837 0.0392236
282 -0.0084042 51.0489510 -0.0046524 -0.0429081 -0.0580748 -0.0433243 0.0727247
283 -0.0419591 50.3496503 0.1081731 0.0643287 0.2918243 0.2089996 0.0450244
284 -0.0313473 49.6503497 -0.1429825 -0.0477019 -0.0202569 -0.0934278 0.0284259
285 0.0490465 49.6503497 0.0023138 -0.0066807 -0.2201289 -0.0537201 0.0139236
286 0.1061557 49.6503497 -0.0798386 0.0019232 0.1646027 0.0838628 -0.0709257
287 0.0296887 50.3496503 -0.0242092 0.0028035 -0.0001999 0.0510169 0.0532457
288 0.0650509 51.0489510 0.1803661 -0.0175460 0.1426456 0.2995008 0.0055969
289 -0.0104878 51.7482517 0.2757915 0.0272095 0.3964625 0.2261868 -0.0961068
290 -0.0039196 48.9510490 -0.1332403 -0.0191993 -0.2674495 -0.0010539 0.0953566
291 0.1131243 50.3496503 -0.1036395 -0.0383529 -0.1431208 -0.0753895 0.0994713
292 -0.0133708 49.6503497 -0.0547342 0.0209580 0.3846007 0.1480439 -0.0212937
293 0.0609022 49.6503497 0.1927829 0.0816575 0.3253837 0.2662445 0.0205139
294 -0.0352096 50.3496503 0.0735299 0.0706771 0.2897422 0.2600924 0.0668740
295 0.0292277 50.3496503 0.1529249 0.0000954 0.1672707 0.2329833 -0.0300177
296 -0.0547022 48.9510490 -0.2666244 -0.0425435 -0.3420045 -0.2080547 0.0085992
297 -0.0083755 49.6503497 -0.3485796 -0.0659456 -0.4800183 -0.4678688 -0.0099606
298 -0.0598497 51.0489510 0.0285609 0.0258573 0.1415325 0.0200527 -0.0853647
299 0.0369253 49.6503497 -0.0328246 -0.0693787 -0.2583236 -0.0249551 0.0761585
300 -0.0472588 50.3496503 0.0205893 -0.0024890 -0.0974316 -0.1399149 -0.0148796
301 0.0316054 51.0489510 0.2088787 -0.0132775 0.1766680 0.1944505 -0.0141166
302 0.0000326 50.3496503 -0.1768397 -0.0447444 -0.5025880 -0.3261677 0.0334178
303 -0.0337763 51.0489510 0.2766216 0.0116751 -0.0172031 0.2035092 -0.0117275
304 0.0488950 49.6503497 -0.0588101 -0.0258900 -0.1008618 -0.1224053 -0.0149895
305 0.0628813 51.0489510 -0.1306711 0.0130636 -0.0880131 -0.1477081 0.1041985
306 -0.0067440 49.6503497 0.0794967 0.0136410 0.2978605 0.2291352 -0.0319216
307 0.0999239 50.3496503 -0.2446357 -0.0844346 -0.3699024 -0.3502453 0.0064491
308 -0.0423778 51.0489510 -0.0345006 0.0365233 0.1574680 0.1187908 -0.0135913
309 0.0059511 48.9510490 0.1238067 0.0555915 0.1906364 0.2152528 0.0080261
310 -0.0073494 48.9510490 0.0218921 -0.0118956 0.3116975 0.3086701 0.0125276
311 0.0885366 48.9510490 -0.0429248 0.0102817 -0.1256417 -0.2259115 0.0335651
312 -0.0493465 49.6503497 -0.1475087 -0.0015645 -0.1856884 -0.0907841 0.0012262
313 -0.0015116 48.9510490 0.1807366 0.0269853 0.2954298 0.3726507 0.0749778
314 0.0612970 49.6503497 -0.2383586 -0.0099776 -0.1858106 -0.1656195 -0.0938131
315 0.0300857 50.3496503 0.3237151 0.0278826 0.4595408 0.3468281 -0.0334037
316 -0.0444651 50.3496503 0.0973263 -0.0141184 -0.1764449 -0.0196725 -0.0327156
317 0.0007387 51.0489510 0.0573562 0.0259954 0.4024237 0.3238719 -0.0709252
318 0.0048843 51.0489510 -0.0524854 -0.0189576 0.1012026 -0.0780830 0.0149619
319 -0.0198773 48.2517483 0.1160047 0.0662496 0.0449217 0.1172682 -0.0118110
320 -0.0567951 48.2517483 -0.1598432 -0.0281418 -0.2725252 -0.1879842 0.0255173
321 0.0501532 50.3496503 0.2500715 0.0587351 0.5472960 0.3648128 -0.0185292
322 0.0058139 48.2517483 -0.2216814 -0.0445056 -0.2062930 -0.3734230 0.0488801
323 -0.0419209 49.6503497 0.1839347 -0.0047118 0.1106541 0.1401924 -0.0178149
324 -0.0487299 48.9510490 -0.0251241 -0.0260905 0.1269838 -0.0325202 0.1005899
325 0.0130395 50.3496503 -0.0319651 0.0634339 0.0142474 -0.0329024 -0.0871272
326 0.0062723 48.2517483 -0.0238792 -0.0352142 -0.3055061 -0.2732971 -0.0219769
327 0.0636589 50.3496503 -0.0123003 0.0509491 0.2125018 0.0394289 0.0525846
328 0.0307215 49.6503497 -0.1153082 0.0111226 -0.1966536 -0.2347684 -0.0411791
329 0.0308929 49.6503497 -0.0184820 -0.0281696 0.0631129 -0.0220288 0.0016051
330 -0.0899016 50.3496503 -0.0339121 -0.0418934 -0.0507837 -0.2932992 0.0790824
331 -0.0021576 50.3496503 -0.0689209 0.0009508 -0.2099857 -0.2825934 0.0181526
332 0.0977835 50.3496503 0.1598603 -0.0086102 0.0727029 0.1797056 0.0450012
333 0.0179558 51.0489510 -0.2017469 -0.0489650 -0.1982122 -0.2044985 -0.0146210
334 0.0208166 48.9510490 0.1032890 -0.0284514 0.2434389 -0.0151583 0.0151423
335 -0.0490848 48.9510490 0.0853542 -0.0040829 -0.0374424 -0.0998872 0.0660182
336 0.0669933 51.0489510 0.0293647 -0.0487905 -0.0648850 -0.2343821 0.1124599
337 -0.0148610 50.3496503 0.0012085 0.0349476 -0.0913583 -0.1263649 0.0925483
338 -0.0020638 50.3496503 0.0262253 0.0686651 -0.1053787 0.0383546 0.0423912
339 0.0254870 50.3496503 -0.3490975 -0.0833568 -0.6160087 -0.5656377 -0.0293294
340 -0.0604492 48.9510490 -0.0516222 -0.0717378 -0.0561664 -0.2259670 0.0084880
341 -0.0273532 51.0489510 0.0684435 0.0243526 0.2811009 0.0600997 -0.0740086
342 0.0499776 49.6503497 -0.1912544 0.0197592 -0.0662665 -0.2213119 -0.0614375
343 0.0584373 49.6503497 -0.0277946 -0.0029954 -0.0254729 0.0856864 -0.0611870
344 -0.0191072 48.2517483 -0.1090775 -0.0022406 0.0184759 0.0398374 -0.0710919
345 0.0135543 50.3496503 0.2151629 0.0311903 0.0587393 0.1046322 0.0446671
346 0.1463781 50.3496503 -0.0221969 -0.0160951 -0.1148135 -0.0177608 -0.0236617
347 -0.0163800 49.6503497 0.1741528 -0.0017027 -0.0689419 -0.0135355 0.0157907
348 0.0225439 50.3496503 -0.0702015 -0.0005874 -0.1081718 -0.3335466 0.0928685
349 0.0371997 50.3496503 0.0028907 -0.0111371 0.1237961 0.1437323 0.0385607
350 -0.0164081 48.9510490 0.0895537 -0.0067267 0.0985714 -0.0950764 -0.0111537
351 0.0064041 48.9510490 -0.0498464 0.0385293 0.1175423 0.0864540 0.0266057
352 0.0500481 52.4475524 0.0811477 0.0674455 0.0646927 0.2425040 -0.0006034
353 0.0206222 49.6503497 -0.0280998 0.0052873 0.1231749 0.0378561 0.0186909
354 0.0146998 50.3496503 -0.1400896 0.0200632 -0.0608062 0.0152953 0.0062321
355 0.1185653 48.9510490 -0.0400344 0.0010956 -0.0594592 -0.0748634 0.0016472
356 0.0585556 50.3496503 0.0310667 -0.0391786 0.0042895 -0.1620016 -0.0180692
357 0.0134664 50.3496503 -0.1393303 -0.0093160 -0.3180188 -0.2734359 -0.0299102
358 -0.0114288 50.3496503 -0.0577735 -0.0605168 0.0634211 0.0161951 -0.0304057
359 -0.0241964 49.6503497 0.0030107 -0.0458608 0.0162248 -0.1041587 -0.0302193
360 0.0094628 48.9510490 -0.2299173 -0.0681253 -0.3085836 -0.1979986 0.0065609
361 -0.0122196 51.0489510 -0.1420336 -0.0377266 -0.2835761 -0.1834781 0.0463257
362 0.0809876 48.9510490 0.2298323 0.1093144 0.5100417 0.4901259 0.0180172
363 0.0201876 48.9510490 -0.0824784 -0.0217856 -0.0490250 -0.1084270 -0.0117193
364 -0.0039598 48.9510490 0.0231530 0.0315144 0.0294243 0.2871441 -0.0319957
365 0.0244350 47.5524476 0.1863974 -0.0156989 0.0189470 0.1244462 0.0447140
366 -0.0525547 49.6503497 -0.1655942 -0.1499558 -0.2346750 -0.2690157 -0.0149251
367 0.0269700 51.7482517 -0.3682070 -0.0335858 -0.3792603 -0.3913380 -0.0241063
368 0.0198128 49.6503497 0.1109350 0.0085957 -0.0217757 0.0315567 -0.0457948
369 0.0219867 50.3496503 0.1110426 0.0895968 0.4463372 0.1759332 0.0426085
370 -0.0081220 50.3496503 0.0710194 -0.0007418 -0.0702971 0.0446673 -0.0626870
371 0.1040086 49.6503497 0.0970891 -0.0364475 -0.0616375 -0.0417606 -0.0574361
372 0.0411421 49.6503497 0.0050857 0.0087108 0.0127828 -0.0983421 0.0373431
373 -0.0530663 50.3496503 -0.0801586 -0.0135162 -0.1830569 -0.1778683 -0.0076559
374 0.0057123 52.4475524 0.3066012 0.0252685 0.5608404 0.5066797 -0.0677963
375 0.0094463 51.0489510 -0.1609511 -0.0414983 -0.2072498 -0.3236668 0.0021836
376 -0.0110988 50.3496503 0.0067486 0.0226967 -0.0669319 0.0055364 0.0341814
377 0.0007250 48.9510490 0.0398996 -0.0010314 -0.0105948 0.0428436 -0.0415482
378 -0.0392542 48.9510490 -0.0524412 -0.0417007 -0.1503202 -0.0729075 0.0326491
379 -0.0355908 51.0489510 -0.0018850 -0.0407350 -0.1798843 -0.1248108 -0.0422445
380 0.0092160 50.3496503 0.0252481 -0.0082898 0.0699050 0.0447735 -0.0038125
381 0.0111685 49.6503497 0.0075209 0.0043907 -0.1090955 -0.0745112 -0.0589355
382 0.0046634 48.2517483 0.0961015 0.0604218 0.0628549 0.1279994 -0.0317815
383 -0.0277350 50.3496503 0.1508272 0.0715028 0.1931841 0.2226222 0.0050784
384 0.0192831 50.3496503 -0.0545902 0.0411809 -0.1235020 -0.0357932 0.0457998
385 -0.0460767 48.9510490 -0.0231600 -0.0599462 -0.2965733 -0.2345909 0.0078271
386 0.0030935 48.9510490 -0.0877586 -0.0347720 -0.1714379 0.0016306 0.0968579
387 0.0002585 51.0489510 0.1888923 0.0519790 0.1971389 0.0945765 -0.0039085
388 -0.0008727 48.2517483 -0.0702026 0.0055271 -0.2554032 -0.1957435 0.0102357
389 0.0217669 49.6503497 -0.0211318 0.0496842 0.2012318 0.1500367 -0.0690458
390 -0.0244661 50.3496503 0.0895920 -0.0544053 0.3463562 -0.0271766 -0.0369362
391 -0.0555672 51.0489510 -0.2226994 -0.0383692 -0.3012747 -0.4460994 0.0332513
392 -0.0690332 50.3496503 0.0263745 -0.0516816 0.1349391 0.1849559 0.0748506
393 0.0260231 50.3496503 0.0356244 -0.0336481 -0.0599122 -0.1301909 -0.1011381
394 -0.0445141 48.9510490 0.1554154 0.0009115 0.0183556 -0.0339572 0.0524811
395 0.1189380 50.3496503 0.1095408 0.0482926 0.2102738 0.1239166 0.0427624
396 -0.0168729 48.9510490 -0.1309949 0.0079438 -0.2090471 -0.1919533 -0.0613231
397 0.0444559 49.6503497 -0.1335028 -0.0904013 -0.0248536 -0.1361619 0.0496067
398 0.0009858 50.3496503 -0.0196493 -0.0796474 -0.2372282 -0.2826797 -0.0392775
399 0.0410399 49.6503497 0.2046006 0.0739339 0.1833613 0.3188898 0.0292770
400 0.0173846 49.6503497 0.1343905 0.0115139 0.1680552 0.1726291 0.0680389
401 0.0878942 51.0489510 0.0454491 -0.0181549 0.0124724 0.1100543 -0.0699064
402 0.0212247 50.3496503 0.0338297 0.0302064 -0.1020602 -0.1659295 -0.0504164
403 0.0514257 48.9510490 -0.0731304 0.0295110 0.0967648 0.1171980 -0.0699342
404 0.0600878 49.6503497 -0.1492738 -0.0196834 -0.0188223 -0.1014270 -0.0098875
405 0.0691966 50.3496503 0.1444784 0.0509097 0.3902311 0.0635308 0.0529793
406 -0.0134135 50.3496503 -0.0520759 -0.0081461 0.1393194 0.0718651 -0.0330384
407 0.0646261 50.3496503 -0.0655554 0.0262813 0.0118880 0.0719468 -0.0138254
408 0.0180085 49.6503497 0.0610106 0.0344163 -0.1061053 -0.0288097 0.0015852
409 0.0136298 48.9510490 0.1031405 0.0287986 0.1291806 0.0029600 0.0390709
410 0.0157089 50.3496503 0.1633424 0.0283018 0.0487699 0.2854772 0.0299748
411 0.0238699 50.3496503 -0.1419352 -0.0220273 0.2112068 0.0633760 0.0215146
412 0.0101054 50.3496503 0.1582189 0.0729029 0.1049469 0.1814075 -0.0350308
413 0.0436970 48.9510490 -0.0935297 -0.0504705 -0.1523930 -0.2106144 0.0356971
414 -0.0204092 49.6503497 0.1304807 0.0963020 0.1900041 0.0348394 0.0572662
415 0.0049349 49.6503497 0.0671789 0.0153663 -0.0446967 0.2194493 0.0680840
416 0.0445780 49.6503497 -0.0757635 0.0270695 -0.0334211 -0.0598491 0.0378986
417 0.0042287 48.9510490 -0.1569216 -0.0138002 0.0382863 -0.0210148 -0.0186130
418 -0.0680796 51.7482517 0.0846822 0.0226870 0.2986743 0.3352997 -0.0384592
419 0.0058860 50.3496503 -0.2841317 -0.0275826 -0.1410102 -0.0958514 -0.0132869
420 0.0547216 49.6503497 -0.0268765 -0.0169724 -0.1535722 -0.0398014 0.0202603
421 -0.0885359 48.9510490 0.2813361 0.0137215 0.2620664 0.1973245 -0.0123377
422 0.0038539 48.9510490 0.1118453 -0.0275548 0.1363926 0.1270393 -0.0374196
423 0.0521058 49.6503497 0.1025000 0.0113873 0.2215286 0.0178046 0.0578896
424 0.1069099 49.6503497 -0.0408616 0.0034269 -0.0465861 -0.0278719 0.1036219
425 0.0052224 51.7482517 0.0344096 -0.0085018 -0.1203922 0.0282643 -0.0201214
426 -0.0602816 50.3496503 -0.1981983 -0.0756532 -0.6009588 -0.4408232 -0.0258700
427 0.0568817 48.9510490 -0.0659819 -0.0316640 -0.0027264 -0.0800118 -0.0037700
428 -0.0261325 48.9510490 0.0957024 -0.0192683 -0.0210592 0.0308560 0.1009337
429 0.0127981 48.9510490 -0.1103395 -0.0513115 -0.2854340 -0.1607677 0.0660088
430 0.0184801 49.6503497 0.2603335 0.0724915 0.4524821 0.5938760 0.0644556
431 0.0442153 48.2517483 -0.0122813 -0.0176745 0.1889839 0.1210474 -0.0046314
432 -0.0273249 48.2517483 -0.1385603 -0.0644534 -0.2429956 -0.2838321 -0.0691637
433 -0.0218309 48.9510490 0.0013373 -0.0386310 0.0606035 0.0637335 -0.0098624
434 0.0369624 48.9510490 -0.0893176 -0.0051819 -0.2017542 0.0588149 -0.0938262
435 0.0317313 49.6503497 0.0479745 0.0148186 0.0550014 0.2784039 -0.0875354
436 0.0069193 49.6503497 0.0144407 0.0347683 0.2080551 0.0554434 0.0672852
437 0.0042276 50.3496503 0.1194145 0.0375684 0.2745093 0.2288772 -0.0543755
438 -0.0327460 48.9510490 0.0156050 0.0484356 0.2369327 0.1048157 0.0893635
439 0.0143746 49.6503497 -0.1943761 -0.0232892 -0.0500998 -0.1771065 -0.1130614
440 0.0141961 50.3496503 0.0699264 0.0082304 0.1581526 0.0790567 -0.0635675
441 -0.0477102 50.3496503 -0.1123915 -0.0804998 -0.5006422 -0.2902910 0.0067240
442 0.1012866 51.0489510 -0.0758693 -0.0141310 -0.1311662 -0.0703574 0.0362386
443 -0.0563332 48.2517483 0.0346717 -0.0355661 -0.3261203 0.0107480 0.0086448
444 0.0246414 48.9510490 -0.0458686 0.0400099 -0.0544979 0.1558516 -0.0640772
445 0.0192126 49.6503497 -0.1921584 -0.0177357 -0.0946730 -0.1829429 0.0566432
446 -0.0371669 50.3496503 -0.0834273 -0.0121191 -0.0276846 -0.1107679 -0.0246848
447 0.0248018 51.7482517 0.0823555 -0.0336251 0.0193346 -0.0337558 -0.0184292
448 0.0806575 51.0489510 -0.0990579 0.0046353 -0.1010567 -0.0463277 0.0260568
449 -0.0414727 49.6503497 0.0982812 -0.0162053 -0.0574072 0.0721703 -0.0035290
450 0.0316320 50.3496503 0.0817796 -0.0354644 0.2513600 0.1193649 -0.0271136
451 0.0401432 49.6503497 -0.0772564 -0.0277523 -0.0286183 -0.0784105 0.0150233
452 0.0615415 50.3496503 -0.1791022 -0.0237121 -0.1842435 -0.3552835 0.0153862
453 -0.0159696 49.6503497 -0.1842982 -0.0827334 -0.1303283 -0.1259652 0.0201532
454 0.0311254 50.3496503 -0.0528604 0.0213397 -0.2507062 -0.2618568 0.0251539
455 -0.0071516 51.0489510 -0.1930068 -0.0767934 -0.3321105 -0.4118867 0.0600808
456 0.0420194 51.0489510 -0.0095662 0.0008406 -0.1334432 -0.2976958 -0.0405175
457 0.0164895 49.6503497 0.0788648 0.0722988 0.0571035 -0.0095879 -0.0314401
458 -0.0269171 48.9510490 0.1740384 0.0405133 -0.0184339 0.1687361 0.0435614
459 0.0818682 51.0489510 -0.0669833 0.0692722 -0.0023994 0.0318320 -0.1209223
460 -0.0142502 49.6503497 -0.0774372 -0.0238224 -0.0493866 -0.0333775 -0.0564890
461 0.0526461 51.0489510 0.0752200 -0.0220091 0.0024242 -0.1315783 -0.0222932
462 -0.0093753 49.6503497 -0.2438905 -0.0162763 -0.1029788 -0.1584407 -0.0258325
463 -0.0169172 51.0489510 0.2911674 0.0517652 0.4434301 0.2447074 0.0123147
464 0.1061176 49.6503497 -0.0612129 -0.0148647 0.1485485 0.1284249 -0.0003348
465 0.0133235 48.9510490 0.0699579 0.0000791 0.0790803 -0.1457936 -0.0519190
466 0.0533107 48.9510490 -0.1119151 0.0172947 0.0594028 -0.0620461 -0.0084837
467 0.0353582 48.9510490 0.1082161 -0.0504657 0.0012358 -0.1909700 -0.0124934
468 0.0848324 51.0489510 0.1082885 0.0716064 0.3160013 0.1487200 0.0308221
469 -0.0119408 51.0489510 -0.0122297 -0.0298641 -0.2091811 -0.1215256 -0.0127621
470 0.0432138 48.9510490 -0.1583570 -0.0182295 -0.0519176 -0.0347568 -0.0165858
471 -0.0287911 50.3496503 -0.0892883 0.0509970 -0.0083980 0.0885214 -0.0845962
472 0.0266697 50.3496503 -0.0971154 -0.0270313 0.1490586 -0.0110535 -0.0063812
473 -0.0524163 49.6503497 0.0835060 -0.0050994 0.2086740 0.2207147 0.0115855
474 0.0340925 49.6503497 -0.0478512 -0.0340469 -0.1740531 -0.1600258 0.0543304
475 0.0559072 51.0489510 0.0020750 -0.0303119 0.0186789 -0.0973313 -0.0928435
476 0.0057660 49.6503497 -0.1278784 -0.0522820 0.0412717 -0.0375417 0.0114437
477 -0.0133691 49.6503497 -0.1880748 -0.0669784 -0.4306783 -0.3507786 -0.0572012
478 0.0111571 48.2517483 0.0430837 0.0306427 -0.0919382 0.0111280 0.0574595
479 0.0189707 51.0489510 -0.0148086 -0.0544962 -0.1320628 -0.0641596 -0.0935398
480 0.0907582 49.6503497 -0.0028380 0.0219304 -0.1146468 0.0336431 -0.0413464
481 -0.0362284 51.7482517 0.0683507 -0.0009267 -0.0240528 0.0488915 -0.0634251
482 0.0020093 48.9510490 -0.0659133 -0.0113740 -0.1413484 -0.0413520 0.0605646
483 -0.0857678 50.3496503 -0.0317027 0.0238465 -0.0345390 -0.0608584 0.0675691
484 -0.0146584 50.3496503 0.0104658 -0.0508340 0.1671601 0.0329254 -0.0223953
485 -0.0375643 48.9510490 0.1047911 -0.0352045 0.0146729 0.2065716 0.0438096
486 0.0758816 49.6503497 -0.1428326 -0.0542326 -0.2551875 -0.2000402 0.0104405
487 0.0480616 49.6503497 -0.0667887 -0.0367505 -0.3128169 -0.1706975 -0.0051005
488 -0.0166099 51.0489510 -0.1175032 -0.0141032 0.1258344 -0.0284872 -0.1003709
489 -0.0098442 51.0489510 0.2183068 0.0633812 0.1922592 0.2185317 0.0955972
490 0.0115005 50.3496503 -0.1385176 -0.0687535 0.0042672 -0.3185386 -0.0084852
491 -0.0622594 49.6503497 0.1582408 0.0715403 -0.0011994 0.0277505 0.0281645
492 0.0052483 50.3496503 -0.0766026 0.0590198 -0.1129022 0.0374696 -0.0437190
493 -0.0395792 50.3496503 0.1238170 -0.0139124 0.0377891 -0.0935360 0.0117266
494 -0.0915868 49.6503497 0.0443842 -0.0178980 0.2278261 0.1024640 0.0362059
495 -0.0066437 50.3496503 0.1664808 0.0264874 0.2124220 0.1859604 0.0158739
496 0.0612200 49.6503497 -0.3367081 -0.0473767 -0.4490608 -0.3176260 0.0398709
497 0.0042684 48.9510490 0.0946487 -0.0007897 0.1289583 0.0701003 0.0383593
498 0.0100050 48.9510490 0.1130817 0.0510575 0.0246011 0.0259123 0.0031166
499 0.0860048 48.9510490 -0.0282390 0.0261614 0.3838151 0.1648563 -0.0194099
500 0.0418952 50.3496503 -0.0931881 -0.0252666 -0.2386454 -0.1434351 0.0549110
501 0.0027869 51.0489510 -0.0449159 -0.0233238 0.0314786 -0.0893304 -0.1137254
502 0.0217976 48.9510490 -0.0269470 -0.0002747 0.0192110 -0.0965927 -0.0096280
503 0.0376619 49.6503497 -0.0204520 -0.0145587 -0.0443124 -0.1831671 0.0359093
504 -0.0038380 50.3496503 -0.2503552 -0.0117326 -0.3870615 -0.3889062 -0.0991382
505 0.0601952 48.9510490 -0.0070189 -0.0273610 -0.0971089 -0.1989394 -0.0431708
506 -0.0115477 49.6503497 0.1132877 0.0662975 0.0239373 0.1126085 0.0154653
507 -0.0271821 48.9510490 -0.0014899 0.0691419 0.2003983 0.1883050 -0.0017345
508 -0.0331630 48.9510490 0.0315950 0.0275990 0.1024033 -0.0813055 0.0262415
509 0.0151216 48.9510490 -0.0534496 -0.0560586 -0.2568998 -0.2517940 -0.0033623
510 0.0890384 51.0489510 0.0885052 0.0116376 0.0900473 -0.0692298 0.0079927
511 -0.0061582 48.2517483 -0.0371496 0.0524977 0.0221607 0.0195344 0.0350273
512 0.0099737 51.0489510 0.1552754 0.0105301 0.4360911 0.1178835 0.0084479
513 0.0535565 51.0489510 0.2958666 0.0709927 0.4939247 0.3775824 -0.0326057
514 0.0228948 49.6503497 -0.0577664 -0.0022080 -0.0654980 0.0184077 0.0204519
515 0.0558450 49.6503497 -0.0666053 0.0126456 -0.1084161 0.0276740 -0.0379245
516 -0.0663663 50.3496503 0.0711816 0.0152924 0.1689737 0.1481225 -0.0523645
517 -0.0219985 50.3496503 -0.0254114 -0.0231032 -0.0767940 -0.1684693 -0.0105146
518 0.0320674 49.6503497 -0.0833471 -0.0448988 -0.1840259 -0.1095583 0.0406632
519 0.0457057 48.9510490 -0.0083032 -0.0712199 -0.2065135 -0.2255406 -0.0189128
520 -0.0538051 48.9510490 0.0330136 0.0497417 0.0376228 0.2547494 0.0174952
521 0.0654808 48.9510490 0.0181222 -0.0220388 0.2340965 0.1148534 -0.0010721
522 0.0656605 49.6503497 0.0960391 0.0448921 0.2384753 0.1632780 0.0774096
523 -0.0309009 49.6503497 -0.4176260 -0.0824754 -0.4151127 -0.5180462 -0.0177351
524 -0.0000884 50.3496503 -0.0518854 -0.0069302 -0.0197263 -0.0432884 0.0201675
525 0.0363911 50.3496503 -0.0730380 -0.0168113 -0.1176337 -0.0079040 -0.0311111
526 0.0279794 49.6503497 -0.0971745 -0.0454349 -0.0131485 -0.1432272 -0.0067060
527 0.0021536 48.9510490 0.0773392 -0.0250855 0.1163450 0.0863467 -0.0752514
528 -0.0071430 48.9510490 0.0236598 0.0446649 0.0358574 -0.0322533 -0.0658987
529 -0.0392917 50.3496503 -0.2106104 -0.0211162 -0.3252969 -0.3759107 -0.0296804
530 -0.0827639 50.3496503 0.0967163 -0.0308450 0.2331320 0.1722604 0.0258331
531 0.0237410 50.3496503 -0.0254010 0.0814455 -0.0521723 0.0157871 -0.0040750
532 0.0473190 51.0489510 0.1568930 0.0266830 0.0680806 0.1033900 0.0490033
533 0.0041468 51.0489510 0.0021430 -0.0102884 -0.1791771 -0.1525263 -0.0710826
534 -0.0082147 51.0489510 -0.0471977 0.0244899 -0.2043022 -0.0297906 -0.0106898
535 0.0468587 50.3496503 -0.0945481 0.0043658 -0.1561473 -0.0137312 -0.0076236
536 0.0280901 49.6503497 0.1919917 -0.0110873 0.0407170 0.0944545 0.0804972
537 -0.0348406 50.3496503 -0.1637052 0.0364609 -0.0773334 -0.0826863 0.0553410
538 0.0415654 48.9510490 0.1260996 0.0391987 0.3146023 0.2188430 -0.0434994
539 0.0670066 49.6503497 0.1342825 0.0159521 0.2372527 0.1041721 0.0405539
540 0.0482115 51.0489510 -0.0533293 0.0441682 0.0145073 -0.0835311 -0.0838295
541 0.0752466 50.3496503 0.0674262 0.0509183 0.2666442 0.2445076 0.0083042
542 -0.0173883 50.3496503 0.2483607 0.0018868 0.3518154 0.2539190 0.0060340
543 0.0368335 48.9510490 0.0107446 0.0308977 -0.0818192 0.1254373 -0.0374352
544 0.0580580 48.9510490 -0.1794100 -0.0443311 -0.2473777 -0.4454192 -0.0294649
545 -0.0015235 50.3496503 0.1095015 -0.0036158 0.1682286 0.1696194 -0.0237022
546 0.0712255 48.9510490 0.0267903 0.0521680 0.1072644 -0.0125203 0.0012305
547 0.0448256 50.3496503 0.1388581 0.0497387 0.0843858 0.1360824 -0.0426421
548 -0.0020824 48.9510490 0.0104532 0.0588012 0.0061563 -0.0270898 -0.0592936
549 -0.0354316 48.9510490 0.0637328 -0.0428130 -0.0593412 0.0452682 -0.0262590
550 0.1383316 48.9510490 -0.0484623 0.0516270 -0.0785074 0.0188716 -0.0075395
551 0.0110056 51.0489510 0.0277493 0.0089065 -0.0403090 -0.1053003 0.0337399
552 0.0263079 49.6503497 0.0855403 0.0645655 0.1962489 0.1258878 0.0531367
553 0.0121570 49.6503497 0.1220487 0.0632412 0.1842041 0.1724165 -0.0204417
554 0.0619720 49.6503497 0.0926813 0.0713858 0.0206356 0.1440063 0.1090995
555 0.0434411 49.6503497 0.0461901 0.0007121 0.2044437 0.0279743 -0.0524634
556 -0.0299334 49.6503497 -0.0313065 -0.0229421 -0.0606054 -0.1633989 0.0679466
557 0.0245574 49.6503497 -0.1256604 -0.0030396 0.0009172 -0.0726315 -0.0483033
558 -0.0313064 49.6503497 0.2038424 0.0920383 0.4049164 0.2352302 -0.0169001
559 -0.0445591 48.9510490 -0.0729942 -0.0842389 0.0083598 -0.1722890 -0.0212831
560 -0.0439225 48.2517483 0.0681561 0.0466460 0.2913517 0.1540049 -0.0344810
561 0.0068083 50.3496503 -0.1647900 -0.0482715 -0.4484961 -0.1933593 0.0557401
562 0.0756613 49.6503497 -0.0218175 -0.0459154 -0.1039801 0.1068777 0.0058426
563 -0.0863686 49.6503497 -0.1576452 -0.0841777 -0.2809535 -0.3332371 -0.0047867
564 0.0518628 50.3496503 -0.1610784 -0.0363956 -0.1351270 -0.4786873 -0.0567839
565 -0.0037311 51.0489510 0.2340113 -0.0204939 0.0464777 0.1617255 0.0911189
566 0.0071573 48.2517483 0.2405027 0.0382790 0.3413804 0.3322861 -0.0818982
567 0.0315807 50.3496503 -0.1763463 0.0081365 -0.2754282 -0.1044017 0.0105305
568 0.0565048 49.6503497 0.1836110 0.0636199 0.3922723 0.2202978 -0.0510463
569 -0.0471507 48.9510490 -0.0460709 -0.0339752 0.0954553 -0.0625560 0.0712745
570 -0.0195343 50.3496503 0.0536193 0.0110365 -0.1140847 -0.0421824 -0.0589639
571 0.0382342 51.0489510 0.0304396 -0.0275203 -0.0137744 0.2156363 -0.0056893
572 -0.0218529 47.5524476 0.0820035 0.0042411 0.3149654 0.2211434 0.0078960
573 0.0431961 50.3496503 -0.1143782 -0.0434490 -0.0280525 -0.1665809 0.0236983
574 -0.0520031 48.9510490 -0.0005176 0.0098933 -0.0146135 0.0745172 0.0564390
575 -0.0202153 48.9510490 -0.0363146 0.0091808 -0.0344699 0.1331841 0.0483046
576 0.0893768 48.9510490 -0.1227534 0.0117308 -0.0838508 -0.1183189 -0.0619285
577 -0.0642436 50.3496503 -0.2409608 0.0141771 -0.1806570 -0.3109427 -0.0223816
578 0.0134774 50.3496503 0.2075618 0.0059144 0.0809522 0.1629277 -0.0054754
579 -0.0317524 50.3496503 -0.0131616 0.0257404 -0.2308249 0.1031780 -0.0055679
580 0.0040354 49.6503497 0.1146826 0.0245215 0.1912085 0.2463079 0.1145864
581 0.0311816 48.2517483 0.1249246 0.0466423 0.0246650 0.0569544 0.0261305
582 0.0070147 50.3496503 -0.1113515 -0.0107287 0.0292792 -0.1067446 0.0217311
583 0.0531308 49.6503497 -0.3527041 -0.0615928 -0.3761294 -0.3762577 -0.0391739
584 -0.0010792 49.6503497 0.0144318 0.0056768 -0.1099008 0.0824702 0.0845060
585 -0.0242087 50.3496503 -0.3151650 -0.0462491 -0.3455569 -0.3385990 -0.0259035
586 0.0562486 51.7482517 -0.3277144 -0.0366796 -0.2440589 -0.3052362 -0.0548548
587 -0.0303947 48.2517483 -0.3040532 -0.0544714 0.0055232 -0.1479725 0.0555004
588 -0.0591080 51.7482517 0.0184192 0.0137167 -0.1145454 -0.0282658 -0.1046114
589 0.0610321 48.2517483 -0.1548477 -0.0467919 -0.1295022 -0.2084963 -0.0020493
590 0.0066883 48.9510490 0.0303319 0.0084290 0.0951612 0.0605517 0.0908408
591 0.0593911 50.3496503 -0.0758567 -0.0315902 -0.1117935 -0.1965632 0.0332758
592 0.0258215 48.9510490 -0.2462348 0.0121978 -0.1750385 -0.2826272 0.0349859
593 0.0322734 49.6503497 0.1909637 -0.0510612 -0.0325943 0.1083893 0.0346165
594 0.0418207 49.6503497 -0.0884258 0.0000360 -0.0814880 -0.0960269 0.0028075
595 0.0438133 51.0489510 -0.2482211 -0.0570885 -0.1882918 -0.2812388 0.0789660
596 0.0489475 48.9510490 0.0247658 0.0436454 0.0510161 -0.0473080 -0.0052508
597 -0.0493108 48.2517483 -0.0690138 0.0397530 0.0493342 0.0308315 0.0307489
598 0.0675009 50.3496503 -0.0353371 0.0760071 0.2158169 0.0007702 -0.0461620
599 0.0496649 49.6503497 0.0095105 -0.0345774 0.0031924 -0.0075079 0.0970717
600 0.0405491 50.3496503 -0.1776435 -0.0872444 -0.2299721 -0.2808330 -0.0669440
601 0.0739113 48.9510490 0.0402843 -0.0254229 0.1215246 -0.0375242 -0.0263789
602 0.0349304 48.9510490 -0.0145350 -0.0059289 0.1235447 0.1948663 -0.0552274
603 -0.0639692 50.3496503 0.0554203 0.0375205 -0.0545766 0.0262902 -0.0451386
604 0.0090570 50.3496503 -0.1595072 -0.0693758 -0.4065140 -0.2967322 0.0907135
605 0.0291199 49.6503497 0.1295543 0.0549355 0.1803336 0.2148106 -0.0010835
606 -0.0483880 51.7482517 -0.2076684 0.0164326 -0.0779245 -0.1206724 0.0966646
607 0.0377909 51.7482517 0.1059740 0.0108705 0.0851443 0.0911201 0.0213990
608 0.0233158 48.2517483 -0.1433516 -0.0427718 -0.1363704 -0.1420727 -0.0808736
609 -0.0180250 51.0489510 0.1996337 0.0053055 0.1008670 0.0454103 -0.0525239
610 0.0222238 50.3496503 -0.2066021 -0.0133380 -0.2807407 -0.3019826 -0.0484860
611 0.1052839 50.3496503 -0.0850145 0.0001693 -0.2998424 -0.2035116 -0.0624791
612 0.0260675 49.6503497 0.1090277 0.0207460 0.2315823 0.2796573 -0.0176430
613 0.0593255 50.3496503 -0.0620810 -0.0010113 -0.1216483 -0.1725973 -0.0770519
614 0.0102247 49.6503497 0.0348184 0.0039659 0.2408704 0.1267102 -0.0161939
615 -0.0277316 50.3496503 0.1605928 0.0225519 0.1260787 0.2749541 0.0762828
616 -0.0217991 48.9510490 -0.1130653 -0.0633745 -0.1417624 -0.0774289 -0.0124041
617 0.0561376 49.6503497 -0.0910392 -0.0739703 -0.1063325 -0.1757749 0.0373103
618 0.0113862 48.9510490 0.0923817 -0.0089143 0.2045848 0.0876398 -0.0651623
619 0.0752732 48.9510490 0.0385890 0.0687160 0.0011597 0.2118367 0.0701165
620 0.0832206 50.3496503 -0.0482562 0.0428899 0.2643527 0.0426578 0.0359460
621 0.0290688 51.0489510 -0.1790157 -0.0320476 -0.4420553 -0.2620059 0.0817051
622 0.0198729 49.6503497 0.1568377 0.0509625 0.2000460 0.0608337 -0.0760183
623 0.0208863 51.7482517 -0.2108068 -0.0847186 -0.1021798 -0.3614737 -0.0467811
624 0.0424257 49.6503497 0.1183642 0.0018129 0.1196486 0.1009459 0.0123067
625 0.0241808 50.3496503 -0.1652348 0.0248928 -0.1825334 -0.1883501 -0.0043819
626 -0.0985322 50.3496503 0.0879554 0.0737727 0.4420475 0.4233178 0.0610666
627 0.0058503 49.6503497 0.1030510 0.0891182 0.2725805 0.2318654 -0.0058345
628 0.0682558 50.3496503 -0.3128367 -0.1272769 -0.2958790 -0.2971603 -0.0549244
629 0.0097199 48.9510490 -0.1003017 0.0450072 -0.0310420 -0.0024253 0.0358556
630 -0.0096333 50.3496503 -0.0615460 0.0040023 -0.3227726 -0.1626593 0.0258340
631 0.0185766 51.0489510 0.0942626 -0.0276881 0.1152590 0.1133614 0.0092934
632 0.0050197 50.3496503 -0.0834845 0.0314290 0.0083613 -0.0972961 0.0452295
633 0.0019342 48.9510490 -0.0442012 -0.0390502 -0.0225335 -0.2182989 0.0085832
634 0.0024452 49.6503497 0.0703904 -0.0123972 0.1187857 0.2160293 -0.0553638
635 -0.0636789 50.3496503 -0.2140205 -0.0316689 -0.2058415 -0.2450911 -0.0571996
636 -0.0139538 50.3496503 -0.0995439 -0.0208036 -0.4115437 -0.1345101 0.0839907
637 0.0227034 50.3496503 0.3931298 0.0836022 0.5650563 0.6561302 0.0825768
638 -0.0383852 50.3496503 0.0532499 -0.0093802 -0.0737280 -0.0012423 0.0237412
639 0.0186438 49.6503497 -0.0359942 0.0137004 -0.1010608 -0.0685497 -0.0078590
640 0.0110269 49.6503497 -0.3043940 -0.0334669 -0.4870863 -0.3832812 0.0643555
641 -0.0101203 49.6503497 -0.0857333 -0.0573810 -0.1431149 -0.1727689 0.0481734
642 0.0256961 50.3496503 0.0419242 -0.0021879 0.1706173 0.1002258 -0.0731192
643 0.0907338 49.6503497 -0.0310856 -0.0261644 0.0101307 -0.1115392 0.0120613
644 -0.0254876 48.9510490 0.1080093 -0.0252091 -0.1432853 -0.0374832 -0.0378716
645 0.0421525 51.0489510 -0.0165580 -0.0158571 -0.3150486 -0.0479848 -0.1006898
646 -0.0044263 50.3496503 -0.1224151 0.0064505 0.0599445 0.0177365 0.0586702
647 0.0201893 49.6503497 0.1827073 0.0049546 0.2405270 0.1735064 -0.0162945
648 0.0205734 49.6503497 -0.1566911 -0.0792034 -0.4605699 -0.2904881 -0.0215998
649 -0.0045265 49.6503497 0.0414085 0.0130944 -0.0513124 0.0928116 0.0631459
650 0.0422706 51.0489510 0.0145725 0.0046276 0.1912605 -0.1203408 -0.0820608
651 0.0023553 50.3496503 -0.1395906 -0.0437538 -0.1841001 -0.2016276 -0.0344283
652 0.0821452 50.3496503 -0.2117502 0.0043888 -0.1921000 -0.2457439 0.0149114
653 0.0107282 49.6503497 0.0232309 0.0413996 0.0630316 0.0174335 0.0239604
654 -0.0185786 49.6503497 -0.0240659 0.0037510 -0.0717421 -0.0998727 0.0139212
655 0.0109310 51.0489510 0.0280972 0.0594743 -0.0746800 -0.1901140 -0.0472344
656 0.0486254 50.3496503 0.1811550 0.0483119 0.2880504 0.0832094 -0.1024420
657 0.0216599 51.0489510 -0.0227138 0.0168009 -0.0544563 -0.0213447 -0.0665068
658 -0.0138114 51.0489510 0.0927103 0.0161515 0.1966217 0.0355830 -0.0257906
659 0.0184357 50.3496503 -0.1290409 -0.0107190 0.0214394 -0.1694163 -0.1309773
660 0.0080859 51.0489510 -0.0068734 -0.1067299 0.2782387 -0.0466161 0.0958035
661 -0.0198990 48.9510490 -0.0137360 -0.0250558 0.0817783 -0.0911069 -0.0249203
662 0.0186288 51.7482517 0.1422456 0.0530011 0.2808985 0.0749881 -0.0124565
663 -0.0094173 49.6503497 0.0316926 0.0012568 0.1811593 -0.1008664 -0.0415127
664 0.0165504 50.3496503 0.0425390 -0.0798334 -0.0128006 -0.0256945 -0.0276308
665 0.0219612 51.7482517 0.0170630 -0.0090791 -0.1677671 -0.0670794 -0.0670168
666 -0.0749679 48.9510490 -0.1380506 -0.0947935 -0.0228881 -0.1322914 0.0074714
667 -0.0528451 48.9510490 0.0760119 -0.0506068 0.1930007 0.0738431 0.0089767
668 -0.0846328 48.2517483 -0.0137223 0.0198149 -0.3276582 -0.0045199 0.0358744
669 -0.0127813 50.3496503 -0.0765287 -0.0352142 -0.1924634 -0.1162759 0.0345085
670 -0.0350841 48.2517483 0.0685593 0.0163550 0.0284843 0.0684676 -0.0051675
671 -0.0829072 51.0489510 0.0597646 0.0400541 0.1839895 0.1578372 0.0320642
672 0.0710304 50.3496503 -0.0900672 -0.0502730 -0.2665039 -0.2630921 0.0514036
673 -0.0204391 50.3496503 0.1089383 0.0418618 0.2635816 0.1968961 -0.0177523
674 0.0062303 48.9510490 0.1596561 -0.0407380 0.1074032 0.0438392 -0.0284001
675 0.0195023 49.6503497 0.1878253 0.0543678 0.2120492 0.2843486 -0.0054316
676 0.0484588 50.3496503 0.0201657 0.0234849 0.1615397 0.0369404 0.0178606
677 0.0435740 50.3496503 0.0439699 0.0164949 -0.0230009 0.0025703 -0.0386129
678 -0.0653707 51.0489510 0.0147726 -0.0353293 0.1983273 0.1397423 0.0475145
679 0.0536658 51.0489510 0.1046772 -0.0113788 0.2034346 0.0835627 -0.0226975
680 0.0404240 51.7482517 0.3354829 0.1242351 0.6219383 0.4214721 -0.1052327
681 0.0264390 48.9510490 0.0254771 0.0166973 0.0146027 0.1301183 0.0473055
682 -0.0238672 49.6503497 -0.0732385 0.0211604 0.0514282 -0.0304197 0.0190379
683 -0.0207278 51.7482517 -0.1988514 -0.0381112 -0.3349797 -0.1826379 -0.0522113
684 0.0293993 51.0489510 0.0969376 0.0331369 0.1430054 0.0933125 -0.0290056
685 0.0720409 50.3496503 0.0470214 -0.0026405 -0.0430204 -0.0152087 -0.0661653
686 -0.0301074 50.3496503 -0.0782637 0.0039314 -0.0224908 -0.0829365 -0.0900829
687 -0.0274260 50.3496503 -0.1816696 -0.0232087 -0.3326481 -0.2012034 -0.0607508
688 -0.0344939 49.6503497 -0.0287432 0.0667386 0.2551529 0.0583139 -0.1105554
689 -0.0579934 48.9510490 0.1052066 0.0465425 0.2107060 0.3275212 -0.0055668
690 -0.0024850 51.0489510 -0.2103965 -0.0528496 -0.4052379 -0.2961478 0.0590821
691 -0.0545885 49.6503497 -0.1096385 0.0107142 -0.0416656 -0.1885504 -0.0348963
692 0.0589217 51.0489510 -0.0515821 0.0565293 -0.1107120 0.0473366 -0.0719946
693 -0.0031396 49.6503497 -0.1473194 -0.0049565 -0.1932732 -0.2453593 -0.0725478
694 -0.0115516 51.0489510 0.1086921 0.0463516 0.0612469 0.1156695 -0.0274366
695 0.0341083 49.6503497 0.1087938 0.0422635 0.0569431 0.0453451 0.0480880
696 -0.0148221 50.3496503 0.1241527 0.0127492 0.0783032 0.1128624 0.0457218
697 -0.0094651 51.0489510 -0.2520990 -0.0508073 -0.0418512 -0.1810197 0.0369785
698 -0.0250458 49.6503497 0.0554512 -0.0111122 0.1390803 0.0542245 -0.0686392
699 0.0274753 49.6503497 0.0572860 0.0150670 0.0899616 0.0013676 0.0739989
700 0.0032869 51.0489510 -0.1079470 -0.0633908 -0.1620558 -0.1261602 -0.0707108
701 0.0098958 49.6503497 -0.2879726 -0.0261614 -0.4043324 -0.4076202 0.0716623
702 0.0419220 49.6503497 0.1025238 -0.0242646 0.3370495 0.1256213 -0.0009710
703 -0.0181673 50.3496503 -0.0583746 -0.0022176 -0.3382413 -0.2625212 0.0296756
704 0.0519165 51.0489510 -0.0534288 0.0357406 -0.1484382 -0.1125142 0.0236595
705 -0.0143478 48.9510490 -0.0023156 -0.0693999 -0.2673248 -0.1482368 0.0183512
706 0.0048445 50.3496503 -0.1425719 0.0193047 -0.1112058 -0.1061348 0.0108201
707 0.0101442 50.3496503 0.0399026 -0.0301181 0.0162096 0.0320390 -0.0308609
708 -0.0052699 50.3496503 -0.0814210 0.0295983 -0.1478795 -0.0131054 -0.0136514
709 -0.0744004 49.6503497 0.1469600 -0.0160951 0.1336523 0.2131513 0.0482426
710 0.0254517 51.0489510 0.0424956 0.0417352 0.1202114 0.2852940 0.0389766
711 0.0187755 49.6503497 0.0140438 0.0204364 0.0863869 0.1384976 0.1054497
712 -0.0743321 48.9510490 -0.1990883 -0.0359430 -0.2985269 -0.3278848 0.0366392
713 -0.0449069 49.6503497 -0.0454442 -0.0011962 -0.0893776 0.0322263 -0.0443773
714 0.0744209 52.4475524 0.1976696 0.0047330 0.2716675 0.1541885 -0.0114886
715 -0.0118004 51.0489510 -0.0939670 -0.0102672 -0.2786991 0.0365804 -0.0815894
716 0.0714908 50.3496503 0.0440364 0.0507850 0.1912683 0.0165963 0.0779430
717 -0.0174619 48.9510490 -0.1958790 0.0353753 -0.0664039 -0.0646060 -0.0616636
718 0.0036611 47.5524476 0.1296832 0.0508722 0.1483989 0.0535749 0.0228152
719 0.0556817 49.6503497 -0.0645284 0.0372558 -0.0203760 -0.0117658 0.0650863
720 0.0547371 49.6503497 0.0621359 -0.0053285 -0.1326472 -0.1382228 -0.0342508
721 0.0712313 50.3496503 0.1487525 -0.0115054 -0.0352414 0.0237038 0.0447619
722 0.0113590 49.6503497 -0.1154010 0.0072955 -0.2177598 -0.0770270 -0.0765145
723 0.0349258 49.6503497 -0.1175711 0.0325050 0.1281344 0.0044698 -0.0740476
724 0.0152077 50.3496503 -0.1032522 0.0255132 -0.3026139 -0.0889068 -0.0749654
725 0.0096551 48.9510490 -0.3682070 -0.0793894 -0.5657323 -0.4672417 -0.0064912
726 -0.0153019 51.0489510 0.1711793 0.0135749 0.1288157 0.1031384 -0.0453073
727 0.0691842 51.0489510 0.1835471 0.0906727 0.0269799 0.2626341 -0.0048281
728 0.0008165 49.6503497 0.1278884 0.0507880 0.1488570 0.1246598 -0.0187685
729 0.0208736 51.0489510 -0.0505481 -0.0323093 -0.1320673 -0.1798825 -0.0202406
730 -0.0040499 49.6503497 0.0322180 -0.0104792 -0.1175928 -0.1983240 0.0222986
731 -0.0330551 51.0489510 -0.0142777 0.0306753 0.1226206 0.2469324 0.0054662
732 -0.0342057 49.6503497 -0.0612675 -0.0733372 -0.2545726 -0.1337291 -0.0236276
733 0.0632390 51.7482517 0.0790968 0.0265316 0.1698752 0.0359019 0.0286321
734 0.0593190 50.3496503 -0.1976314 -0.1044139 -0.3743280 -0.2361326 -0.0054697
735 0.0145328 48.9510490 -0.1287628 -0.0623093 -0.2574073 -0.2611273 0.0051623
736 0.0509227 50.3496503 -0.1614760 -0.0395573 -0.1526095 -0.0426673 0.0228722
737 0.0152137 51.7482517 -0.1752113 -0.0775100 -0.1461486 -0.1477582 -0.0742562
738 -0.0552139 49.6503497 0.1240153 -0.0453198 0.0705391 0.0878886 0.0531835
739 -0.0063810 51.0489510 0.2131640 0.0814225 0.3920451 0.3051187 0.0229407
740 0.0162998 48.9510490 -0.0899269 -0.0331974 -0.1997033 -0.1856675 -0.0642450
741 -0.0189522 49.6503497 -0.0612898 -0.0293789 -0.1950215 -0.1656358 -0.1729581
742 0.0577485 50.3496503 -0.0783320 0.0031421 -0.0417989 -0.0628215 -0.0272881
743 0.0293009 50.3496503 0.1171824 0.0069848 0.2569696 0.1594849 0.1442834
744 0.0777867 49.6503497 -0.1172689 -0.0451175 -0.3346314 -0.1934716 -0.0088524
745 0.0135109 49.6503497 0.2277231 0.0127232 0.1955573 0.2587782 0.0880565
746 -0.0176178 51.0489510 0.0632338 0.0428063 0.2028149 0.1197258 -0.0575645
747 0.0836424 49.6503497 0.1363984 -0.0213820 0.3674813 0.0406180 -0.0061816
748 -0.0143611 51.0489510 -0.0183283 -0.0106414 0.1182466 -0.1651114 0.0098750
749 -0.0132641 50.3496503 -0.1315017 -0.0303742 -0.2809345 -0.2950416 -0.0251024
750 0.0151639 49.6503497 -0.3273008 -0.1088521 -0.5376860 -0.3507948 0.0053425
751 0.0816274 49.6503497 -0.0767526 0.0557103 -0.1312709 -0.0991719 -0.0294604
752 0.0021875 51.0489510 0.0200317 0.0149077 0.1931169 0.1079321 0.1060021
753 0.0182494 48.9510490 0.1044926 0.0253617 0.2544910 0.1405008 0.0458837
754 -0.0495728 49.6503497 0.0186717 0.0116320 -0.0598190 -0.0141444 0.0839804
755 0.0907118 48.9510490 0.0183535 -0.0192624 -0.0086126 0.1279473 -0.0100360
756 -0.0007586 48.9510490 0.3654933 0.0618133 0.4268487 0.4626672 -0.0423934
757 -0.0340836 48.9510490 0.0551894 0.0944003 0.1430904 0.2794565 0.0759665
758 0.0487470 49.6503497 -0.0949056 -0.0279892 -0.1081090 -0.0231701 -0.0953344
759 -0.0260532 48.2517483 0.0654440 0.0022042 0.1052525 0.1580200 -0.0075371
760 -0.0367599 51.0489510 -0.0004745 0.0495230 0.1188893 0.0974990 0.0222611
761 -0.0108080 49.6503497 -0.3036017 -0.0149653 -0.1571669 -0.1593145 -0.0278400
762 0.0217349 50.3496503 0.0990605 0.0367505 0.0123680 0.1782840 -0.0216201
763 0.0354247 50.3496503 0.0603750 -0.0076579 -0.0953072 -0.0489433 0.0319459
764 -0.0397305 51.7482517 0.0007570 -0.0089766 0.0506619 0.0430619 -0.0539160
765 -0.0129142 50.3496503 -0.2316783 -0.0629947 -0.3153657 -0.1110313 0.0032046
766 -0.0097942 49.6503497 0.0174268 -0.0411100 0.0796171 0.1439217 0.0291883
767 0.0377874 50.3496503 -0.2392634 0.0075554 -0.0375459 -0.1669516 -0.0120904
768 -0.0681939 50.3496503 0.1968164 0.0604726 0.0480727 0.2539056 0.0390090
769 -0.0556548 50.3496503 0.1389390 -0.0149155 0.2386632 0.1488141 0.0578916
770 0.0036668 49.6503497 -0.1390133 -0.0958810 -0.1109095 -0.2445150 -0.0272126
771 -0.0174948 50.3496503 0.1375820 0.0324177 0.3069129 0.1940634 -0.0526075
772 0.0151850 47.5524476 0.0026483 0.0096056 -0.0624517 0.0270213 -0.0726932
773 0.0373112 51.0489510 -0.0726597 -0.0098157 -0.1540782 -0.0492971 0.0209956
774 0.0161101 50.3496503 0.1180096 0.0244112 0.0905552 0.0411777 -0.0164000
775 0.0438913 51.0489510 -0.0410610 -0.0593295 -0.2886622 -0.1126543 -0.0777993
776 -0.0309984 50.3496503 -0.1112535 -0.0673456 -0.1409600 -0.1147442 -0.1172794
777 0.0096851 50.3496503 0.0318950 0.0063124 0.0050153 -0.0297934 -0.0237534
778 0.0953510 51.7482517 -0.0438140 -0.0224962 -0.2587116 -0.0743230 0.0527448
779 -0.0431543 50.3496503 0.0878659 0.0752812 0.0721096 0.2726093 0.0826944
780 -0.0519492 51.0489510 0.1455406 0.0755085 0.1227717 0.2348890 0.0182326
781 -0.0311398 50.3496503 -0.0502689 -0.0476281 -0.0622412 -0.0954824 -0.0124584
782 0.0810389 49.6503497 0.1644013 0.1350054 0.3404574 0.3244517 -0.0699948
783 -0.0137383 49.6503497 0.2026417 -0.0031603 0.0051542 0.2496813 0.0256506
784 0.0278348 50.3496503 -0.1453576 0.0234014 -0.1443308 -0.1620630 0.0819475
785 -0.0331150 51.0489510 -0.0968763 -0.0015319 -0.2810608 -0.1171573 -0.0180635
786 0.0977383 50.3496503 -0.0795230 -0.0181289 -0.0142508 -0.0229545 -0.0089613
787 0.0079323 50.3496503 0.0179436 0.0292857 0.2141614 0.3551849 -0.0391163
788 0.0530276 49.6503497 0.2000829 0.0213530 0.2207578 0.3554751 0.0439748
789 -0.0514433 50.3496503 0.1570727 -0.0157947 0.0373481 0.0349578 0.0305585
790 0.0024434 50.3496503 0.2014715 0.0014446 0.3467854 0.3378364 0.0395370
791 0.0441228 48.9510490 -0.1535616 0.0182652 0.1807316 -0.1258752 -0.0325244
792 0.0659595 48.9510490 0.0609694 -0.0231214 0.0948401 0.1252936 0.1031016
793 0.0007842 48.9510490 -0.1455016 -0.0193853 0.1538744 -0.0720517 0.0062523
794 -0.0256176 49.6503497 0.0614765 -0.0317264 -0.0919304 0.0874358 -0.0666888
795 -0.0127218 48.2517483 -0.1530563 -0.0159933 -0.2404743 -0.2399641 -0.0056917
796 0.0041709 50.3496503 -0.1555646 -0.0068340 -0.2250898 -0.0313514 0.0688321
797 0.0008389 48.9510490 -0.0726378 0.0003984 0.1579072 -0.1910001 -0.0292109
798 0.0377902 49.6503497 -0.0287804 -0.0021285 -0.0737644 0.1051719 -0.0143754
799 -0.0191178 51.0489510 -0.0164430 -0.0100600 -0.1914261 0.1550985 0.0174312
800 0.0742456 50.3496503 0.1040026 -0.0052001 -0.1262175 0.0361178 0.0196885
801 0.0245819 48.9510490 0.2087863 0.0280037 0.3613505 0.2974809 0.1034892
802 -0.0042187 51.0489510 -0.1742653 -0.0480951 -0.4311283 -0.2796861 -0.0182606
803 -0.0084567 51.7482517 -0.0795052 -0.0310782 -0.0069463 -0.0692239 0.0679515
804 0.0329752 49.6503497 0.0516270 0.0143794 0.3038788 -0.0096201 -0.0025875
805 0.0527018 50.3496503 0.0812973 0.0504753 0.0731091 0.0430469 -0.0752390
806 0.0353845 48.9510490 0.0491722 0.0239701 0.1145566 0.2256959 -0.0749552
807 -0.0770688 51.0489510 -0.0053965 -0.0101896 0.0148652 0.0192886 0.0483514
808 0.1185729 49.6503497 -0.1308579 -0.0313303 -0.1784282 -0.2159804 0.0254086
809 -0.0234562 51.0489510 -0.0325570 0.0433243 -0.2110806 0.1404449 -0.0009873
810 0.0440379 49.6503497 -0.1431028 0.0020238 -0.1639148 -0.2052189 0.0117262
811 -0.0156468 48.2517483 0.0229748 0.0477019 -0.1230249 0.0584770 0.0082353
812 0.0345472 49.6503497 0.1615481 -0.0437011 -0.0463600 0.0747215 -0.0833148
813 -0.0150106 51.0489510 0.2097022 0.0256906 0.3705826 0.3280046 0.0034587
814 0.0256597 48.9510490 -0.0460862 -0.0170396 0.1044011 0.0523651 -0.0462505
815 0.0510933 49.6503497 0.0206933 0.0256264 0.2197364 0.0441325 0.0059826
816 -0.0149490 51.0489510 0.0891758 -0.0380997 -0.1276399 0.0970354 0.0159960
817 -0.0303579 49.6503497 -0.0633132 -0.0348325 -0.0944878 -0.0728887 0.0316231
818 -0.0227293 51.0489510 -0.3434323 -0.0452757 -0.2616948 -0.2509525 -0.0617677
819 0.0139337 50.3496503 -0.1749325 0.0102204 -0.0598784 -0.2072364 0.0642747
820 -0.0504971 49.6503497 0.0011896 0.0099709 -0.1452675 -0.0247745 0.0431530
821 -0.0163870 51.7482517 0.0868813 0.0435890 0.1153106 0.1890362 -0.0702894
822 0.0270255 48.9510490 0.1823605 0.0311595 -0.0812485 0.1145142 0.0173402
823 -0.0186468 47.5524476 0.1266246 0.0555339 0.0981994 0.3069936 -0.0040874
824 -0.0693147 51.0489510 0.2355681 0.0439083 0.3157752 0.4291667 0.0167421
825 0.0371409 50.3496503 -0.1413701 0.0491614 -0.2096033 -0.1403239 -0.0248684
826 0.0115134 49.6503497 -0.1970993 -0.0238963 -0.1305982 -0.2255701 0.0425922
827 0.0427842 49.6503497 -0.0726667 0.0154995 -0.2161696 -0.1173840 -0.0658163
828 0.0841255 49.6503497 0.1625732 0.0014034 0.0374075 0.0384570 0.1000569
829 0.0148983 49.6503497 -0.1399169 0.0267272 0.0132301 -0.1088206 -0.0043009
830 0.0349313 49.6503497 -0.0245564 -0.0271482 0.0115602 -0.0103975 0.0619617
831 -0.0751741 49.6503497 0.0148242 -0.0168372 -0.0635481 -0.0008305 0.0847339
832 0.0319938 48.9510490 -0.1654394 -0.0348488 -0.1420159 -0.3297254 -0.0304248
833 0.0321389 47.5524476 -0.0482666 0.0058119 -0.0046608 -0.2152919 -0.0096276
834 -0.0340464 48.2517483 -0.1003971 0.0028670 -0.0923823 -0.0296892 -0.0303452
835 0.0257665 49.6503497 0.2065241 0.0550008 0.2190191 0.1521107 -0.0327906
836 -0.0477879 51.7482517 -0.2845921 -0.0200718 -0.4870707 -0.4083295 0.0406569
837 0.0444918 48.2517483 0.1877964 0.0212227 0.0521856 0.0793617 0.0418270
838 0.0146779 48.2517483 -0.0957540 -0.0138923 0.1308146 0.0611795 0.0284071
839 -0.0041552 51.0489510 -0.1025015 -0.0487990 -0.2033611 -0.1852043 -0.0279728
840 -0.0322228 49.6503497 -0.0854701 -0.0254786 -0.2944121 -0.1619791 0.0206243
841 0.0159038 51.0489510 0.1211710 -0.0023175 0.3003918 0.1738355 -0.0444374
842 -0.0202127 48.9510490 0.1347006 0.0390999 0.1858629 0.2889212 0.0160228
843 -0.0410743 50.3496503 0.1158647 -0.0473355 -0.1305287 0.0061358 -0.0623644
844 -0.0096038 49.6503497 -0.2026710 -0.0929149 -0.1714208 -0.2789746 -0.0190596
845 -0.0152635 49.6503497 0.1169578 -0.0452278 -0.0591351 -0.0759696 0.0229177
846 -0.0362009 49.6503497 -0.1406639 0.0316574 -0.0880499 0.0138401 0.0167622
847 0.0398798 49.6503497 -0.0369892 0.0064056 0.0375478 -0.0301684 0.0482144
848 0.0277852 51.0489510 -0.2303528 -0.0686833 -0.1618059 -0.0683652 0.0167052
849 0.0248615 50.3496503 0.1793714 0.0111716 0.2582534 0.2060372 -0.0634360
850 0.0197906 50.3496503 0.0734341 0.0315853 -0.0497040 -0.1123534 0.0512443
851 -0.0187918 49.6503497 0.1641797 0.0510976 0.3656539 0.1108282 -0.0118029
852 -0.0543387 49.6503497 0.1569105 0.0794124 0.4282075 0.3821689 0.0135183
853 0.0867195 50.3496503 -0.1415591 -0.0469174 -0.2065971 -0.0165866 0.0376116
854 -0.0237293 51.0489510 -0.1485346 -0.0268509 -0.2394644 -0.2517619 0.0024748
855 0.0277318 50.3496503 0.0432630 -0.0132036 -0.1624716 -0.1499417 0.0672223
856 -0.0129169 48.9510490 -0.0800454 -0.0175018 0.1792368 0.0059833 0.0424860
857 -0.0586658 51.0489510 0.0512650 0.0122639 0.2347674 0.1540393 0.0703217
858 0.0266863 51.0489510 -0.0194206 -0.0018857 -0.0189088 0.0781619 -0.0191001
859 -0.0300413 50.3496503 0.0875893 0.0643316 0.0320693 -0.0146209 0.0081633
860 -0.0007196 50.3496503 -0.1745872 0.0040109 -0.1697140 -0.0798082 -0.0177180
861 0.0012156 49.6503497 0.2190312 -0.0067728 0.3551881 0.0550041 -0.0195333
862 0.0652099 51.7482517 -0.0795100 -0.0070393 -0.1119603 -0.1636762 0.0315153
863 -0.0191947 50.3496503 0.0392659 0.0303809 -0.1246429 0.0238261 0.0271121
864 -0.0090938 48.9510490 -0.0590911 0.0046543 0.1434925 0.0615597 0.0135208
865 -0.0547479 49.6503497 0.0786078 0.0021619 0.1723445 -0.0220859 -0.0106785
866 0.0169106 49.6503497 0.1842518 0.0521056 0.2367467 0.2668263 -0.0564858
867 0.0574024 50.3496503 0.2997609 0.0587551 0.2783991 0.2742451 -0.0242253
868 0.0181568 49.6503497 -0.0629527 -0.0109444 -0.0054835 -0.0173942 -0.0591410
869 0.0507841 49.6503497 0.1438684 0.0313782 -0.0452677 0.0257016 0.0481216
870 -0.0349143 50.3496503 0.1254978 -0.0031135 0.4631878 0.3007990 -0.0095021
871 0.0083647 49.6503497 0.1972445 0.0433588 0.2635055 0.2107962 0.0520899
872 -0.0080508 48.2517483 0.0056526 -0.0431583 -0.0090032 -0.2120854 -0.0561357
873 0.0212815 51.0489510 -0.0806870 -0.0411397 -0.0586012 -0.2072108 0.0055178
874 0.0131066 49.6503497 -0.2243835 0.0035535 -0.0515481 -0.1323112 -0.0578456
875 -0.0207201 49.6503497 -0.1381775 -0.0258997 -0.3107481 -0.1838584 -0.0196497
876 -0.0070802 49.6503497 -0.1502677 -0.0648715 -0.3409085 -0.2884591 0.0616571
877 0.0006721 49.6503497 0.0062961 -0.0014955 -0.0579021 0.2441046 -0.0647787
878 -0.0246956 48.2517483 -0.0181905 -0.0425360 -0.1191589 -0.2029842 0.0561619
879 0.0320116 49.6503497 0.0493879 -0.0474766 -0.0379228 -0.0490640 0.0292071
880 -0.0212604 52.4475524 0.0388170 -0.0147199 0.0238575 -0.1476522 -0.0208929
881 -0.0122270 49.6503497 -0.2341079 -0.0291123 -0.4050467 -0.4649181 -0.0491021
882 0.0357933 51.0489510 -0.0509884 -0.0608524 -0.2127205 -0.1842030 0.0967287
883 0.0818393 48.9510490 -0.3648235 -0.0697210 -0.2740430 -0.1363100 -0.0195539
884 0.0193534 49.6503497 -0.2087729 -0.1155113 -0.3568833 -0.3036746 -0.0530857
885 -0.0156040 51.0489510 -0.0305250 -0.0404799 0.0646571 -0.0273062 0.0286223
886 0.0022328 48.9510490 -0.0206558 -0.0211459 0.0664321 0.0125396 0.0149442
887 0.0058576 48.2517483 -0.0772664 0.0558072 0.0966322 0.1084194 -0.0585707
888 -0.0019075 51.0489510 0.1590345 -0.0460093 0.2200884 0.1473502 -0.0532314
889 0.0256412 48.9510490 -0.0579535 0.0394979 -0.2429789 -0.1749742 0.0098971
890 0.0504150 48.9510490 0.1800635 0.0844001 0.3970907 0.3434118 -0.0279624
891 0.0056428 49.6503497 -0.0193708 -0.0281733 0.0432754 -0.0069824 0.0469177
892 0.0250696 50.3496503 -0.0774227 -0.0255937 -0.2894103 -0.1186092 -0.0046013
893 0.0049078 49.6503497 0.0365136 0.0081068 0.2961560 0.1488960 -0.0070816
894 0.0331401 48.2517483 0.1614998 0.0124778 0.2669579 0.3019152 0.0047158
895 -0.0403147 50.3496503 0.1082191 0.0387528 -0.0078389 0.0786459 0.0567617
896 -0.0116884 49.6503497 -0.3006107 -0.0132823 -0.3940986 -0.3036915 -0.0401830
897 -0.0500927 50.3496503 0.0916239 -0.0310733 0.0271696 0.0153182 -0.0135273
898 0.0259092 49.6503497 0.1945650 0.0571872 0.3776561 0.2859012 0.0326532
899 0.0008654 51.0489510 0.0218925 -0.0192078 0.0708952 0.1682132 -0.0581684
900 -0.0018832 48.9510490 -0.0204249 -0.0484489 0.0359717 0.0852403 -0.0324137
901 -0.0206212 48.9510490 0.0633890 -0.0209847 0.0343478 0.0373152 0.0037546
902 -0.0184403 50.3496503 0.2116113 0.0491135 0.3431247 0.2078206 -0.0607814
903 -0.0733710 49.6503497 -0.0678877 -0.0523098 -0.1801583 -0.3113368 0.0353113
904 0.0183597 51.0489510 0.0605112 0.0356092 0.2023642 0.1398483 0.0010237
905 0.0022283 51.0489510 0.1462045 0.0203940 0.4156032 0.0313022 0.0292594
906 0.0158790 48.2517483 0.0154286 0.0335542 0.0295903 -0.0274642 0.0803960
907 -0.0025485 50.3496503 0.1776435 0.0679594 0.1826796 0.3101651 -0.0297909
908 0.0485315 51.0489510 0.0371147 0.0286508 0.1786446 0.1298359 0.0667387
909 0.0480233 48.9510490 0.0737241 0.0934692 0.2309092 0.2628266 0.0299836
910 0.0141736 51.0489510 -0.1430865 -0.0070575 -0.1150470 -0.0279556 -0.0160640
911 0.0064889 50.3496503 -0.0150306 -0.0318913 -0.0082666 -0.0922488 0.0509626
912 -0.0386007 48.2517483 -0.0676170 0.0361702 0.1342894 -0.0572322 -0.0562174
913 0.0054252 49.6503497 0.0512836 -0.0173043 0.2258405 0.0726651 -0.0417741
914 0.0636240 47.5524476 0.0689406 -0.0038067 0.1005633 -0.0705065 0.0876867
915 0.0673300 49.6503497 0.1123157 0.0069320 0.2408448 -0.0168721 -0.1262230
916 0.0010513 50.3496503 0.2067294 0.0193229 0.4898329 0.1672753 -0.0405365
917 0.0612323 49.6503497 -0.1868893 -0.0826595 -0.2470737 -0.0461300 0.0037837
918 0.0353244 50.3496503 -0.0051718 0.0261699 0.0533132 -0.0276355 0.0067185
919 0.0006535 48.9510490 -0.0014866 -0.0097456 0.0834802 0.0849249 0.0133726
920 0.0071286 49.6503497 0.0816137 -0.0175679 -0.2185365 -0.2743637 0.0274145
921 0.0363639 51.7482517 -0.1769563 -0.0650211 0.0170342 -0.1236463 0.0408357
922 0.0152904 49.6503497 -0.0808329 -0.0660789 0.1841956 0.1051409 -0.0239951
923 0.0625035 51.0489510 0.1379704 0.0187820 0.3051078 0.3385522 0.0144762
924 0.0202256 48.9510490 -0.0161604 -0.0286538 -0.0835471 -0.1302094 -0.0303133
925 -0.0360612 49.6503497 -0.0601285 -0.0382311 0.0394495 -0.0557504 0.0075243
926 -0.0345071 51.0489510 -0.2988991 -0.0767485 -0.5743578 -0.5751692 0.0405712
927 0.0390199 50.3496503 -0.0417645 -0.0046160 0.0002385 -0.0753553 -0.0157315
928 -0.0006182 51.0489510 -0.0300174 0.0317350 0.1023929 -0.0466670 0.0214831
929 -0.0003697 50.3496503 0.0150952 0.0865089 0.0606117 0.1443806 0.0170124
930 0.1023556 50.3496503 0.0572830 -0.0005261 -0.1790750 -0.0857812 -0.0430895
931 0.0409867 49.6503497 -0.0943677 0.0275663 -0.1148614 -0.1599648 -0.0397313
932 0.0048139 51.7482517 0.1735543 0.0827680 0.0325687 0.3222361 0.0321178
933 0.0201803 48.2517483 -0.1586737 -0.0384372 -0.3071802 -0.4133091 -0.0227981
934 -0.0111020 50.3496503 -0.0168061 0.0538855 0.0390437 0.0979241 0.0464766
935 -0.0057172 51.0489510 0.0024976 0.0279105 0.1374682 -0.0105750 -0.0473239
936 -0.0751940 51.7482517 -0.1606518 -0.0606222 -0.3227900 -0.3756805 0.0224155
937 -0.0289858 51.0489510 -0.1366234 -0.0708133 -0.0788282 -0.2301512 0.0163547
938 0.0010706 49.6503497 0.1890338 0.0059942 0.1478813 0.2860477 0.0009606
939 -0.0026081 48.9510490 0.1233789 -0.0177569 -0.0350718 0.0847539 0.0322970
940 0.0170231 50.3496503 0.1917036 0.0725175 0.3567248 0.3644792 0.0091971
941 0.0169180 49.6503497 -0.1007966 -0.0137100 -0.1765451 -0.1035140 -0.0470835
942 0.0230600 50.3496503 0.1562203 0.0043064 0.1370457 -0.0268423 -0.0031682
943 0.0994670 48.2517483 0.0442049 -0.0012538 -0.1301675 0.0231875 -0.0086554
944 0.0129419 48.9510490 -0.0701042 0.0015961 0.0499747 -0.0750373 0.0697668
945 -0.0675590 50.3496503 0.1937015 0.0316496 0.3483711 0.1938817 -0.0068971
946 0.0559301 50.3496503 0.0394040 0.0747893 0.0519688 0.1311684 -0.0089029
947 -0.0172706 50.3496503 -0.0333210 0.0034116 0.0430709 -0.0844430 -0.0199688
948 -0.0016721 48.9510490 -0.1939532 0.0228337 -0.2156866 -0.1739419 -0.0337368
949 0.0497577 49.6503497 -0.1330358 -0.0293232 -0.5324915 -0.3397149 -0.0027763
950 -0.0128413 49.6503497 -0.0220039 -0.0293826 0.0043883 0.0060414 -0.0234753
951 0.0781105 51.0489510 0.0586979 0.0690958 0.1483146 0.1634774 -0.0025405
952 0.0392341 48.9510490 -0.0300869 -0.0067334 0.0331285 0.0700407 0.0359063
953 -0.0293611 49.6503497 -0.3015430 -0.0714779 -0.4859565 -0.4587236 -0.0033492
954 -0.0223462 49.6503497 0.1718056 0.0852585 0.2554815 0.4308616 0.0102589
955 0.0013636 50.3496503 0.0979508 -0.0594791 0.1592077 -0.0501548 -0.0098806
956 -0.0479721 49.6503497 0.0033589 0.0241313 0.0486021 0.1194806 -0.0278474
957 0.0240575 48.9510490 0.1489010 -0.0338917 0.2577262 0.0949695 0.0418430
958 -0.0332825 50.3496503 -0.0769271 0.0183361 0.0977011 0.0131256 0.0333183
959 -0.0486222 50.3496503 0.1147866 0.0305487 0.1916700 0.2859311 0.0719137
960 -0.0011384 49.6503497 0.1728266 0.0510794 0.2672965 0.2201161 -0.0670600
961 -0.0177299 49.6503497 0.0287507 -0.0412154 -0.3280662 -0.0887074 0.0284968
962 0.0067739 48.9510490 0.1817854 0.0181501 -0.0616122 0.1325232 0.0024566
963 0.0168179 50.3496503 0.0807063 0.1123956 0.2348565 0.1966280 -0.0408827
964 0.0275426 50.3496503 -0.1071740 -0.0156481 -0.1582005 -0.1267607 -0.0671343
965 -0.0001779 51.0489510 -0.0787675 0.0128297 -0.2585304 -0.1546188 0.0208723
966 0.0865884 50.3496503 0.0691263 -0.0863181 -0.0625753 0.0993806 -0.0409775
967 0.0122209 50.3496503 -0.2069050 0.0078795 -0.1734245 -0.3282502 0.0198168
968 -0.0022974 51.0489510 0.0276825 0.0274857 -0.0755395 -0.1403246 -0.0425064
969 -0.0040632 51.7482517 0.1118416 0.0487415 0.2523350 0.2905984 -0.0078117
970 0.0128646 48.9510490 -0.1853768 -0.0282327 -0.3110797 -0.2057222 0.0349265
971 0.0448987 51.7482517 -0.1901658 -0.0002632 -0.1842078 -0.1714252 -0.0930677
972 0.0100491 49.6503497 0.1294986 0.0364052 0.4571464 0.3226322 0.0161343
973 0.0528602 49.6503497 0.0166854 0.0056775 0.0929362 0.0539924 -0.1090932
974 0.0298760 48.9510490 -0.1186033 -0.0095432 0.0812838 0.1451855 -0.0817342
975 0.0436550 50.3496503 -0.0106188 0.0176811 0.0519072 0.1593789 0.0400601
976 0.0256532 48.2517483 -0.1694116 -0.0498720 -0.2387286 -0.1822221 -0.0172994
977 0.0631781 49.6503497 0.0844053 -0.0037721 0.1200250 0.1868568 0.1182328
978 -0.0752278 51.7482517 0.4115791 0.1181418 0.7573669 0.4270610 -0.0088603
979 0.0509130 48.2517483 0.1408184 -0.0432801 0.1595100 0.2988694 -0.0269243
980 0.1063362 50.3496503 0.2659108 0.0636986 0.1978993 0.2440075 -0.0169955
981 0.0315589 51.0489510 0.0067182 -0.0655658 -0.2484106 -0.1839602 -0.0443854
982 -0.0072877 47.5524476 -0.0388370 0.0253817 0.2497142 0.1328759 -0.0346995
983 0.0179997 50.3496503 0.1158952 0.0226343 0.0146918 0.1911575 0.0457536
984 0.0101977 49.6503497 0.1331817 0.0154008 0.1654678 0.1184664 -0.0536006
985 0.0277483 50.3496503 0.1456412 -0.0131635 0.0278438 0.1390198 0.0082463
986 0.0147640 48.9510490 0.1190844 0.0335445 0.0278639 0.1472453 -0.0033100
987 0.0972842 50.3496503 -0.0179767 -0.0019923 -0.1849552 -0.2141879 0.0361293
988 0.0663270 50.3496503 0.1816492 -0.0233880 0.2727353 0.3425876 0.0258624
989 -0.0642688 50.3496503 -0.1203943 0.0531106 -0.4170025 -0.1419400 -0.0333278
990 -0.0201053 51.0489510 -0.0822920 0.0164816 -0.1375373 -0.0886486 -0.0422048
991 0.0434246 49.6503497 -0.0588758 0.0250643 0.1193850 0.0058732 0.0518089
992 -0.0315646 48.9510490 0.2751655 0.0260185 0.3183897 0.3519277 0.0310447
993 -0.0370498 49.6503497 0.2100237 0.0245983 0.1575385 0.0676931 0.0453307
994 -0.0192611 50.3496503 0.0604919 0.0243355 0.0237758 0.1144456 0.0008609
995 0.0170214 48.9510490 -0.0991927 0.0111965 -0.1190297 0.0723465 0.0402431
996 -0.0108432 48.9510490 -0.1963988 -0.0607392 -0.3822621 -0.2576748 -0.1107409
997 -0.0175495 49.6503497 -0.2140914 -0.0172516 -0.4138611 -0.3041037 -0.0537917
998 0.0202414 48.9510490 -0.0265353 -0.0753741 -0.3853273 -0.2964719 0.0281157
999 0.0021063 48.2517483 -0.1200093 0.0465339 -0.0208509 -0.0026463 0.0020525
```

</details>
