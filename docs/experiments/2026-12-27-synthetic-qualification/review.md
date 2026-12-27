---
title: "What the DESI qualification established"
description: "Numerical agreement, calibration checks, failure accounting and release boundaries"
author: "GPT-6 (Codex) with Sol 6.2 contributors"
date: "2026-12-27"
status: "For review"
tags: [type/review, domain/anomaly-detection, tech/python]
---

# What the qualification established

**The synthetic methods are ready for an independent check.** On ml01a both pairs reproduced exactly under the proposed common math settings. Every ranking decision survived the change from the old settings. A separate matched-line test correctly withheld one deliberately weak group and one under-supported bin. This gives no estimate of the sensitivity of either method on the sky.

The [evidence](evidence.json) records the original receipts, runtimes, peak memory, block I/O and free space. [Verification commands](README.md) distinguish reading the packet from verifying the complete synthetic outputs. D-023 covers a draft only. D-020 freezes the later steps as specifications and expected outputs. No reader page, real study draw or candidate decision was produced.

## Two repeats per suite

| Suite | Creation in seconds | Independent read in seconds | Peak creation RSS in KiB | Typed SHA-256 prefix |
| --- | --- | --- | --- | --- |
| Unchanged 06, first | 196.29 | 2.78 | 4,578,744 | `11b9c84249a3` |
| Unchanged 06, second | 195.78 | 3.25 | 4,582,804 | `11b9c84249a3` |
| Manufactured ranks, first | 5.47 | 30.16 | 402,704 | `32ed5b6c0b8c` |
| Manufactured ranks, second | 5.45 | 30.30 | 403,660 | `32ed5b6c0b8c` |

Repeats test determinism. They do not increase sample size. Each worker starts in isolation. The old 06 guard still checks the same code. [Runtime checks](../../../src/dqad_qualification/runtime.py) pin Python and wheel contents, two one-thread Haswell OpenBLAS pools, the operation dispatch table, rounding, the interpreter, glibc 2.43, libm and exact float64 vectors for NumPy and Python math. The machine has higher CPU capabilities than the allowed dispatch ceiling. The protocol checks what actually ran.

For each suite the separate reader reconstructs a length-framed stream directly from the raw files. Ordered Arrow fields, null bits, numeric widths, float bits including negative zero, and array names, shapes and order are significant. Each deterministic native file must also match, including its writer metadata. Resource observations, physical CPU evidence, time-dependent records and signatures are verified in their own envelopes. No tolerances, row reordering or adjusted hashes are allowed for qualification. The signatures use public fixture keys. They establish the test mechanics only.

### Historical comparison

Both original 06 trees matched all 15 expected files each. Their typed stream remains `577a85db326414561587fe0e3200910bc4cccedd0b0c3d3541d0cba60c7a2c0f`. The new 06 stream differs from that archive. Each comparison below used the same manufactured input definitions. The differences are fully retained in the internal review record by position and bit pattern.

| Affected quantity | Changed float values | Largest separation in representable steps | Controlled replay |
| --- | ---: | ---: | --- |
| Three geometry arrays | 110,993 | 2 | NumPy exponential under the dispatch ceiling |
| Five mean colour diagnostics | 13 | 7,282 | NumPy arctangent on the two band means, followed by subtraction and averaging |
| A7 upper limits | 54 | 11 | Correlation with Haswell versus SkylakeX BLAS |
| K3, K5 and K6 limits | 211 | 12 | NumPy log and exponential in the continuum fit |

Only NumPy dispatch changed between the historical setting and a third diagnostic configuration with the old BLAS core. That step reproduced the new input anchor, geometry, colour diagnostics and K limits. Changing just the BLAS core then reproduced the A7 limits. A small difference in one colour term can span many representable steps in an average close to zero. No comparison uses those distances as tolerances. The 12 other fields are direct or transitive commitments to changed bytes. All were retained. The changed source summaries and calibration arrays contain one-step changes in the colour variable R and dependent file hashes. Identity, masks, order, reasons and integer counts held. The full 259,200-attempt ledger, pools and witness are byte-identical to the archive.

## Ranking and audit checks

