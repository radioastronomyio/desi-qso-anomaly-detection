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
