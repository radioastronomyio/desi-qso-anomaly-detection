---
title: "Order A preparation"
description: "Offline review and reproduction of a synthetic W2 readiness exercise"
author: "GPT-6 (Codex)"
date: "2026-12-26"
status: "For review"
tags: [type/directory-readme, domain/astronomy, tech/python]
---

# Order A preparation

[Read the review](review.md) for D-015, the two rehearsals, open decisions and limits. [The contract](contract.md) defines the fixture and the boundary of this exercise. [Traceability](traceability.csv) indexes the governing text. [Aggregate checks](aggregate.json) contain only synthetic audit counts, resource measurements and file digests.

## Verify offline

Run from the repository root with the pinned interpreter. The [verifier](verify.py) needs only Python for the checked-in evidence. It checks [SHA256SUMS](SHA256SUMS), local Python source hashes, test symbols and the independent coverage digest. It never launches a rehearsal.

```sh
D=docs/experiments/2026-12-26-order-a-preparation
python -B "$D/verify.py"
```

On a host holding the governing Spec 04 text, add `--source-stdin` and redirect that exact file to standard input. This verifies its full digest before extracting clauses. The parser covers lines 25 to 122 and 145. It splits at periods or semicolons followed by spaces and an alphanumeric character or an asterisk. Blank lines, structural rows and numbered prefixes also have hashes. The subject is a short navigation aid. The digest covers full text. The independent ordered line, ordinal and clause-digest list detects an omission even if removed from both an internal ID list and the matrix.

## Reproduce in a fresh checkout

The pinned stack is Python 3.14.4, NumPy 2.5.4, pandas 3.0.6, SciPy 1.18.1, PyArrow 26.0.0 and pytest 9.1.1. No installation is part of this procedure. The checked-in tests run on invented inputs. The command installs an in-process audit hook before test collection.

```sh
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=src python -B -c 'import sys,pytest; from dqad_audit.vetting.preparation.run import offline; sys.addaudithook(offline); raise SystemExit(pytest.main(["-p","no:cacheprovider","-q","-o","addopts=","src/dqad_audit/vetting","src/dqad_audit/vetting/d4screen.py"]))'
```

The following commands describe the two synthetic invocations used for qualification. Use a fresh, existing parent directory for the two output roots. No input tree is accepted. Each invocation makes its own folder and refuses an existing one. The sealed-output comparison also reconstructs the host, control, geometry, audit and whole-file schedules without calling the production sampling functions.

```sh
export PYTHONPATH=src PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 ARROW_NUM_THREADS=1
D=docs/experiments/2026-12-26-order-a-preparation
python -B -m dqad_audit.vetting.preparation.run "$TMPDIR/rehearsal-1"
python -B -m dqad_audit.vetting.preparation.run "$TMPDIR/rehearsal-2"
python -B "$D/verify.py" --roots "$TMPDIR/rehearsal-1" "$TMPDIR/rehearsal-2"
```

The qualifying runs shared a host concurrently. The example runs serially to reduce memory pressure. A reviewer may compare two already retained roots without invoking the runner. No live path, observation-derived input or actual seed is required.

## Source

[Preparation code and versioned recipes](../../../src/dqad_audit/vetting/preparation/README.md) · [Design](../../design.md) · [Original instrument tests](../2026-12-25-order-a-instruments/README.md)