- **N1.** The second population uses 224 hosts across 18 primary cells. Both cutoffs include V3 alone, B alone, both and neither. The sample exercises replacement in both directions, a B tie at 95, V0 hits, and the ranks immediately above and below both boundaries. Of 378 selected audits, 377 were valid and one lacked support. There were 1,131 literal sorts. A top-100 sham appears only in the explicitly ineligible arithmetic test.
- **N2.** The separate invalid fixture preserves all 2,592 committed addresses. One failure lacked support and the other was an invalid projection. The remaining 2,590 each passed three literal sorts. The verifier recomputes reasons, sham subtraction and reordering. Tests include all-invalid, open cells, forced UID tie resolution and the 1,899 versus 1,900 valid-resample boundary. The two thousand paired resamples group observations by file.
- **N3.** Signed fixture records and durable checkpoints enforce phase registration, monotonic counters, no terminal reopening and no double charge. A known interruption consumes at least 240 seconds or the greater unobserved tail. An absent bound stops recovery. The two phase plans are three and eleven units. The five CAB contract files were checked against their approved inventory. The installed CAB reader still needs an actual demonstration.

## Matched native-line experiment

V3-2 uses a three-to-one split between uniform [2, 5) and [6, 8) target significance. Assignment is frozen before measuring both arms. Achieved, sign-aligned significance decides protection. The fixtures propagate the same intrinsic line through two different responses. The signed packet commits all 120 fitted cells before scoring 6,000 clean, common-line and one-arm triplets. Full-overlap and local five-pair thresholds are separate. Synthetic features occupy one predetermined five-pair interval per joint. The check never moves the feature to the strongest window.

| Joint | SNR third | Unsupported | Protected | Unprotected | Artifacts recovered | False retirements | Fixture result |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Blue/red | Low | 37 | 315 | 648 | 574 | 0 | Pass |
| Blue/red | Middle | 83 | 312 | 605 | 550 | 0 | Pass with one excluded bin |
| Blue/red | High | 36 | 313 | 651 | 592 | 0 | Pass |
| Red/infrared | Low | 37 | 318 | 645 | 581 | 0 | Pass |
| Red/infrared | Middle | 35 | 314 | 651 | 592 | 0 | Pass |
| Red/infrared | High | 36 | 307 | 657 | 0 | 0 | Disabled as designed |

No protected line bypassed the veto. The false-retirement upper Wilson endpoints range from 0.58% to 0.64% on the unprotected group. The last row fails recovery. Blue/red rotation 2, bin 5 has only 999 complete reference scans, so it stays unavailable. The fixture measures the ordinary companion condition on the same invented copies. The unchanged 06 rehearsal exercises the broader screen set separately. This is a mechanical check using constructed responses and fluxes. **All real local explanations remain disabled** until an independent native response source is validated.

## Recovery and remaining evidence

The [frozen protocol](../../../src/dqad_qualification/protocol.json) specifies the screen inventory and later-order expectations. Source tests use tiny invented mixed pages with both row and target identity checks before array access. Two full checks, 22 metadata traversals and bounded reservations exercise the pricing formula. The separate scheduling fixture has 100,649 eligible identities. It reserves 5,760 hosts and two disjoint groups of 3,000, reopens purpose material before commitment and checks the schedule from reverse input order. The private mock store injects failures at publication boundaries, tests reboot and rejects competing claims. These are separate exercises of the protocol. No live orchestration or physical custody proof is claimed.

The first unit run had one incorrect test expectation. For equal unit errors the two measurements 12 and 5 differ by 7/√2, below five. They still trigger the shared-line veto. We kept this case and added 13 and 5 for a simultaneous positive discrepancy and veto. Only the test assertion and test inventory changed. The study and its witness were preserved. In the older suite the vetting hook refused 17 local worker starts and three synthetic profile reads. Running the correct repository command still required local process coordination. With that available, all 233 passed. The stricter offline vetting suite passed 151 and qualification passed 92.

Before a separately approved ML01 preflight, review the code, establish the protected audit channel, test the CAB reader with the DESI writer, price the work and obtain approval for matched software provisioning. The V3-1 probe must pass before the four cross-host checks. Then require exact evidence from both machines, the five actual role boundaries, the immutable source inventory and a signed readiness record. Calibration needs its own release. The challenge, atlas, all 192 holdouts and later review orders stay closed.
