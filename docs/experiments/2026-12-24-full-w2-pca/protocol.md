---
title: "DESI QSO 02 · Full W2 PCA, two rankings and a disagreement atlas"
description: "Score every permitted W2 target once out of sample, compare V3 and the fixed spectral blend, and show what each brings to one review list."
author: "GPT, for Don and Claude"
date: "2026-12-24"
version: "0.2"
status: "Proposed for decision"
tags: [type/specification, domain/astronomy, domain/anomaly-detection]
---

# DESI QSO 02 · Full W2 PCA and candidate review

**Proposal only.** No execution order. [ACT-20261224-1d1e2b](https://docs.google.com/spreadsheets/d/1rIkhbqpWu_EUUSDP_Bnfg95ILjLrT62aPMahapPeaNY/edit#gid=1578348800&range=A571:K571) settled SC-Q01–03. Carry V3 alongside V0, fix its top-tail ties first, keep the paired benchmark and use PCA before a VAE. [PR 6](https://github.com/radioastronomyio/desi-qso-anomaly-detection/pull/6) merged at `e7abcd3ef76a6d5fb39ff51bbe16143ad1a40d14` with its branch retained. Don requested a design adding the exploratory blend, deduplication and examination of disagreements. Adoption and dispatch remain separate.

**Deliverable.** One coverage ledger for the entire W2 population, two lists over the same eligible targets, their exact union, a candidate atlas and a matched-budget comparison. The two search rankings are V3 and the frozen spectral blend. Keep raw V0 as the audit comparator for every score. Answer what changes near the top, what drives the changes, and whether supplementing V3 earns its review cost. An unusual spectrum is a candidate for inspection. No discovery or production selection follows automatically.

**Revision 0.2.** Addresses [Claude’s R1 and A1–A4](/opt/agents/repos/cluster-coordination-office/rooms/2026-12-24-astronomy-2027-dqad-02-claude.md). Separate tests for signals the blend explicitly targets from tests of transfer. Count possible known classes and quantify who wins ties. [Timing evidence](/opt/agents/repos/cluster-coordination-office/rooms/evidence/2026-12-24-astronomy-2027-dqad-02-v02-gpt/README.md) is from generated data and the earlier run. No new W2 outcomes informed this design.

## Contracts and decisions to freeze

- The [original window decision](https://docs.google.com/spreadsheets/d/1rIkhbqpWu_EUUSDP_Bnfg95ILjLrT62aPMahapPeaNY/edit#gid=1578348800&range=A4:K4) gives W2 at 1.5 ≤ z < 1.75. Preserve [Spec 01](/opt/agents/repos/spec/2026-10/2026-10-05-dqad-spec-01-w2-snr-aware-scoring.md), its [baseline](https://github.com/radioastronomyio/desi-qso-anomaly-detection/blob/cd6de8515050580bd5f5240922d2ae46fe58eff5/docs/experiments/2026-10-05-w2-scoring/baseline.md), [plan](https://github.com/radioastronomyio/desi-qso-anomaly-detection/blob/cd6de8515050580bd5f5240922d2ae46fe58eff5/docs/experiments/2026-10-05-w2-scoring/plan.md), [results](https://github.com/radioastronomyio/desi-qso-anomaly-detection/blob/cd6de8515050580bd5f5240922d2ae46fe58eff5/docs/experiments/2026-10-05-w2-scoring/review.md) and [Claude’s F1–F4](/opt/agents/repos/cluster-coordination-office/rooms/2026-12-24-astronomy-2027-dqad-w2-pr6-claude.md).
- [Design packet](/opt/agents/repos/cluster-coordination-office/rooms/evidence/2026-12-24-astronomy-2027-dqad-02-gpt/README.md) contains the measured metadata schedule, planning fixtures, checksums and [sensitivity evidence](/opt/agents/repos/cluster-coordination-office/rooms/evidence/2026-12-24-astronomy-2027-dqad-02-gpt/sensitivity/README.md). The 576-host follow-up was exploratory. Its best blend was chosen after looking at nine mixtures. Keep it fixed for this test. Report the reverse tilt and out-of-band losses as prominently as the two intended gains.
- Keep the original **192 W2 holdout targets closed**. The only selection-file access is for opaque integrity and column-restricted identity, tile and split checks. Never request, materialize as a spectrum, normalize, fit, calibrate, score, inject, plot, rank or export a protected target. No replay. No selection regeneration. No survey-wide release, VAE, feature search, network catalogue queries or follow-up observations.
- Under [ACT-20261224-c18b1d](https://docs.google.com/spreadsheets/d/1rIkhbqpWu_EUUSDP_Bnfg95ILjLrT62aPMahapPeaNY/edit#gid=1578348800&range=A586:K586), the executor presents the setup to Don and records his answers before dispatch. The proposed order uses five tile rotations, V3 and the fixed blend with V0 for audit, 40 groups of 144, top 100 per path and a matched 125-target simulation. These choices set work and review budgets. Revise dependent counts and fixtures before execution if any change.

## Gate 0 · Fix F1 and freeze the run contract

Check live main contains the stated merge and the relevant loader, V0, V3 and scoring contracts match the reviewed implementation. Reconcile any material drift before work. Verify the order, authoring and execution paths, capacity, input hashes, versions, existing tests and a clean spec branch. Use the Spec 01 chat workflow on ml01a and ML01. A later order names the builder. Do not reuse the PR 6 branch or write into earlier run folders.

**Implement the tail and identity tests before scoring any real target.** Let U(v) be the empirical mid-CDF in the appropriate calibration group, exactly (2 × number below + number equal) / (2 × count). No extrapolation. A maximum shared by calibration rows gets half credit for ties. A value strictly above all of them gets 1.

| Ranking | Primary key, descending | Further keys, in order |
|---|---|---|
| V0 comparator | V0 | H, uid |
| V3 | U(V0) | Z descending, V0 descending, H, uid |
| Blend | B | V3 descending, Z descending, V0 descending, H, uid |

Z = (V0 − median calibration V0) / (Q75 − Q25) in the same fold and SNR group. Use float64 and linear quantiles. A nonpositive or nonfinite IQR makes this calibration unusable. Report and stop before ranking. H is ascending SHA-256 of the exact UTF-8 row_uid, then ascending row_uid on collision. Use integer counts and exact rational comparison for CDF and blend ties, including an exact reference comparator for any optimized implementation. Store counts and components for replay. Display rounding never determines order.

Within a fold and SNR third, a strictly larger V0 must rank ahead under V3 even on a saturated plateau. Z only separates equal primary values. Across strata this is an explicit convention, not a measured tail probability. For each fold and stratum report V3 saturation at 1. For each ranking report the largest tie, distinct values and number tied across each review boundary. Recompute membership for ties resolved by H alone and by V0 then H for V3, holding the blend primary key fixed and applying the corresponding tie convention to its V3 secondary key. Show actual entrants and exits. Never claim that a unique order restores statistical resolution.

**Who benefits from ties (A2).** On the discovery pool report counts and shares by SNR third, overall and by evaluation fold, for the pool, the U = 1 plateau, the full primary tie group crossing each K, and each top-K list at 50, 100, 125, 500 and 1,000. Include zero counts and mark undefined fractions. Show percentage-point differences from one third and from the actual eligible shares. Tabulate how many in each tied group made the cut under each tie rule and how many switched. Include ties below 1. Do the same for the score-only exposure subset with its own denominator. Keep the denominators visible. The plateau size is an observation to make, never a quota.

Validation

- [ ] Reproduce [synthetic fixtures](/opt/agents/repos/cluster-coordination-office/rooms/evidence/2026-12-24-astronomy-2027-dqad-02-gpt/fixtures.py), including strict within-group order beyond the calibration maximum, equal residuals, different scales, repeated reference values and input reversal. Test lost precision, a cutoff bisecting a plateau, a zero-IQR failure, order after shuffling shards and deliberate within-list duplicates.
- [ ] Freeze one immutable parameter manifest before inspecting scientific outcomes. Include code, input pins, fold algorithm, all seeds, thresholds, exclusions, scorer formulae, rank keys, budgets and tests. Preserve old experiments and pass their suite (219 tests at the reviewed head). Changes to inference after viewing outcomes require a new decision.
- [ ] Lock the 14 profile labels and comparison rules in Gate 4 with the plan. Test an empty plateau, an all-tie plateau, a cutoff tie below one and an unequal SNR mix. Reconcile stratum counts to memberships and recompute shares independently at Gate 3.

## Gate 1 · Account for every row and preserve tile separation

Use the ML01 manifest root `/mnt/nvme01/desidr1-manifest`, read-only corpus `/mnt/nvme01/desidr1-parquet-tiles/desi-qad`, and the original ML01 checkout `/opt/agents/repos/desi-qso-anomaly-detection/staging/2026-10-04-astra-loader-experiment/run-01`. Reproduce [census.json](/opt/agents/repos/cluster-coordination-office/rooms/evidence/2026-12-24-astronomy-2027-dqad-02-gpt/census.json) and [schedule.json](/opt/agents/repos/cluster-coordination-office/rooms/evidence/2026-12-24-astronomy-2027-dqad-02-gpt/schedule.json) using the two metadata scripts. Check all three manifest hashes, selection hashes and all 46 original file hashes, sizes and mtimes. Match the Spec 01 ordered inventory for 10,793 files, 115,994,008,603 bytes and SHA-256 `06414b09199c4ba824f6ac67db795440bfce1013f15187c3250687d9b7467d7d`. Keep before and after tables. File hashing authorizes no scientific read.

Use exact string row_uid and tile_id and int64 target_id. Require a bijection between target and row keys in the pinned manifest. Check each historical selection by both identifiers and tile. Build a deny set from the W2 split before requesting any spectrum. Reject a match by either key. Check the archive for mismatched or aliased identities. Keep the deny set out of ordinary artifacts. Its aggregate count and the selection digest suffice for coverage.

| Metadata universe | Rows | Treatment |
|---|---:|---|
| All W2 | 144,523 | Reconcile to protected count plus every admitted row |
| Protected reference | 192 | Baseline-only reservation stays closed |
| Admitted before quality | 144,331 | 9,126 tiles, exactly one processing outcome per host |
| Tiles absent from all three run-01 selections | 105,664 | 7,172 tiles eligible for rotating fit, calibration and evaluation |
| Other admitted rows on previously sampled tiles | 38,667 | Score only, including 3,362 siblings on 180 protected tiles |
| Previously selected among admitted | 745 | Visible in a separate historical comparison, excluded from new-candidate lists |
| Previously unselected among admitted | 143,586 | Discovery denominator before quality cuts |

The last two rows partition admitted targets independently of the fit split. W3 includes 170 W2 targets, one also in W2 training. Use the union by identity. Exclude **every** tile appearing in the W1, W2 or W3 selections from fitting, calibration and synthetic panels. Score permissible neighbors using models trained elsewhere. Flag exposure to a previously sampled tile and report those rows separately. A tile absent from run-01 is fresh relative to that experiment only. Keep one row per admitted target in the ledger, with either its scored record or its exclusion status. Coverage is 192 protected plus admitted exclusions plus scored targets, exactly 144,523.

Assign intact tiles separately in the two tile pools before quality filtering. Order by decreasing admitted row count, then ascending SHA-256 of UTF-8 `dqad02-fold-v1|<tile_id>`, then tile ID. Assign to the fold with fewest rows, then fewest tiles, then lowest zero-based index. Sort the combined map by exact tile string. Hash UTF-8 lines of tile ID, one tab, fold digit, LF. Expect `048e7d0e7506a9c1b259ca2e74f5f49359f2331e4e11925815b5e3981f136538`. Keep assignments fixed after exclusions.

| Evaluation fold | PCA training | Calibration | Evaluation on fresh tiles | Score only | Total evaluated before cuts |
|---|---:|---:|---:|---:|---:|
| 0 | 63398 | 21133 | 21133 | 7734 | 28867 |
| 1 | 63398 | 21133 | 21133 | 7734 | 28867 |
| 2 | 63398 | 21133 | 21133 | 7733 | 28866 |
| 3 | 63399 | 21132 | 21133 | 7733 | 28866 |
| 4 | 63399 | 21133 | 21132 | 7733 | 28865 |

For fold k, fit on fresh tiles from the three folds other than k and (k + 1) mod 5. Use that next fold of fresh tiles exclusively for calibration. Score both pools assigned to k. Each admitted target has just one evaluation assignment. A tile's other rotation roles must never influence its own fitted model or calibration. No final in-sample refit for ranking.

Validation

- [ ] Demonstrate exclusion with a planted protected identity, swapped target, changed tile, duplicate and leaked training tile. Fail before the corresponding spectrum loader call. Reversing input order must preserve the map.
- [ ] Intersect saved training, calibration and evaluation keys and tiles per rotation. Check disjointness within each rotation, 100% evaluation coverage across rotations and zero historical tiles in training or calibration.

## Gate 2 · Load once and fit five PCA models on ML01

Read by file and row group using the verified manifest contract. Physical decoding of shared Parquet pages can include unrelated records. Immediately take only allowed offsets before Python row conversion, logging, caching, scientific transforms or use. Never persist an unfiltered row group. Verify requested and returned target, redshift, offset, row length and file identity. A failed identity, structural or source-integrity check stops the run. Test that an unrequested neighbor on the same page never reaches a spectrum transform. Coordinate workers by distinct tiles. Use one immutable rebinned cache with a per-shard count, identity digest, checksum and completion receipt.

**Optional faster read.** After the same permitted-offset selection, Arrow arrays may feed the unchanged loader directly. Preserve dtypes and null semantics. First test artificial slices, nulls, mask bits and denied neighbors. Then compare with the established single-worker Python-row path for every selected row in the first 128 authorized tiles, in the frozen order. Check identities, offsets, redshifts, input values, quality dispositions, nuisance values, rebinned flux, inverse variance, support and flags exactly, including locations of missing values. Compare worker counts by identity. Record both times, bytes, counts and output digests. Cache a single verified copy per row. A representation mismatch confined to the optional conversion discards its output and falls back to the verified reference path after a clean parity check between reference worker counts. Identity, leakage, structural or source-integrity failures still stop. No timing result relaxes these checks.

Use the existing arm merge, mask and inverse-variance rules, rest-frame overlap integration and 530 bins between 1440 and 3560 Å at 4 Å spacing. Preserve the original raw SNR proxy, masked and zero-ivar fractions, overlap flags and redshift. Verify raw nuisance values against available metadata. Recompute missing sampled-only diagnostics from each admitted row. Use finite positive inverse variance and finite flux. Apply the original positive median and ≥80% coverage rule. Record exclusions for inadequate coverage, invalid median, nonfinite SNR, insufficient projection support or rank deficiency. No replacement or silent drop. Each excluded row has its attempted stage, flags and one primary reason in that order. Invalid calibration or unexpected nonfinite scoring is an error.

For each rotation use the unchanged eight-component, centered PCA with training-only active bins and median fill. Use the existing inverse-variance weighted coefficient projection for calibration and evaluation. Record active bins, centers, fill values, basis, singular values, training IDs and counts. V0 is the mean weighted square residual on valid active bins. Save nuisance sensitivities including the score omitting overlap bins. Never fit to an injection.

Estimate raw SNR tercile edges on the PCA training rows with linear quantiles and ties assigned upward. Compute V0 and spectral feature CDFs on the **separate calibration rows projected through that exact same basis**. Both V3 and the four feature percentiles use this calibration pool. This changes the inner-fit calibration of Spec 01 to address F3 and applies equally to both paths. Require at least 1,000 valid calibration values per fold, stratum and channel, and distinct ordered SNR edges. Report coverage, empirical CDF size, V0 quantiles, score distributions and saturation in calibration versus fresh evaluation per fold and stratum. Report residual SNR dependence within thirds and across thirds. This is a diagnostic of transfer, not a parameter-tuning pass.

Validation

- [ ] Compare each fitted artifact and evaluation it serves by digest. Repeat deterministic projection for 32 hash-selected targets per fold and every top-list member against the original score function with rtol and atol 1e−10. Compare reconstructions, masks and scores. Resolve any rank-changing discrepancy before publication.
- [ ] Fit and score counts reconcile after quality cuts. Show failures by fold, SNR, exposure and reason. Recompute all downstream ranks from saved scores in shuffled shard order, with identical membership and order.

## Gate 3 · Score both paths, independently verify the lists

V3 uses the above CDF of V0. Its changes within a group arise only from the tie rule. The second path uses the same projection and V3 plus fixed, directly measured spectral features from [channels.py](/opt/agents/repos/cluster-coordination-office/rooms/evidence/2026-12-24-astronomy-2027-dqad-02-gpt/sensitivity/channels.py) and [bank.py](/opt/agents/repos/cluster-coordination-office/rooms/evidence/2026-12-24-astronomy-2027-dqad-02-gpt/sensitivity/bank.py). Freeze the feature definitions even where the extra sensitivity is unwelcome. No per-spectrum choice of method, weight, sign or SNR bin.

Let M(a,b) be the unweighted mean of valid **rebinned** flux at bin centers in [a,b) in Å. Let s be the valid whole-spectrum median flux. A flank value is the arithmetic mean of the two flank means. Recompute s and means on each copy.

| Percentile | Central band | Left and right flanks | Raw feature before calibration |
|---|---|---|---|
| T | 1480–1532 | 1440–1476 and 1580–1616 | (flank − center) / s |
| E | 1888–1932 | 1836–1868 and 1952–1984 | (center − flank) / s |
| D | 2788–2812 | 2752–2776 and 2824–2848 | (flank − center) / s |
| R | Red 3000–3320, blue 1680–1800 | None | atan2(red, blue), in radians |

Use each feature's own finite calibration values in that fold and stratum. A band with zero usable bins makes that channel unavailable. Require finite values in all other cases. Assign neutral percentile 1/2 only to that channel, carry a flag and count each band's support. Flag poorly covered bands (less than half of nominal bins) and nonpositive color means. Do not silently replace the whole spectrum. Show sensitivity of the lists to flagged rows. Never substitute a missing V0.

**Blend B = V3 + T/4 + E/8 + D/8 + max(R − 1/2, 0)/2.** It lies in [0, 1.75]. This differs from the centered exploratory formula by the constant +0.3125. Use the exact uncentered definition for all comparison and ordering here. Verify against the original centered function on synthetic boundary values and fixed fixtures for both signs of color. Give the red-only term special scrutiny with a reverse tilt.

Build full rank tables over all valid, previously unselected targets, and separately over all valid admitted rows for diagnostics. Never let a previously selected target spend a discovery slot. Each output row joins by target_id with verified row_uid and tile, fold, SNR group, exposure, eligibility, redshift, four raw features, percentile counts, V0, V3, B, Z, all three ranks, component contributions, ties, missingness, quality and provenance. Use distinct names for global and diagnostic ranks.

- Primary depth is **100 per search path**. Also report 50, 500 and 1,000. For each K, use the two global top-K lists over the identical discovery pool. Partition the union into shared, V3-only and blend-only. One target gets one record and one panel with both ranks. Do not merge angular neighbors or count a target twice. A conflicting or repeated identity within a source is an integrity failure. Never refill the union to 2K.
- Report intersection size I, each exclusive count K−I, union 2K−I, Jaccard I/(2K−I), both rank distributions, fraction of the V3 list retained, and V0 overlap with each list. Report each direction of the difference, including the off-list rank. Positive rank shift means promotion by the blend, defined as rank(V3) − rank(B).
- Separately simulate a **125-target** review. Keep the top 100 V3 targets in order and append the first 25 distinct unused blend targets, scanning beyond depth 100 as needed. Compare with the first 125 V3 and first 125 blend targets. This list can contain targets outside the top-100 union. Show extra unique targets and how deep the scan went. A greater number of different spectra alone cannot establish greater yield.

Validation

- [ ] Independently sort by exact keys and rebuild all lists and counts from saved scalar records. Check duplicate rejection, empty, partial and complete overlap, a cutoff tie, a supplement requiring a deeper scan and deterministic reordering. Fail on rank inversion within a V3 calibration group.
- [ ] Compare the entire matched cohort before and after joining. No holdout, historical target or invalid spectrum can enter the candidate union. Report clean out-of-fold Spearman rho with SNR, mask, zero inverse variance and redshift, globally and by group. Separate fresh and previously sampled tiles. Preserve V0's results for interpretation.

## Gate 4 · Test sensitivity and review cost away from the 576

Keep actual candidate outputs sealed from inspection until the fixed test completes or an incident is recorded. Use only each rotation's fresh evaluation tiles. The following benchmark does not use the old development hosts, the historical-tile cohort, or any of the 192. It is an internal study conditional on cross-fitted models. It spends no final external evaluation set.

**Panel.** On each evaluation fold take one valid host per fresh tile, minimizing SHA-256 of UTF-8 `dqad02-host-v1|<row_uid>`. Order tiles by the corresponding digest of `dqad02-panel-v1|<tile_id>`, ascending, with the original key as final tie-break. Use the first 1,152 tiles in eight consecutive groups of 144. Report any shortage before comparing methods and leave the benchmark incomplete. No resampling to replace a failed placement. This samples tiles equally, not objects equally. The measured pre-cut supply is 1,434–1,435 tiles per fold.

**Original trial.** Use the [Spec 01 plan](https://github.com/radioastronomyio/desi-qso-anomaly-detection/blob/cd6de8515050580bd5f5240922d2ae46fe58eff5/docs/experiments/2026-10-05-w2-scoring/plan.md) and its exact injection code for the four families at zero and the same three positive strengths. Use the added-noise comparison against other matched shams as primary. Also measure added versus clean and native versus clean. Generate one host-major PCG64 draw of shape (5760,530) with seed 2026122402 in fold, group, tile order. Add it divided by sqrt(ivar) to each valid bin of each added-noise copy and halve its inverse variance. Share the draw across all arms and strengths. Use panel order for permutations and sign swaps, fold then group order for block draws, and ascending tile strings per fold and exposure pool for correlation draws. Preserve masks and fix the original host SNR stratum. Verify equality at zero and rejection of stale weights. Recompute normalization, projection and features for every copy. Do not use clean flux as a scoring feature. A failed placement or unusable signal is counted and excluded identically from all methods. Require all 144 sham and clean projections before each group's trial. If a sham fails, preserve the group and report the incomplete trial without replacement. Log undefined results explicitly.

**Transfer checks.** Use [stress.py](/opt/agents/repos/cluster-coordination-office/rooms/evidence/2026-12-24-astronomy-2027-dqad-02-gpt/sensitivity/stress.py) for ten fixed additional profiles per strength. Move trough centers ±16 Å, emission ±12 Å, and both doublet components together ±8 Å. Add the 2250 Å emission, 2400 Å trough, opposite tilt and trough applied to the 12 Å smoothed continuum estimate. Match original levels and availability at the new positions. Use both noise modes and the same draws. The original and stress endpoints stay separate. Changing a simulator cannot count as a detector gain.

**Which signals test transfer (R1).** Freeze the following partition before loading. Use nominal line centers in rest-frame Å and the rewarded slope direction. Wings can cross a boundary. The reverse slope uses the same wavelengths with the opposite sign. Out-of-band here means outside the targeted feature or direction. It does not imply statistical independence. Keep the original and stress tables intact and add the following cross-tabulation.

| Evidence | Trial | Profiles | Count |
|---|---|---|---:|
| In-band | Original | Trough 1508, emission 1909, doublet 2796/2803, positive red tilt | 4 |
| In-band | Stress | Troughs 1492 and 1524, emissions 1897 and 1921, doublets 2788/2795 and 2804/2811 | 6 |
| In-band | Stress | Trough 1508 on smoothed continuum, a simulator check | 1 |
| Out-of-band | Stress | Emission 2250, trough 2400, reverse tilt | 3 |

Use the [frozen map](/opt/agents/repos/cluster-coordination-office/rooms/evidence/2026-12-24-astronomy-2027-dqad-02-v02-gpt/profiles.csv) keyed by profile name. Every nonzero trial inherits one label. Tag zero controls separately and exclude them from both effect summaries. Reject missing, overlapping or novel profile definitions. No new weights or boundaries after seeing effects.

For each mode and endpoint, show the 11 in-band and three out-of-band profiles in separate tables with all three nonzero strengths (33 and nine cells before SNR stratification). Give each profile equal weight in its own group, each strength equal weight within profile and each eligible host equal weight within cell. Compute strata separately. Show all component gains and losses, eligible counts, paired B minus V3 differences in rank lift and net seven-slot entry and the conditional intervals below. Include the nine-slot comparison by band. Mark incomplete summaries if any required cell is empty. Reuse identical host draws and eligibility across arms. Never pool the two bands into a headline or treat shifted or smoothed copies as new independent families.

**Work count.** Five folds × eight groups × 144 = 5,760 hosts. With one shared sham per host per mode there are 149,760 original and 345,600 stress copy opportunities before exclusions. Rank a single altered host against the 143 other hosts of its own group. This maps the exploratory seven-place test to 280 total review places per pass. It does not estimate yield at the full survey's top 100.

**Endpoints.** Recompute the plan's paired midrank lifts for V0, V3 and B, excluding the host. Use primary scores with half credit on exact ties for historical comparability. Report changes versus V0 and versus V3, by family, strength, clean SNR third, high-minus-low gap and equally weighted nonzero cells. Keep both problem cases explicit. Measure the chance of entering seven slots with signal and with sham, and the difference in percentage points. Give random fractional tie credit for comparison with the follow-up, then repeat with the actual Gate 0 total order. Insert one altered query at a time. For nine slots compare V3 alone, B alone and V3 seven plus two unseen B picks, redoing the union for each substitution. Never mix tie policies in a contrast. Use actual tie rules for recommendations. Report all 36 primary family × strength × third cells, panel denominators, top-list turnover, low-SNR trough and high-SNR positive and reverse slopes, and off-band results.

**Controls and uncertainty.** Preserve the original joint-label C0 permutation logic, now within evaluation groups for recovery and within folds for clean rho. Use seeds 2026122403 and 2026122404 respectively for clean rho and recovery, adding 100i for auxiliary trials i = 1…999. For recovery iterate plan family order, strength, fold and group. Check the primary absolute rho ≤0.10 and equal-cell median percentile in [45,55]. On a miss preserve the first draw, report the auxiliary rate and inspect exchangeability and bookkeeping before interpreting effects. Apply these bounds to the original matched primary only. Use the 5,760 panel hosts for the clean C0 check and permute their V0 scores across each fold without stratifying by SNR. Compute the median with equal cell weights and equal eligible host weights within each cell. Use the midpoint at an exact half-mass split. Stop on failed correctness or leakage. If the implementation is sound, publish the flag and withhold a winner rather than substituting a seed. Show native and added zero percentiles. Flag means outside [45,55] versus clean peers as confounded.

Use 999 independent tile sign swaps with PCG64 seed 2026122405, one sign per panel tile shared across methods and cells for pooled matched lifts. Retain the conditional null distributions and two-sided plus-one tails. For 2,000 uncertainty draws use PCG64 seed 2026122406. Resample eight entire 144-tile groups with replacement within each evaluation fold, sharing each draw across methods, controls and trials. Keep each group's original peer ranks and budget intact. Recompute means using the sampled groups' eligible counts per cell, then equal-cell summaries and paired differences. For W2-wide correlations use a separate 2,000 whole-tile bootstrap within fold and exposure pool, seed 2026122407, recomputing weighted ranks with ties. Report undefined replicates and linear percentile 95% intervals for scientific effects. List membership, fitted parameters and inventory counts are bookkeeping. Do not present model-conditional intervals as protection against multiple comparisons or selection on the 576.

**Reporting scope (A4).** Every transfer table, caption, plot and standalone summary including Gate 6 must say that the panel samples one spectrum per selected fresh sky tile. It weights tiles equally, so it cannot estimate an object-weighted discovery rate. The host keeps its clean SNR third. Uncertainty is conditional on these fitted models and peer lists. Distinguish this panel from whole-catalogue descriptive counts.

Validation

- [ ] A literal sort reproduces the fast list logic on all original panel substitutions. Test split ties, host exclusion, duplicate removal and reshuffling. Verify placement, masks and variance on artificial spectra, including both slope signs and shifted lines.
- [ ] Publish the full prespecified comparison, including null results, prior-loss checks and both slot budgets. Report rank lift and entry separately. No automatic promotion. A benefit at a larger budget must be shown against the same number of V3 slots.
- [ ] Reconcile the 4 + 6 + 1 + 3 profiles, all 42 positive cells, both modes, zero controls and each paired denominator. Test that an in-band-only improvement cannot support a blend recommendation. Check the tile caveat next to every transfer result before opening candidate pages.

## Gate 5 · Explain where the lists disagree

Build an offline HTML index and one reusable panel per distinct target in the top-100 union and the three 125-target simulations. Keep object-level data and plots on ML01. Provide a documented local viewing route. No service exposure. Link the same panel from each relevant list. Include the observed rest-frame flux, fit, uncertainty, weighted residual, unusable and overlapping bins, feature bands, raw SNR, redshift, fold, group, both ranks and V0 rank. Provide a view that hides method and rank for a first human pass. Include a blank annotation table keyed by target with space for data quality, possible physical interpretation, confidence and follow-up. The builder does not label anything as a new discovery.

For each side at K = 100, inspect the 12 largest absolute rank changes among exclusive members, or all if fewer. Also inspect the 12 shared targets with best worst rank. Break ties by H then uid. For each exhibit report the following.

1. Both absolute ranks and their difference. Was the other method just outside the boundary or far down the list? Give the exclusive counts within ranks K+1 through 2K, 2K+1 through 10K and beyond 10K.
2. Four centered feature contributions to B. Recompute the entire blend ranking four times, each time assigning one channel a neutral 1/2 for everyone and preserving the same order policy. Give each object's rank changes and the number of entrants and exits. A large term alone does not establish the cause of a rank change. Contrast the ablations with the fixed V3 tie alternatives.
3. Show where the residual power lies. Report flags for thin band support, missing bands, masking, overlap sensitivity and shared-tile exposure. Give V0, V3 and B score and SNR distributions, redshift, valid fraction, overlap share, saturation and concentration by tile and fold for shared and exclusive groups, alongside the parent pool. Keep actual measured values visible even for implausible objects.

**Possible known classes (A1).** In the unblinded atlas include a known-class column. Show raw T depth and its discovery-parent percentile, calibrated R percentile and its discovery-parent percentile. For this comparison use the empirical mid-CDF of raw T and of calibrated R respectively over the full eligible discovery pool with measured values for that channel. Flag strictly above the parent 95th percentile on each scale as strong trough or red colour. Count each, both and either in the parent, shared, exclusive, entire top lists and matched 125-slot lists. Show each numerator over the number with that measurement, both channels required for joint fractions, plus missing and poor support counts. Never treat the imputed 1/2 as a measurement. Show how fractions change with poor support removed and split by prior tile exposure. Report list differences after excluding these proxies descriptively, without refilling, changing ranks or selecting a new threshold.

Check for a local, release-compatible DESI BAL value-added catalogue at launch. Use it only for annotation after Gate 4, only for admitted discovery identities, with a recorded source digest, release, flag definition, unique target join and coverage. Skip a missing, incompatible or ambiguous catalogue and document why. No network retrieval. Keep unmatched or unavailable labels distinct from a verified negative. A deep trough or red colour suggests a familiar explanation. Neither proxy establishes a BAL classification, dust reddening or novelty. Keep these labels out of the blinded view and scoring.

Deliver a table of the strongest recurring patterns on each side with evidence, counterexamples and unresolved alternatives. Distinguish a list membership change from a new physical class. A finding of little difference is valid. No visual filtering of the original lists.

Validation

- [ ] Every requested panel resolves, one file per identity. Verify displayed spectra, masks, units, contributions and ranks against source data and the saved scalar table on the inspected cases. Exercise an intentionally repeated candidate and empty exclusive groups.
- [ ] All four ablations use the same cohort, with no refitting. Reconcile membership, band flags and quality counts. Check deterministic regeneration. Include an aggregate, identity-free version in the review.
- [ ] Test missing and tied proxy values, unknown catalogue coverage and duplicate matches. Reconcile fractions and joins to the frozen discovery lists. The unannotated route must work on its own.

## Gate 6 · Close at an independent review

Repeat the corpus and manifest checks and original 46-file preservation check. Compare the full digests with Gate 1 and the earlier recorded inventory. Validate stored artifacts, all source manifests, the locked plan and report. Rerun the entire test suite. Publish the aggregate report, uncertainty and control tables, reproduction commands and decision record under `docs/experiments/2026-12-24-full-w2-pca/`. Large tables can be committed machine-readable supplements. Put the headline comparisons and limitations inline.

| Decision for Don after review | Allowed answers |
|---|---|
| W2-Q01 · Which ranking should drive the next review? | V3 / blend / both with fixed slots / neither |
| W2-Q02 · Which cases warrant a human pass? | shared / V3-only / blend-only / a named combination / none |
| W2-Q03 · Which experiment has priority? | wider blind signal tests / PCA follow-up on named failure modes / separately specified VAE / hold |

**Evidence rule for W2-Q01 (R1).** In-band gains alone cannot justify preferring the blend, even if they are large. Show the paired out-of-band matched-noise seven-slot net entry difference with the actual ordering, its conditional interval, rank lifts and all three component results next to the in-band result. If this transfer comparison is missing, inconclusive or adverse, retain V3 as the broad default and describe B as a targeted exploratory path. Interpret a potential supplement using the matched nine-slot panel and 125-target turnover, with the known-class and tie audits visible. More distinct objects do not demonstrate greater discovery yield. Explain remaining sensitivity losses. No automatic winner, promotion or physical discovery claim.

Validation

- [ ] Seven gate commits, the estate trailers and model string, one draft PR, final worklog with gate SHAs, source and result hashes, resource measurements, exclusions, findings and limitations. Independent review handoff in the astronomy office. No merge.
- [ ] Complete the local registry and exact adopted-spec archive under the current lifecycle. A material integrity failure leaves an incident record and no clean closeout. A sound null result is a completed study.

## Runtime, reproducibility and limits

**Authoring.** After a future explicit order, use central startup and closeout on ml01a, one clean branch from verified live main and one commit per gate. Confine the repository change to new W2 modules, scripts, tests, experiment documents and relevant indexes. Keep Spec 01 code and seals unchanged. Use the approved authoring identity, shared group and inherited access. Pin a manifest of code, config and tests before each ML01 execution and check it against the corresponding commit. One draft PR for independent review. Use seven commits on the task branch with one per gate, publishing only that branch. A proposal in the office is never a dispatch.

**Compute.** Run locally on ML01 as crainbramp in a fresh `/mnt/nvme01/dqad/<run-id>/` on the enterprise Samsung. Stage through verified SSH into that directory. No Git changes on ML01. Use the existing shared Python 3.12.3 and pinned packages from the baseline contract. Do not install packages, use the A4000, call external inference or move heavy writes onto ml01a. Keep raw, target-level and fit artifacts on ML01. Return only aggregate evidence, test logs without object data and integrity records. Keep the previous study directories read-only to this work.

**Resources.** The pre-cut grid implied by the census is 76,495,430 values. Two float64 arrays and a one-byte flag require 1,300,422,310 bytes before metadata. The largest pre-cut PCA matrix is 268,811,760 bytes before factorization workspace. The 9,126 source files total 114,902,885,790 bytes. Do not replicate them. Reserve 32 GiB for new artifacts and temporary files with at least 64 GiB free at startup. Plan for ≤64 GiB working memory on the 128 GB node. Start with up to eight independent single-threaded loader workers, one PCA fit at a time with two BLAS threads, and up to eight single-threaded scoring workers. Limit nested thread pools and parallelize only independent work. Log effective settings, peak process-tree memory, free space, timings, bytes read and written and throughput by stage.

**Admission and recovery.** Confirm the device and quiet capacity at launch. Time the first 128 allowed tiles by hash order, incorporating them into the cache after integrity checks. Verify one worker against parallel output on those tiles. Estimate time and storage from measured throughput and update after the first rotation. Use bounded chunks and reduce concurrency before exceeding the allocation. If space or memory will not fit, checkpoint and report the limiting measurement. Never shrink the science population to meet a time estimate. Resume only verified shards under the same order, code, plan and input hashes. Isolate incomplete output and record retries. Count completed tiles, five rotations, paired trials, rankings and unique panels. No unattended extension to a different search.

Report a revised finish range after the loader check and first rotation, separating machine work from implementation and review. An optimized whole-tile correlation bootstrap must reproduce explicit repeated rows with the same multiplicities, including ties and zero weights, on small fixtures and fixed sampled draws. Check against the reference at absolute tolerance 1e−11 with zero relative tolerance, including undefined cases. On disagreement use the verified reference calculation. Retain the frozen draw order, paired comparisons and all 2,000 draws. The timing forecast is a planning estimate.
