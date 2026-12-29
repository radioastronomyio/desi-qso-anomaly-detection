#!/usr/bin/env python3
# Script Name  : compare.py
# Description  : DESI QSO 07 offline qualification
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : See the qualification README.
"""Require offline native verification before comparing any pair with the locked first root."""

import subprocess
import sys
from pathlib import Path

from .runtime import HOME, require, sha
from .streams import load
from .worker import load_sources, verify_record


def compare_record(suite, r):
    want = load(HOME / "reference.json")[suite]
    require(set(r) == set(want) | {"resources", "cpu"}, "unapproved envelope")
    for k, v in want.items():
        if k == "files":
            require(all(r["files"].get(name) == pin for name, pin in v.items()), "native data or writer drift")
        else:
            require(r[k] == v, f"reference {k} drift")
    return want["science"]


def compare(suite, roots):
    require(suite in ("06", "07") and len(roots) == 2, "one suite, two independent roots")
    require(roots[0].resolve() != roots[1].resolve() and not roots[0].samefile(roots[1]), "duplicate root")
    wrapper = HOME.parents[1] / "scripts/08_qualify.py"
    load_sources()
    require(sha(wrapper) == (HOME / "wrapper.sha256").read_text().strip(), "unexpected wrapper")
    for root in roots:
        original = sha(root / "receipt.json")
        subprocess.run([sys.executable, "-I", "-B", str(wrapper), "verify", suite, str(root)], check=True)
        result = compare_record(suite, verify_record(load(root / "receipt.json")))
        require(original == sha(root / "receipt.json"), "receipt changed")
    return result


if __name__ == "__main__":
    print(compare(sys.argv[1], list(map(Path, sys.argv[2:]))))
