<!--
---
title: "Frozen W2 comparison plan"
description: "Frozen W2 comparison plan in the DESI W2 scoring study"
author: "GPT"
date: "2026-12-24"
version: "1.0"
status: "For review"
tags:
  - type: specification
  - domain: anomaly-detection
---
-->

# Frozen W2 comparison plan

## Inputs and independence

Use only the Gate 0 development export with SHA-256 `ce17c9d7bad843cc593e080906eeda8fad28c9c2ae4e205d19e654b346e4a9b6`. Stop on drift. No selection, reference or corpus path is accepted by the later analysis. Fixed 576 spectra on 543 tiles. Order tiles by decreasing size, then ascending SHA-256 of UTF-8 `20261005:<tile_id>`. Minimize assigned rows, then tile count, then fold ID. Require 144 rows per fold and 135, 136, 136, 136 tiles. Use the other three folds for fitting. Within them rotate one fold as calibration and fit PCA on the other two. Each calibration residual is therefore out of sample. Leave entire tiles intact. Save row assignments, inner and outer parameters and out-of-fold scores on ML01.

Use NumPy default_rng (PCG64). Independent streams use integer seeds. The primary is the added-noise trial against the matched zero-signal reference. Also report it against the original clean reference and report the native-noise trial against the clean reference. Do not inspect comparative results until the control has passed.

## Scorers

All methods use the original median normalization, 80% coverage rule, training-based active bins, median filling, eight components, inverse-variance weighted coefficient fit and unmodified V0 mean weighted square residual. Verify this score independently to 1e-12 absolute and relative tolerance. Treat nonfinite scores or an excluded original host as a failed run. Refit the projection, never the basis, for each copy.

- V1 uses a common squared fractional floor. On valid calibration pixels regress excess squared residual (residual squared minus inverse weight) on squared prediction through zero, with ordinary least squares. Clip the slope at zero and take its square root. Add the squared product of this floor and the prediction to each measurement variance.
- V2 takes the mean excess squared residual by bin, clipping it at zero. Require 32 valid calibration pixels per bin, otherwise use the pooled nonnegative mean excess. Save support counts.
- V3 uses the inner V0 empirical CDF by clean SNR tercile. Set edges to linear one-third and two-thirds training quantiles, assigning ties to the higher group. Stop if any calibration group has fewer than 32 rows. Use (count below + half ties) divided by group size, with no extrapolation. Fix the clean SNR stratum across all copies.
- C0 is described below. It cannot win.

Use 10% relative tolerance on known synthetic fractional and excess-variance values. Require rejection of a zero or reversed floor on positive, controlled fixtures.

## Signals and uncertainty

For every host and each family use strengths zero, weak, medium and strong in the order below. No resampling for failed placements. Define the original median valid flux as the continuum scale. Evaluate shapes on the 4 Å rest grid using 32 equally spaced sub-bin midpoints. Average before applying to valid bins only. Gaussian widths are standard deviations.

| Family | Profile | Nonzero strengths |
|---|---|---|
| Trough | Multiply by one minus depth times a Gaussian at 1508 Å, width 14 Å | 0.10, 0.25, 0.50 |
| Emission | Add an enhanced C III] component at 1909 Å, width 12 Å, in continuum units | 0.15, 0.40, 0.80 |
| Doublet | Multiply by one minus depth times the sum of two Gaussians at 2796 and 2803 Å, widths 1.6 Å, ratio 1 to 0.7 | 0.20, 0.45, 0.75 |
| Slope | Multiply by 1 + strength × (wavelength − 2500)/1060 | 0.04, 0.10, 0.20 |

Require at least one supported bin within 1.5 widths of each broad center, a valid bin containing each doublet center, or for slope at least one valid bin on each side of 2500 Å. Require normalization and finite projections for both copies. A failed placement stays visible in the denominator and is excluded identically for all methods, including C0, in that condition. Other hosts remain in the clean and sham reference pools. Report counts by cell. Zero strength must reproduce its sham exactly.

Perturb the existing rebinned flux before normalization. In the added-noise mode share one Gaussian draw (seed 20261006, host-major array, standard deviation 1/sqrt(ivar) on valid bins) across each host’s sham, strengths and families. Halve inverse variance there, retain zero weights and preserve masks. Keep native inputs and weights unchanged for native shams. Test noise propagation on synthetic data. Flag a mean sham percentile outside 45–55 against clean peers, by scorer and mode, as a confounder.

## Endpoints

Report out-of-fold Spearman correlations with raw SNR proxy, masked fraction and zero-ivar fraction, using midranks. Higher score means more anomalous. For each copy compute 100 times its peer midrank fraction (half credit for ties) in the same outer fold, excluding all multiplicities of the host. Report mean signal and sham percentiles, paired lift, lift minus V0 lift by clean SNR group and high minus low lift gap. Retain the paired change in absolute gap versus V0. Keep zero-amplitude checks and report all strengths. Summarize each group over nonzero cells with equal family and strength weights. Use the same summaries for native and added noise.

Require lower absolute SNR dependence and evidence of improved low-SNR lift or a narrower absolute gap. For a recommendation the paired 95% interval must favor lower absolute rho, either low-SNR gain or absolute gap improvement, and rule out losses greater than two percentile points in each primary pooled tercile. Check individual families, native trials and zero controls for contrary evidence. Two points is a proposed practical margin for this development screen. Report no winner when evidence is ambiguous. No automatic promotion.

## Controls and uncertainty

Within each fold permute clean V0 scores for the SNR control using seed 20261007. For each nonzero cell, permute the combined V0 reference and signal scores over their labels, retain reference size, exclude the host and recompute ranks. Apply the same permutation indices to the sham comparison. For the primary matched reference pool use seed 20261008, in table order, strength then fold. Use separate seeds 20261009 (added vs clean) and 20261010 (native). C0 zero uses a shared draw for both copies.

Stop if absolute C0 SNR rho exceeds 0.10 or the primary pooled C0 median percentile lies outside 45–55 inclusive. Give hosts equal weight within cell, cells equal weight, taking the midpoint at an exact half-mass split. Show all 999 auxiliary trials using seeds 20261007 and 20261008 plus 100 times trial index 1 through 999. Record every pair of null statistics. Never replace the primary draw.

Save a second null distribution for each primary method’s equal-cell pooled lift under 999 signal/sham swaps by tile (seed 20261011), one sign per tile shared across families, rows and methods. Use fixed peer pools and report the two-sided absolute tail with a plus-one correction. This is a conditional diagnostic.

Resample whole tiles with replacement independently within folds for 2,000 draws (seed 20261012, sorted tile identities within each fold). Keep each tile’s rows, fitted parameters, copied inputs, random assignments and paired comparisons together. Recompute weighted peer ranks, statistics, correlations and paired contrasts. Use percentile intervals at 2.5% and 97.5% with linear interpolation. Record undefined draws. Include intervals for scientific estimates including the primary control median. Counts, fitted parameters and simulation checks are audit evidence. Intervals condition on fitted folds and do not address population shift or multiplicity.
