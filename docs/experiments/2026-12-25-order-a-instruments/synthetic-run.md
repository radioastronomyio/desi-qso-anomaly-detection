---
title: "Two synthetic replays of the Order A instruments"
description: "Reproduction commands, audit coverage, placement limits and planning measurements"
author: "GPT for radioastronomyio"
date: "2026-12-26"
version: "0.4"
status: "For independent review"
tags:
  - type: report
  - domain: spectral-analysis
---

# What the replay checked

Both runs produced identical audit, reader and checksum files. Every audited valid replacement agreed with a full resort. This qualifies the mechanics on invented inputs. It says nothing about which ranking finds more unusual quasars.

## Coverage

- **Data boundary.** All 144,523 rows are invented. Denied offsets (192), invalid rows (38) and prior valid selections (745) leave 143,548 entries. The two top-100 lists share three, for a union of 197. Their top-1,000 union has 1,846 entries. All five rotations and 72 synthetic shards are bound. Each original bin has at least 2,000 references.
- **Controls.** The split reserves 3,000 reader controls and 3,000 validation controls. Thirteen measured screens over five rotations yield 65 tables and 900 bin or line records. The full calibration distribution serves other rotations, while each validation fold excludes its own development files. In 60 ordinary masked comparisons all channels had support. In 60 deliberate band erasures T became untestable every time. The 64 repeated screen prototypes exercise counts and uncertainty arithmetic only. They cannot certify independent physical sensitivity.
- **Challenge.** All 5,760 hosts reproduce their original ranks under each of three methods. Of 259,200 attempts, 259,032 were rankable. The other 168 are 56 masked C IV cores across three strengths. The independent sample included 2,592 attempts. One had no placement, leaving 2,591 valid attempts and 7,773 full resorts. Another 30 balanced boundary checks cover both cutoffs, upward and downward crossings and numeric ties.
- **Statistics.** The 18 primary cells retain equal weight. All 2,000 paired file draws were valid at both cutoffs across 4,092 invented files. Identical rankings give exactly zero on every draw and a degenerate [0, 0] interval. In the independent B-only fixture the hand contrasts are 1/6 before sham correction and 8/60 after two sham entries. Prior selection and repeated files restrict interpretation. The plateau overlaps previous localized tests in every case, so the separate overlap-free subset has no pooled estimate.
- **Colour.** The two template means agree to 1e-12. At the largest amplitude the absolute change in R was 1.1102e-16 on a constant host and 0.00031993386 on a sloped one. A neutral template cannot guarantee neutrality on every host.
- **Receipt.** Only `result.status = complete` and `capability.promotion_possible = no` pass to the reader in this example. No validated template covers the redshift range. The internal audit holds counts, rates and diagnostic details. There was no observation access, candidate rating or promotion.

## Where the plans landed

A bin counts once if any plan touches it. These are realized fractions of 530 rest bins, not theoretical coverage. In each of the six primary families, zero recorded bins overlap any of the eleven blend windows. Replications retain the original tails. The shift histogram uses the union of eligible destinations across levels.

| Family | Hosts placed | Distinct bins | Coverage |
|---|---:|---:|---:|
| broad | 5,760 | 306 | 57.74% |
| core | 5,704 | 7 | 1.32% |
| curvature | 5,760 | 530 | 100.00% |
| doublet | 5,760 | 239 | 45.09% |
| joint | 5,760 | 365 | 68.87% |
| narrow | 5,760 | 343 | 64.72% |
| new_emission_2250 | 5,760 | 233 | 43.96% |
| new_trough_2400 | 5,760 | 270 | 50.94% |
| oxygen | 5,760 | 147 | 27.74% |
| plateau | 5,760 | 101 | 19.06% |
| reverse | 5,760 | 530 | 100.00% |
| shift | 5,760 | 530 | 100.00% |
| sine | 5,760 | 530 | 100.00% |
| sky | 5,760 | 159 | 30.00% |
| trough | 5,760 | 306 | 57.74% |

Of 3,052,406 supported bins, the ±1, ±2 and ±3 shifts changed 3,046,449, 3,040,492 and 3,034,732 respectively. Each change requires support at both ends.

## Planning measurements

Two separate CPU processes on the same Linux host ran the complete synthetic workflow. Each built its inputs in memory. Timings exclude the separate test suite and signature verification. They do not include observation I/O, native template search or operational custody.

| Pass | Wall seconds | Peak RSS in KiB |
|---|---:|---:|
| one | 183.36 | 1,077,404 |
| two | 181.73 | 1,093,492 |

Both passes gave the following SHA-256 digests on the pinned environment.

- `audit.json` · `25c0bca6fbfefb7607cba8f916a804e72fe363bf359660b37beba97d8af25452`
- `receipt.json` · `5234b6b6b27ed70f3689e248e64c199b8994b250af1c18dd208def37259611e8`
- `SHA256SUMS` · `aa36d049fea4908dbc1404f4911eeb30197426b58dc89f02621e7cfeaec2cc53`

The dispatch verified both manifests under a disposable test signing key. The signature is outside the canonical outputs. Real custody and a live run require separate approval. The code contains no study seed or signing secret.

## Reproduction

Run from a fresh checkout on the pinned synthetic runtime. Use Python 3.14.4, NumPy 2.5.4, SciPy 1.18.1, pandas 3.0.6, PyArrow 26.0.0 and pytest 9.1.1. No network, catalogue or environment pointing to a previous run is necessary. Select a new output directory each time.

```bash
set -eu
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 OMP_NUM_THREADS=2
python -B -m pytest -p no:cacheprovider -q src/dqad_audit/vetting src/dqad_audit/vetting/d4screen.py -o addopts=""
output=$(mktemp -d)
for pass in one two
do
    /usr/bin/time -v python -B -Werror -m dqad_audit.vetting.run_toy "$output/$pass"
    (cd "$output/$pass" && sha256sum -c SHA256SUMS)
done
diff -rq "$output/one" "$output/two"
git diff --exit-code 78a1d588c1448a0df53d5e17ca64f55b1f2e9f7b HEAD -- . ':!src/dqad_audit/vetting' ':!docs/experiments/2026-12-25-order-a-instruments' ':!docs/experiments/README.md' ':!tests/README.md' ':!src/README.md'
git diff --exit-code 27a9adf577cb86f7935d66b81a9c4934d3bde82d HEAD -- src/dqad_audit/vetting/{README.md,__init__.py,d4screen.py,d4shapes.py,insertion.py,test_methods.py}
```

See the [traceability matrix](README.md) for the assumptions and counterexamples.
