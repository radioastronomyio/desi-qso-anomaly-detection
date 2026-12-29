---
title: "DESI QSO 07 synthetic qualification"
description: "Four local reference runs and a separate matched-control exercise"
author: "GPT-6 (Codex)"
date: "2026-12-27"
status: "For review"
tags: [type/directory-readme, domain/astronomy, tech/python]
---

# DESI QSO 07 synthetic qualification

[Review the outcome and limits](review.md) · [Aggregate evidence](evidence.json) · [Verify the record](verify.py) · [Code and fixtures](../../../src/dqad_qualification/README.md)

The exercise uses invented inputs. Only ml01a ran these checks. The code has no study command, operational key or release authority.

## Review without running a trial

From a clean checkout use the recorded Python 3.14.4 environment. The first command checks the package and reconciles summaries. The second command requires the original synthetic output folders from the review packet. It opens them read-only, fully verifies both pairs and checks the matched-copy witness. A short summary check cannot substitute for that second command.

```sh
D=docs/experiments/2026-12-27-synthetic-qualification
python -I -B "$D/verify.py"
python -I -B "$D/verify.py" "$SYNTHETIC_EVIDENCE_PARENT"
```

The four roots are `legacy-1`, `legacy-2`, `population-1` and `population-2`. The independent control exercise lives in `matched-1`. The first pair uses the unchanged 06 engine with the 07 numerical settings. The second pair includes the invalid-attempt fixture on each pass. The [archive inventory](../../../src/dqad_qualification/archive.json) is separate from the [new reference](../../../src/dqad_qualification/reference.json). The latter freezes each deterministic file hash and the typed stream. Every recheck verifies the native manifests before comparing results. The original signed control witness pins the issuing source inventory at `fcf423e`. The review script verifies that exact inventory using the recorded pre-correction unit test hash. All computation files must match the current source pins without an exception.

## Test the components

Use one thread for each numerical library and disable external pytest plugins. The legacy repository tests require local worker processes and the checked-in synthetic profile definitions. The vetting suite uses its own stricter offline hook. The restart fixtures run isolated child processes. Never point any test at observations.

```sh
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=X86_V4,AVX512_ICL,AVX512_SPR
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONHASHSEED=0 PYTHONPATH=src
python -B -m pytest -p no:cacheprovider -q -o addopts= tests
python -B -m pytest -p no:cacheprovider -q -o addopts= src/dqad_qualification
python -B -c 'import sys,pytest; from dqad_audit.vetting.preparation.run import offline; sys.addaudithook(offline); raise SystemExit(pytest.main(["-p","no:cacheprovider","-q","-o","addopts=","src/dqad_audit/vetting","src/dqad_audit/vetting/d4screen.py"]))'
```

## How the reference was made

This records the recipe for a separately authorized offline reproduction. Review uses the preceding commands. Each creation requires a fresh folder. The launcher replaces the environment before importing numerical packages. It refuses changes to the wrapper or the pinned package.

```sh
python -I -B scripts/08_qualify.py create 06 "$FRESH/legacy-1"
python -I -B scripts/08_qualify.py verify 06 "$FRESH/legacy-1"
python -I -B scripts/08_qualify.py create 06 "$FRESH/legacy-2"
python -I -B scripts/08_qualify.py verify 06 "$FRESH/legacy-2"
python -I -B scripts/08_qualify.py create 07 "$FRESH/population-1"
python -I -B scripts/08_qualify.py verify 07 "$FRESH/population-1"
python -I -B scripts/08_qualify.py create 07 "$FRESH/population-2"
python -I -B scripts/08_qualify.py verify 07 "$FRESH/population-2"
PYTHONPATH=src python -B -m dqad_qualification.compare 06 "$FRESH/legacy-1" "$FRESH/legacy-2"
PYTHONPATH=src python -B -m dqad_qualification.compare 07 "$FRESH/population-1" "$FRESH/population-2"
```

For the separate control exercise, run the following with the same five thread settings and dispatch flags. These commands show how the original evidence was produced. The caller supplies only an output directory. Verification on a fresh run requires its exact issuing version.

```sh
python -I -B -c 'import runpy,sys;sys.path.insert(0,"src");runpy.run_module("dqad_qualification.matched",run_name="__main__")' create "$FRESH/matched-1"
python -I -B -c 'import runpy,sys;sys.path.insert(0,"src");runpy.run_module("dqad_qualification.matched",run_name="__main__")' verify "$FRESH/matched-1"
```

No additional runs, instrument commissioning, remote installation, data checks, challenge, candidate screening or next order follow from this record.
