#!/usr/bin/env python3
# Script Name  : 08_qualify.py
# Description  : DESI QSO 07 offline qualification
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : See the qualification README.
"""Start an isolated offline qualification process before importing third-party code."""

import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
BASE = HERE.parents[1] / "src"
PACKAGE = BASE / "dqad_qualification"
THREADS = "OPENBLAS_NUM_THREADS OMP_NUM_THREADS MKL_NUM_THREADS BLIS_NUM_THREADS NUMEXPR_NUM_THREADS"
ENV = dict.fromkeys(THREADS.split(), "1")
ENV.update(OPENBLAS_CORETYPE="Haswell", NPY_DISABLE_CPU_FEATURES="X86_V4,AVX512_ICL,AVX512_SPR")


def check_before_import():
    if not sys.flags.isolated or not sys.dont_write_bytecode or not __debug__:
        raise SystemExit("Require -I -B and assertions")
    if set(os.environ) - set(ENV) - {"LC_CTYPE"} or any(os.environ.get(k) != v for k, v in ENV.items()):
        raise SystemExit("Clean environment required")
    lock = json.loads((PACKAGE / "sources.json").read_bytes())
    actual = {}
    for path in PACKAGE.rglob("*"):
        if path.is_symlink():
            raise SystemExit("Linked module")
        if (
            path.is_file()
            and "__pycache__" not in path.parts
            and path not in [PACKAGE / "README.md", PACKAGE / "sources.json"]
        ):
            actual[path.relative_to(PACKAGE).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    if (
        actual != lock
        or (PACKAGE / "wrapper.sha256").read_text().strip() != hashlib.sha256(HERE.read_bytes()).hexdigest()
    ):
        raise SystemExit("Unreviewed wrapper or qualification source")
    sys.path.insert(0, str(BASE))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] in ("create", "verify"):
        os.execve(sys.executable, [sys.executable, "-I", "-B", str(HERE), "--worker", *sys.argv[1:]], ENV)
    if len(sys.argv) != 5 or sys.argv[1] != "--worker":
        raise SystemExit("Usage: python -I -B scripts/08_qualify.py create|verify 06|07 ROOT")
    check_before_import()
    from dqad_qualification.worker import main

    main(*sys.argv[2:])
