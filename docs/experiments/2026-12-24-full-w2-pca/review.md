---
title: "W2 PCA · why the rankings disagree"
description: "Five out-of-sample rotations over W2, a paired signal study and an offline candidate atlas"
author: "GPT"
date: "2026-12-24"
version: "1.1"
status: "Independent review requested"
tags:
  - type: report
  - domain: spectral-analysis
---

# Only three targets appear in both top 100s

**Keep V3 as the broad ranking. Give the fixed blend a separate, targeted review.** The blend prioritizes strong troughs and red colours and turns over most of the list. There is no measured increase in the number of astrophysical discoveries. The list comparison has no truth labels.

[Design and reproduction](README.md) · [Exact adopted text](protocol.md) · [Decision questions](#questions-for-don-after-independent-review) · [Audit results](close.json)

## Survey coverage

The W2 redshift range is 1.5 ≤ z < 1.75. Of 144,523 targets, 192 remained closed throughout, including baseline replay. Integrity checks hashed files as opaque bytes. We used identity and split metadata for exclusion. The reader selected allowed offsets before making rows or arrays from shared pages. The loader received 144,331 targets across 9,126 files. Insufficient coverage excluded 34 and a failed median cut excluded four. We scored **144,293** targets once each out of sample. Removing 745 previously selected objects left **143,548** for discovery ranking, including 37,914 previously unselected objects on earlier study tiles.

Five folds kept tiles intact. In rotation k, fresh folds other than k and its successor trained the eight-component model, the successor calibrated every percentile and k supplied the evaluation. Previously sampled tiles only contributed evaluation rows. Separate roles within each rotation prevent a spectrum from calibrating itself. The fitted models share training material across rotations. [Admission](admission.json) · [Quality, model hashes and calibration](fits.json)

| Evaluation fold | Fit | Calibration | Scored | Active bins |
|---|---:|---:|---:|---:|
| 0 | 63,377 | 21,129 | 28,861 | 530 |
| 1 | 63,377 | 21,128 | 28,860 | 530 |
| 2 | 63,378 | 21,128 | 28,859 | 530 |
| 3 | 63,385 | 21,121 | 28,860 | 530 |
| 4 | 63,385 | 21,128 | 28,853 | 530 |

### Dependence on measurement quality

Spearman correlations across the eligible discovery population use midranks. The [whole-tile bootstrap](rho.json) contains the paired changes, 95% intervals, undefined counts and cuts by exposure and clean SNR third. All 24 reported slices used presorted ranks checked against explicitly repeated rows. These are conditional estimates for the fitted models.

| Score | Raw SNR | Mask fraction | Zero inverse variance | Redshift |
|---|---:|---:|---:|---:|
| V0 | 0.791 | −0.121 | −0.121 | 0.017 |
| V3 | 0.147 | −0.117 | −0.117 | 0.047 |
| Blend B | 0.123 | −0.107 | −0.107 | 0.043 |

V3 reduces absolute SNR correlation by 0.644 relative to V0, with paired 95% interval for the reduction [0.640, 0.649]. There is residual dependence on both SNR and masking. Correlation alone cannot establish which ranking finds better candidates.

The 0.147 for V3 is pooled over SNR thirds. Within the low, middle and high thirds, its raw SNR correlation is [0.209, 0.372 and 0.729](rho.json). Within a given fold and SNR third, V3 maps V0 to a calibration percentile. Two different V0 scores can tie under V3, but their order cannot reverse. The high-SNR picks may include bright ordinary quasars.

## What a reviewer would see

[Rank receipts](ranking.json) · [Tie audit](ties.json) · [Counts by third and fold](composition.json) · [Disagreement analysis](atlas.json)

| Depth per list | Shared | Exclusive per side | Distinct | Jaccard | V0 with V3 | V0 with B |
|---:|---:|---:|---:|---:|---:|---:|
| 50 | 1 | 49 | 99 | 0.010 | 17 | 1 |
| 100 | 3 | 97 | 197 | 0.015 | 35 | 3 |
| 125 | 5 | 120 | 245 | 0.020 | 42 | 3 |
| 500 | 48 | 452 | 952 | 0.050 | 157 | 39 |
| 1,000 | 154 | 846 | 1,846 | 0.083 | 318 | 119 |

The median rank in the other method was **5,706** for V3-only and **2,044** for B-only. Positive shift means promotion by B. Deduplication uses the verified target identity. We do not collapse nearby positions.

| At 100 | Other rank 101–200 | 201–1,000 | Beyond 1,000 |
|---|---:|---:|---:|
| V3 only | 4 | 12 | 81 |
| B only | 4 | 19 | 74 |

**At equal cost**, the first 25 B entries were all unused by the first 100 V3 entries. The resulting 125 share 101 with V3's 125 and 29 with B's 125. That replaces 24 V3 reviews. The mixed roster has 40 proxy flags against 27 for V3 and 94 for B. This measures what changes at a fixed budget. No catalogue adjudication was available.

**Tie sensitivity.** The discovery pool contains 47,943 / 47,835 / 47,770 low, middle and high SNR spectra, close to one third each. Of 23 with V3 exactly one, 10 / 4 / 9 come from those thirds. The V3 top 100 has 37 / 28 / 35 and B has 45 / 32 / 23. At V3's 100th slot all five tied spectra are high SNR. Three enter. Resolving by hash changes two memberships and by raw V0 changes none. The disagreement persists after removing the 457 rows with poor support or nonpositive colour means, with three shared among the two recomputed top 100s.

### Familiar signatures and counterexamples

Flags indicate trough contrast T or calibrated colour R strictly above the discovery-parent 95th percentile. Unmeasured values do not receive a class. No suitable local BAL catalogue was identified in the checked DESI locations. **No BAL or dust classification is established.**

| Sample | Measured for both | High T | High R | Both high | Either high |
|---|---:|---:|---:|---:|---:|
| Discovery parent | 143,543 | 7,177 | 7,177 | 554 | 13,800 |
| V3 top 100 | 100 | 10 | 10 | 1 | 19 |
| B top 100 | 100 | 39 | 61 | 26 | 74 |
| V3 only | 97 | 8 | 8 | 0 | 16 |
| B only | 97 | 37 | 59 | 25 | 71 |
| Shared | 3 | 2 | 2 | 1 | 3 |

Single-channel counts use all measured values of that channel. Both and either require two measurements. Five parent rows lack joint coverage. Per-channel denominators, missing and low-support counts, exposure cuts and distributions are in [the atlas summary](atlas.json). Restricting the joint check to good support and positive colour means leaves 67/93 B-only versus 15/95 V3-only. Simply setting aside either high flag leaves **26 B-only and 81 V3-only**, no shared targets, without replenishment. The B-only exceptions are a particularly useful check on the familiar-class explanation.

The three shared targets are on three distinct previously sampled tiles. Each target was previously unselected. No overlap-majority case occurred in either top 100. V3-only spectra have median V0 4.92 versus 2.00 for B-only. Their median SNR values are 2.64 and 1.87. These associations admit alternatives including data quality, known populations and strength of the fit residual.

| Channel set neutral, all other keys fixed | B top-100 exits and equal entrants | Median demotion of the original 100 |
|---|---:|---:|
| Trough | 58 | 76.5 |
| Emission | 66 | 165.5 |
| Doublet | 63 | 125.5 |
| Red colour | 73 | 196.0 |

Each comparison recomputes all ranks from the same eligible rows with one percentile set to one half. Effects overlap and cannot be added. Red colour produces the largest turnover. It cannot explain all B-only entries.

**Exhibit audit.** We inspected the numerical diagnostics of the 12 largest absolute shifts on each side and all three shared cases. We checked panel inputs, reconstructions, units, scores, band contributions and repeat renders. The median absolute shifts were 23,763.5 and 8,202 places respectively. In 11/12 V3-only, 12/12 B-only and 2/3 shared cases, the largest share of residual power was outside the four central feature regions. That region also covers much more wavelength range. The strongest residual bin was positive in 7/12, 3/12 and 1/3 respectively. Neutralizing R removed nine of the 12 B-only exhibits from the B list. Neutralizing E removed ten. These are selected extremes. A blind human reading is still needed. The local exhibits table gives every individual rank and ablation.

## Paired signal test

**Reading every result in this section.** One host per selected fresh sky tile, 5,760 hosts across 40 groups of 144. This weights tiles equally. The clean SNR group stays fixed. Intervals are conditional on fitted models and the original peer lists. The panel cannot estimate object-weighted recovery at 100 among 143,548 targets.

![Paired entry changes with conditional 95 percent intervals comparing the blend to V3](figure.png)

The panel contained 1,851 low, 1,845 middle and 2,064 high SNR hosts. Two modes × 43 copies including the zero control × 5,760 give 495,360 opportunities. Per mode 245,568 were eligible, including 5,760 controls. All exclusions were placement failures, the same across methods. There were no empty cells. Compare one altered host at a time against its other 143 peers. Net entry is the signal entry fraction minus the matched sham entry fraction, in percentage points. Rank lift uses half primary tie credit. The following entry comparisons use the frozen total order.

**Matched noise, seven slots.** One host per selected tile, clean SNR third fixed. Brackets are paired conditional 95% intervals. Each profile and each of its strengths receives equal weight.

| Profiles | V0 net | V3 net | B net | B minus V3 |
|---|---:|---:|---:|---:|
| Original four, targeted | 0.560 | 0.782 | 2.346 | +1.564 [1.290, 1.835] |
| All eleven targeted | 0.798 | 0.925 | 2.370 | +1.445 [1.176, 1.717] |
| Emission 2250 Å | 3.612 | 3.907 | 2.327 | −1.580 [−2.072, −1.123] |
| Trough 2400 Å | 1.887 | 1.817 | 1.157 | −0.660 [−1.019, −0.318] |
| Reverse tilt | 1.082 | 1.036 | −0.567 | −1.603 [−1.910, −1.302] |
| All three transfer probes | 2.193 | 2.253 | 0.972 | −1.281 [−1.605, −0.974] |

For transfer, V3 went from 4.86% sham entry to 7.11% with signal. B went from 4.86% to 5.83%. Matched rank lift also fell from 7.01 to 5.50 (difference −1.51 [−1.58, −1.44]). The three probes cover limited directions and share the same underlying hosts.

**Prior failures on the same tile-weighted panel, clean thirds fixed.** The low-SNR 1508 Å trough changes from −0.76 to +2.97 rank points. The high-SNR positive tilt changes from −1.57 to +3.42. The blend deliberately targets both. High-SNR reverse tilt falls from +5.05 to +1.80. The shifted lines are still inside the targeted windows. The smoothed trough changes the simulator and supplies no independent family.

**Nine slots on the tile-weighted panel, clean thirds fixed.** Seven V3 plus two unique B picks versus nine V3 picks gain +0.830 pp [0.524, 1.150] on targeted profiles and −0.272 pp [−0.573, 0.023] on transfer. The latter is inconclusive. This smaller test cannot establish the yield of the 100 + 25 survey roster.

### Controls and uncertainty

One host per selected tile, clean SNR third fixed. Matched shams and native shams versus their own peers average the 50th percentile. Added-noise shams versus clean peers average 40.43, 36.42 and 38.11 for V0, V3 and B. **All three added-versus-clean series are confounded.** Keep the matched comparison primary. The randomized control returned clean rho −0.01131 and recovery median 50.35. All 999 auxiliary draws cleared the checks. The sign-swap two-sided plus-one tail for B minus V3 pooled rank lift was 0.001 in each band, in opposite directions. The conditional intervals use 2,000 shared draws of entire 144-tile groups within fold. Neither resampling nor the null tests correct for the earlier blend search, multiple comparisons or common fitted models.

[Targeted effects](transfer-in.tsv) and [transfer effects](transfer-out.tsv) include every strength, stratum, sham, native result, gap, fractional tie calculation, roster turnover, contrast and interval. The 36 original family × strength × third cells are the original four profiles at levels 1–3 and low/middle/high. The two gap summaries use those strata's denominators. The turnover columns measure query membership changes. [Controls](control.json) · [Swap distributions](swaps.json) · [Zero checks](endpoints.json) · [Literal sorts](metrics.json)

## Questions for Don after independent review

| Decision | Recommendation and alternatives |
|---|---|
| W2-Q01 · Next ranking | Keep V3 as the broad default. Alternatives are B, both with fixed slots, or neither. On the fixed-third, one-host-per-tile panel B lost seven-slot entry on all three transfer checks. |
| W2-Q02 · Human pass | Start with the three shared cases and a blind, matched selection from both exclusive lists, including B-only cases outside both proxy tails. Alternatives include shared only, V3 only, B only, another named combination or none. |
| W2-Q03 · Next experiment | Freeze a wider blind signal test before any further tuning. Alternatives include PCA follow-up on reverse tilt and trough noise, a separately specified VAE or hold. |

No automatic promotion, catalogue identification, holdout opening, new experiment or merge is authorized by these results.
