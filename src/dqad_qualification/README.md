---
title: "DESI qualification"
description: "Invented controls for auditing the W2 methods"
author: "GPT-6 (Codex)"
date: "2026-12-27"
status: "Synthetic only"
tags: [type/directory-readme, domain/astronomy, tech/python]
---

# DESI qualification

All inputs are generated. No observational argument, remote transport or live key is supported.
Run the isolated [launcher](../../scripts/08_qualify.py) with a fresh output directory.
The 06 suite preserves the original source guard. The 07 suite tests a manufactured
population with exact ordering examples and a separate invalid sample.

- [Environment and math probe](runtime.py), [runtime pins](environment.json), [source pins](sources.json)
- [Rehearsal verifier](historic.py), [scientific encoding](streams.py), [runner](worker.py)
- [Fixture design](case_population.py), [independent oracles](case_oracles.py), [integration](population.py)
- [Later-order expectations](protocol.json). These are test definitions only.

The mock signatures use deliberately public test constants. They cannot prove custody on an installed system.

## Review map

Use the [saved evidence and verification procedure](../../docs/experiments/2026-12-27-synthetic-qualification/README.md). The [pair verifier](compare.py) checks [both locked references](reference.json) by calling the isolated worker on each root.

| Protocol | Code | Boundary tests |
| --- | --- | --- |
| D2 and N1/N2 | [Comparison](compare.py), [manufactured cases](case_population.py), [independent checks](case_oracles.py) | [Bit changes](test_compare.py), [ranking](test_population.py) |
| D1, D3 and N3 | [Role doubles](custody.py), [job progress and charges](state.py) | [Custody and state](test_protocol.py), [fresh process](test_reboot.py) |
| C2, C3 and D-020 | [Release](freeze.py), [private test claim](claim.py), [invented schedule](reservation.py) | [Source, cost and reservation](test_release.py) |
| N4 and C1 | [Native responses](local_native.py), [fit and measurement](local_study.py), [independent readback](local_verify.py), [signed evidence](matched.py) | [Local support and protection](test_local.py) |

The [execution inventory](execution.json) binds the first worker closure. The [package inventory](sources.json) also covers protocol modules and tests added in the next checkpoints. The [wrapper pin](wrapper.sha256) binds the launcher. Source changes require review before any new qualification.
