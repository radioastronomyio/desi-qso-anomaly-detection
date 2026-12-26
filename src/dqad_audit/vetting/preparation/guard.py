#!/usr/bin/env python3
# Script Name  : guard.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Permit reviewed sources byte for byte, then monitor runtime calls including aliases."""

import ast
import hashlib
import json
import sys
from contextlib import contextmanager
from pathlib import Path

from .fixtures import check, digest, encode

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BANNED = {
    "toy_corpus": {"_ordered"},
    "paired": {"audit_indices"},
    "signals": {"place"},
    "trial": {"exercise"},
    "explain": {"explain"},
    "thresholds": {"_toy_metrics", "threshold_audit"},
    "export": {"write_packet"},
    "full_close": {"main"},
}
FORBIDDEN = {
    "random",
    "rand",
    "random_state",
    "default_rng",
    "permutation",
    "choice",
    "sample",
    "shuffle",
    "randint",
    "RandomState",
    "Generator",
    "seed",
    "getattr",
    "exec",
    "eval",
    "__import__",
    "import_module",
    "globals",
    "locals",
}


def inspect_text(source):
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [n.name for n in node.names] + [getattr(node, "module", None) or ""]
            check(
                not any(
                    set(n.split(".")) & (FORBIDDEN | set(BANNED) - {"signals", "thresholds", "paired"}) for n in names
                ),
                "unapproved dependency",
            )
        if isinstance(node, (ast.Name, ast.Attribute)):
            name = node.id if isinstance(node, ast.Name) else node.attr
            check(name not in FORBIDDEN, "unreviewed construction")


def approved():
    # The lock covers every local module, including unchanged dependencies and
    # tests. A changed callback, default, wrapper or alias requires fresh review.
    lock = json.loads((HERE / "sources.json").read_text())
    actual = {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in sorted(ROOT.rglob("*.py"))}
    check(actual == lock, "unreviewed import or call graph")
    for p in HERE.glob("*.py"):
        if not p.name.startswith("test_") and p.name != "guard.py":
            inspect_text(p.read_text())
    return digest(encode(actual))


@contextmanager
def guarded():
    """Python 3.14 monitoring sees code objects even behind an imported alias."""
    mon = sys.monitoring
    ident = 4
    mon.use_tool_id(ident, "order-a")

    def start(code, offset):
        module = code.co_filename.rsplit("/", 1)[-1].removesuffix(".py")
        if code.co_name in BANNED.get(module, ()):
            raise ValueError("legacy path")
        return mon.DISABLE

    def call(code, offset, fn, arg):
        module = getattr(fn, "__module__", None) or type(getattr(fn, "__self__", None)).__module__
        if isinstance(module, str) and module.startswith(("numpy.random", "random", "_random")):
            raise ValueError("uncommitted draw")
        if fn is hashlib.shake_256 and (code.co_name != "_stream" or not code.co_filename.endswith("/schedule.py")):
            raise ValueError("uncommitted stream")
        # Constant numerical primitives have fixed single-target call sites,
        # covered by the source lock. Keep monitoring late-bound callbacks.
        if "/dqad_audit/" not in code.co_filename or code.co_filename.endswith("/d4shapes.py"):
            return mon.DISABLE

    try:
        mon.register_callback(ident, mon.events.PY_START, start)
        mon.register_callback(ident, mon.events.CALL, call)
        mon.set_events(ident, mon.events.PY_START | mon.events.CALL)
        yield
    finally:
        mon.set_events(ident, 0)
        mon.register_callback(ident, mon.events.PY_START, None)
        mon.register_callback(ident, mon.events.CALL, None)
        mon.free_tool_id(ident)
