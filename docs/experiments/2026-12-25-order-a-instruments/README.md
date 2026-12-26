---
title: "DESI QSO 05 synthetic Order A instruments"
author: "GLM-5.3-Flash and GPT for radioastronomyio"
date: "2026-12-26"
version: "0.4"
status: "For independent review"
tags:
  - type: directory-readme
  - domain: spectral-analysis
---

# What can the screens rule out?

A weak comparison leaves an anomaly unresolved. An explanation requires separate evidence at the same location, a usable comparison on every channel, scores below every explanation floor and no surviving feature. The [synthetic run](synthetic-run.md) exercises that distinction with invented objects. All data, model bases, file assignments, role bindings and scores in this exercise are synthetic. No observation, study seed, rating sheet, template download or holdout is an input.

The reader sees only a completion state and whether promotion is possible. Both redshift checks return unknown. Promotion stays closed because no validated template covers the required redshift interval. The real Order A needs a separate decision, independently verified data bindings, template disposition, signed custody and a review of the freeze. This exercise cannot authorize it.

## Contract and assumptions

[Instrument package](../../../src/dqad_audit/vetting/) · [Experiment index](../README.md). The source contract is DESI QSO 04 v0.2, SHA-256 `c738842de30534d7eba019c7c090a63c225bd2ac1ef608a0cf930d51a1fde3a9`. The synthetic runtime applies only to Spec 05. All toy keys can be regenerated from code. The two JSON products have disjoint purposes. A public synthetic checksum is a reproducibility check and confers no custody authority.

- **Binding.** Invented calibration and rank keys exercise role and index alignment. Other rotations may reuse files. Calibration includes its tails, while the development pool excludes previous hosts, top lists and reserved cases. Candidate membership never selects an own-SNR reference. The selectors stop on a contaminated holdout offset, an incorrect fold or a shifted index.
- **Support.** The original rank path preserves missing-channel treatment. The stricter diagnostic requires a positive finite scale, eight independent basis vectors on supported pixels, at least 424 of 530 bins and at least half of each contributing band. An unsupported channel never clears a veto.
- **Screen validation.** The toy corpus cycles through 64 pairs of profiles to test plumbing. Counts and Wilson intervals check calculations on repeated templates. They cannot establish sensitivity, prevalence or calibration on real spectra.
- **Entry.** A copy replaces one host against the other 143,547 originals. The check uses exact fractions and the original digest and UID. Audit samples are fixed before injections. Whole files move together in 2,000 paired draws. The 18 primary cells carry equal weight. The rank-100 comparison, outside-footprint subset, nuisance families, replications and V0 remain separate.

## Traceability

All filenames below are relative to the instrument package. G0, G1 and G2 follow the order of the method contract. Each row names a failure the test can detect.

| Rule | Module | Test | Mutation |
|---|---|---|---|
| G0.1 | toy_corpus.py | test_toy_corpus.py | Mix a denied offset into a projected page or substitute a target ID |
| G0.2 | toy_corpus.py | test_toy_corpus.py | Shift calibration indices, interchange rotations or reuse a host |
| G0.3 | d4screen.py | test_methods.py | Admit the target to its own reference, count a short bin or break a tie |
| G0.4 | projection.py | test_projection.py | Accept 423 supported pixels, a deficient basis or a nonpositive median |
| G0.5 | projection.py | test_projection.py | Round odd windows down or discard raw values when support is weak |
| G0.6 | explain.py | test_explain.py | Change the exclusion, erase a qualifying band or ignore another anomaly |
| G1.1 | screens.py | test_screens.py | Treat a real line at an overlap as an arm mismatch |
| G1.2 | screens.py | test_screens.py | Include a self match or interpret mask proximity as a veto |
| G1.3 | classes.py | test_screens.py | Accept 1,999 km/s or turn a partial detection into a negative |
| G1.4 | classes.py | test_screens.py | Ignore corroboration, tested pixels or an unsupported redshift domain |
| G1.5 | thresholds.py | test_thresholds.py | Calibrate a scan mean, omit the low EW tail or admit 999 references |
| G1.6 | thresholds.py | test_thresholds.py | Accept 199 hosts, lose a Wilson endpoint or clear an inadequate screen |
| G2.1 | signals.py | test_signals.py | Move geometry after scoring, touch a forbidden pixel or exceed 64 proposals |
| G2.2 | signals.py | test_signals.py | Perturb merged replication, curvature, masks or shift endpoints |
| G2.3 | literal_audit.py | test_literal_audit.py | Count the removed host twice or round a tied key |
| G2.4 | paired.py | test_paired.py | Shift a sampled rank by one or lose a failed attempt |
| G2.5 | boot.py | test_paired.py | Skip sham subtraction or accept fewer than 1,900 valid draws |
| G2.6 | receipt.py | test_paired.py | Leak an extra nested field into the reader receipt |

### How to read the rows

