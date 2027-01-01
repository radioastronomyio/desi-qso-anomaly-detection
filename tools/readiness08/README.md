---
title: "readiness 08 offline test kit"
description: "Synthetic numerical qualification, image inputs and interrupted-job checks"
date: "2027-01-01"
version: "0.2.1"
author: "Astronomy PMO, GLM-5.3-Flash and GPT"
status: "draft"
tags: [type/directory-readme, domain/astronomy, tech/python]
---

# DESI QSO 08 offline test kit

## Package contents

| file | gate | role |
| --- | --- | --- |
| `probe.py`, `test_probe.py` | 8.1 | fresh-process probe adapter, exact 90-pattern compare |
| `image.py`, `runner.py`, `fixtures.py`, `test_recipe.py` | 8.2 | allowlisted recipe generation, offline orchestration |
| `recovery.py`, `adapter.py`, `test_recovery.py` | 8.3 | observation decode/validate, budget, ledger, case matrix |
| `README.md` | all | this guide |


These tools ask whether two machines could reproduce the same synthetic
qualification and whether an interrupted job may continue. Tests use invented
inputs. Nothing here starts a service, installs a package, opens a science
dataset or grants a retry.

## 8.1 · Check the environment before the suites

From the repository root, set `PY` to the absolute path of the pinned
Python 3.14.4 interpreter. Run the offline tests separately from the probe.
Only the test process disables pytest plugin loading.

```sh
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$PY" -B -m pytest -q -o addopts= -p no:cacheprovider tools/readiness08
env -i OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=X86_V4,AVX512_ICL,AVX512_SPR \
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  "$PY" -I -B tools/readiness08/probe.py src/dqad_qualification/runtime.py src/dqad_qualification/environment.json
```

Archive the entire JSON result for each candidate. Exit 0 means the probe
passed, 1 identifies a mismatch and 2 means evidence is missing or the stack
could not load. Stop on any nonzero exit. Keep the first failure when testing
a different environment. The probe checks the pinned wheels, loaded numerical
libraries, both single-thread Haswell pools and 90 binary64 values. CPU flags
and implementation offsets explain host differences. An exact probe still
requires verification of each complete suite.

## 8.2 · Reproduce the frozen userland

A separate operator supplies the input map, its independently recorded
`sha256:` digest and evidence of a read-only input mount. Call
`image.stage_approved(raw, pin, context_root, check_mount)` on a fresh
directory. The map has exactly `root`, `files` and `dependencies`. Each file
has a relative source, absolute image destination, kind and lowercase SHA-256.
Dependencies list every destination. Include the loader, glibc 2.43, libm,
other runtime libraries, interpreter, wheels and complete synthetic project.
The manifest tests use tiny placeholders. Only an independently approved
dependency closure can be built. A missing map leaves this step pending.

The generated Dockerfile copies one file per entry from an empty base.
Keep the generated inventory and record immutable image and ordered layer
digests. Check the layers with `image.check_layers`. Build once. Transfer
the same verified image to both machines. The following illustrates the
separate operator step after approval. Use a rootless offline engine, a
fixed build timestamp and a private empty output directory with a quota
of at most 4 GiB. Each create and verify pair shares that directory.

```sh
docker build --network none --no-cache --build-arg SOURCE_DATE_EPOCH=0 -f "$CONTEXT/Dockerfile" "$CONTEXT"
docker image inspect "$IMAGE"
docker run --rm --network none --read-only --user 65532:65532 --cap-drop ALL \
  --security-opt no-new-privileges --mount "type=bind,src=$OUT,dst=/out" \
  --tmpfs /tmp:rw,nosuid,nodev,size=1073741824 --workdir /opt/qual "$IMAGE" \
  /runtime/bin/python3.14 -I -B scripts/08_qualify.py "$ACTION" "$SUITE" "$ROOT"
```

Require the confirmed digest for `IMAGE`, no passed devices or host sockets,
and exactly the approved mounts before execution. Refuse extra writable
storage. Test the image's own probe first on the reference host, then on
the target. Only after both pass may the operator follow `image.commands()`.
Use `create` then `verify` with the same root for each suite, 06 and 07,
using fresh roots numbered 1 and 2 under `/out`. Never call a private worker.
See the [qualification instructions](../../docs/experiments/2026-12-27-synthetic-qualification/README.md).

`runner.run_orchestration` expects trusted delegates for both hosts.
Supply `fixtures.reference()` before launch and use `fixtures.checked_snapshot`
with the native verifier. Verify the receipt, timing, typed streams, masks
and signatures for each root separately. Compare every deterministic byte,
including invalid attempts, against the frozen inventory. Do not regenerate
a reference after a mismatch. A double tests the wiring only.

## 8.3 · Decide whether an interrupted job can continue

Check the native writer destination, registration, private proof and raw
13-field observation first. `Gate83Adapter` translates only the registered
synthetic jobs and checks the reader's target. The signed writer order must
also pass. The charge is the acknowledged elapsed time plus the larger of
240 seconds and the interruption gap. Reserve another 125% of the remaining
estimate, rounded up. At 3,350 seconds with a 240-second gap and 8 seconds
remaining, the total fits 3,600 exactly. One more second must leave the
checkpoint intact and return no target even if the reader preserves the alias.

The disposable ledger records the spent claim and retains the refusal.
A fresh attempt needs a new alias and an independently verified release.
Replay of one incident cannot grant additional work. Writer and reader
integration requires the separately pinned implementations and an independent
recount. A successful test with doubles cannot certify an installation.