- **G0.1 and G0.2.** The disposable selector includes a deliberately denied neighbour on a mixed Arrow page. Row and array paths must narrow the page first. The binding covers the toy metadata, 72 shard digests, original indices, three selections, five rotations, own-model calibrations and exact ordering. `test_toy_corpus.py` swaps a rotation and offsets, forces a tie and contaminates the host pool. The integration run verifies the selections again after binding the scored shams and rechecks the corpus after the challenge. These are synthetic substitutes for live receipts.
- **G0.3 through G0.6.** The diagnostic sorts by original SNR and UID and uses twelve equal-count bins. S uses the mid-CDF of the reconstruction score. S at 0.99 or another supported diagnostic at 0.9975 qualifies. For clearance the floors are strict, 0.95 for S and 0.9875 for each other channel. The joint and per-channel rates in `thresholds.py` count held-apart controls by rotation, third and support. The five-channel union bound alone is 2%. The comparison uses identical excluded bins, refits the continuum on each spectrum and rescales inverse variance by the squared fitted curve. `explanation_control.py` repeats the erasure test in each rotation and bin.
- **G1.1 and G1.2.** All wavelength windows use vacuum Å and half-open intervals. Match equal B/R and R/Z wavelengths at 5760–5800 and 7520–7620 before merging. Compare 100 Å sidebands. A3 scans 5570–5585, 6295–6308 and 6358–6372. A4 scans 6860–6950 and 7580–7700. A5 uses wavelengths below 3800. Any positive mask bit or zero weight within two native pixels is descriptive. A7 drops the target from same-file comparisons. A8 is disabled. File membership never identifies an exposure or a fibre.
- **G1.3 and G1.4.** K1 uses 1549 and K2 tests 1857 or 2800 in the 3,000–21,000 km/s blue interval. A contiguous deficit below 0.9 must span at least 2,000 km/s at five sigma. A supported positive on a partial interval stays partial. K3 fits a weighted power law with slope in [−5, 5], normalized at 2500, on a supplied ordinary template. Synthetic ordinary continua are flat before perturbation. K5 uses 1549, 1909 and 2800 ±24 Å. K6 uses 2250–2650. Exclude these regions and the blue trough intervals before the fit. K4 tests distinct minima at 2796 and 2803 with either 2586 or 2600 at three sigma each. It takes a supplied lower-redshift trial and a native resolution width in observed Å. The toy case uses redshift 1 and width 2 Å. A tied minimum resolves to the shorter wavelength. Missing corroboration stays unknown. No validated Z1 or Z2 template, digest or trial grid exists for 0.05–6.8. Both return unknown, even for a stub. No object can qualify for promotion. No reader review or candidate queue is produced by this build.
- **G1.5 and G1.6.** The frozen threshold uses the ordinary 99th percentile with linear interpolation, plus the 1st for K5. Fixed physical decisions stay fixed. A scan contributes its maximum statistic per control. Development and validation use separate files within each rotation. Fewer than 1,000 references, fewer than 200 controls on either side, or recovery below half prevents a dependable negative. Wilson intervals refer to the 95% level. `test_bank.py` checks paired fixtures for all 13 measured screens. The repeated toy profiles cannot demonstrate independent physical recoveries.
- **G2.1 and G2.2.** `signals.py` uses one support-only plan for all three strengths, at most 64 proposals and 32 midpoints per bin. `test_signals.py` checks the exact amplitudes, old profiles and endpoints. A shift needs a valid source and destination. Histograms count planned bins once per host regardless of strength. An overlap-free subset excludes both previous localized footprints in addition to the original windows.
- **G2.3 through G2.6.** `test_methods.py` also checks the literal key against the merged order. `test_toy_corpus.py` forces ranks K and K+1, both directions and score ties. `test_paired.py` plants a one-place rank error under two streams, checks the hand-computed B-only contrast, missing placements, paired files, 1,899 versus 1,900 valid draws and all-zero draws. Only completion status and the separate capability flag pass the recursive reader schema. `test_order.py` checks dictionary-order changes and `test_export.py` rejects extra fields, nonfinite values and reuse of the output location.

## Findings for independent review

| ID | Closed question | Evidence and answer |
|---|---|---|
| F01 | Did a merged method or result change? | No. The path check in the [reproduction instructions](synthetic-run.md) excludes only the new package, this experiment and the three indexes. The six previously reviewed files match the import commit. |
| F02 | Can a channel with 999 references support an explanation? | No. The short-reference test in `test_methods.py` and the erasure fixture in `test_explain.py` both withhold clearance. A different supported feature can still survive. |
| F03 | Does the curvature template have different means in the two R bands? | No within 1e-12 on the fixed grid. A sloped host can still change colour after multiplication. `test_curvature_template_and_colour` and the [two host controls](synthetic-run.md) distinguish these claims. |
| F04 | Can the local templates clear a redshift error? | No. `test_line_support` checks the unsupported domain. The separate capability flag stays negative. |
| F05 | Do the repository instructions identify the method exercised here? | No. They still describe a Spender VAE as primary. This experiment wraps the frozen PCA methods. The research direction remains a separate decision. |
| F06 | Must a numerically tied copy finish adjacent to the original? | No. The B copy tied at 100 reaches 95 by its retained digest. The unchanged Spec 02 order function reproduces all six tie ranks in `test_tie_replay.py`. |
