# Script Name  : probe.py
# Description  : DESI QSO synthetic readiness
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT (integration) for radioastronomyio
# Created      : 2027-01-01
# Usage        : See the adjacent README.
"""Read-only, fresh-process probe adapter for readiness gate 8.1.

Executes the coordinator-pinned ``runtime.py`` (path plus verified SHA-256
fixed by the reviewed runtime inventory) in an isolated interpreter and compares
collected evidence against a reference JSON that is parsed and frozen *before*
the pinned module runs, so target results can never shape the expectations
they are judged against.

Invariants:
* this adapter is stdlib-only; the pinned runtime module is the sole component
  allowed to import third-party libraries, and only after the environment pins
  and the module digest have both been verified;
* the probe never writes files, never mutates ``os.environ`` and never changes
  thread or dispatch settings: a diverging launcher environment is a hard
  stop, never corrected in-process;
* missing evidence is recorded as unknown and reported as a hold; it is never
  treated as equality with the reference.

Usage (fresh process, from the project root):
    python -I -B tools/readiness08/probe.py RUNTIME_PY ENVIRONMENT_JSON

stdout carries exactly one JSON object (status, mismatch, holds, evidence).
Exit codes: 0 pass, 1 mismatch, 2 hold, 3 setup error.  No native suite may
follow a nonzero probe; a different candidate starts with its own probe.
"""

import ctypes
import hashlib
import hmac
import importlib.metadata
import json
import math
import os
import sys
import types
from pathlib import Path
from typing import Any, Callable

# Launcher pins.  The worker environment must already carry these values; the
# probe verifies and never writes them, because mutating the environment of the
# process under test would invalidate the observation.
_BASE_PINS: dict[str, str] = {
    "OPENBLAS_CORETYPE": "Haswell",
    "NPY_DISABLE_CPU_FEATURES": "X86_V4,AVX512_ICL,AVX512_SPR",
    "OPENBLAS_NUM_THREADS": "1",
    "OMP_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "BLIS_NUM_THREADS": "1",
    "NUMEXPR_NUM_THREADS": "1",
}
_SECTIONS: tuple[str, ...] = ("cpu", "libm", "wheels", "runtime", "probe")
_USAGE = "probe.py RUNTIME_PY ENVIRONMENT_JSON"
_RUNTIME_NAME = "dqad_readiness08_runtime"


def _sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 16), b""):
            digest.update(block)
    return digest.hexdigest()


def _env_mismatches(pins: dict[str, str]) -> dict[str, dict[str, str | None]]:
    """Read-only pin check; only pin keys are read (environ may hold private data)."""
    return {
        key: {"expected": wanted, "actual": os.environ.get(key)}
        for key, wanted in sorted(pins.items())
        if os.environ.get(key) != wanted
    }


def _load_runtime(path: str, expected_sha: str) -> types.ModuleType:
    source = Path(path).read_bytes()
    actual_sha = hashlib.sha256(source).hexdigest()
    if not hmac.compare_digest(actual_sha, expected_sha):
        raise ValueError(f"runtime digest mismatch: expected {expected_sha}, found {actual_sha}")
    module = types.ModuleType(_RUNTIME_NAME)
    module.__file__ = path
    sys.modules[_RUNTIME_NAME] = module
    # Execute only the verified bytes, avoiding cached bytecode and a second read.
    exec(compile(source, path, "exec"), module.__dict__)
    return module


def _jsonable(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if isinstance(value, float) and not math.isfinite(value):
        return repr(value)  # nonfinite values must never reach JSON stdout
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    return repr(value)  # opaque objects become inert text, never smuggled through


def _guarded(call: Callable[[], Any]) -> Any:
    try:
        return _jsonable(call())
    except Exception as exc:
        return {"status": "unknown", "error": type(exc).__name__}  # unknown, never equality


class _DlInfo(ctypes.Structure):
    _fields_ = [
        ("fname", ctypes.c_char_p),
        ("fbase", ctypes.c_void_p),
        ("sname", ctypes.c_char_p),
        ("saddr", ctypes.c_void_p),
    ]


def _libm_offsets() -> dict[str, Any]:
    """Resolve loaded-libm exp/log/pow offsets: symbol address minus object base."""
    unknown: dict[str, Any] = {"status": "unknown", "library": None, "offsets": {}}
    try:
        lib = ctypes.CDLL("libm.so.6")
        dladdr = ctypes.CDLL(None).dladdr  # dladdr lives in the already-loaded libc
        dladdr.restype = ctypes.c_int
        dladdr.argtypes = [ctypes.c_void_p, ctypes.POINTER(_DlInfo)]
        out: dict[str, Any] = {"status": "unknown", "library": None, "offsets": {}}
        for symbol in ("exp", "log", "pow"):
            # Address-only lookup; the pointer is never called.
            address = ctypes.cast(getattr(lib, symbol), ctypes.c_void_p).value
            info = _DlInfo()
            if address is None or not dladdr(address, ctypes.byref(info)) or info.fbase is None:
                return unknown  # unresolved variant evidence is a hold, not a guess
            out["offsets"][symbol] = hex(address - info.fbase)
            if info.fname is not None:
                out["library"] = os.fsdecode(info.fname).rsplit("/", 1)[-1]  # basename only
        out["status"] = "resolved"
        return out
    except Exception as exc:
        return {**unknown, "error": type(exc).__name__}


def _collect(runtime: types.ModuleType, wheel_names: list[str]) -> dict[str, Any]:
    return {
        "cpu": _guarded(runtime.cpu_evidence),
        "libm": _libm_offsets(),
        # probe() vectors are gathered even when inspection refuses below, so
        # the 90 binary64 patterns remain observable as the early check.
        "probe": _guarded(runtime.probe),
        "wheels": {name: _guarded(lambda bound=name: runtime.wheel(bound)) for name in wheel_names},
        "runtime": _guarded(runtime.inspect_runtime),
    }


def compare(expected: Any, actual: Any, path: str = "$") -> dict[str, Any] | None:
    """First exact, type-strict mismatch; None means equality.

    Type-strict leaves: bool never equals int, int never equals float.
    Dict handling reports missing (reference-only) and extra (target-only)
    keys; list length drift maps to missing/extra, so absent evidence degrades
    to a hold rather than a fabricated pass.
    """
    if type(expected) is not type(actual):
        return {"path": path, "kind": "type", "expected": expected, "actual": actual}
    if isinstance(expected, dict):
        for key in sorted(set(expected) - set(actual), key=repr):
            return {"path": f"{path}.{key}", "kind": "missing", "expected": expected[key], "actual": None}
        for key in sorted(set(actual) - set(expected), key=repr):
            return {"path": f"{path}.{key}", "kind": "extra", "expected": None, "actual": actual[key]}
        for key in sorted(expected, key=repr):
            mismatch = compare(expected[key], actual[key], f"{path}.{key}")
            if mismatch is not None:
                return mismatch
        return None
    if isinstance(expected, list):
        if len(expected) != len(actual):
            kind = "missing" if len(actual) < len(expected) else "extra"
            return {"path": path, "kind": kind, "expected": f"len={len(expected)}", "actual": f"len={len(actual)}"}
        for index, (wanted, found) in enumerate(zip(expected, actual)):
            mismatch = compare(wanted, found, f"{path}[{index}]")
            if mismatch is not None:
                return mismatch
        return None
    if expected != actual:
        return {"path": path, "kind": "value", "expected": expected, "actual": actual}
    return None


def _reference_holds(expected: dict[str, Any]) -> list[str]:
    """Reference completeness checks; a deficient reference is a hold, never a pass."""
    holds = [f"missing_section:{name}" for name in _SECTIONS if name not in expected]
    libm = expected.get("libm")
    if isinstance(libm, dict):
        # Variant fields must be verified when supplied; this adapter resolves
        # offsets only, so a provided-but-unverifiable variant field holds.
        if not isinstance(libm.get("offsets"), dict):
            holds.append("libm.offsets:missing")
        if "variants" in libm:
            holds.append("libm.variants:provided_but_unresolved")
    return holds


def _emit(payload: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(payload, sort_keys=True, default=repr, allow_nan=False) + "\n")


RUNTIME_SHA = "edf2de5cf06cd19056ee2fe337a8af602e2f7219e69b10fa673606c1de4e01ea"
ENV_SHA = "57c6147a8061230abb4702c72320f58586d986cb78681283d9901ed3a77e4f1b"


def diagnose(runtime, reference):
    """Check pins before numerical imports. Even a clean probe cannot release a suite."""
    if set(os.environ) - set(_BASE_PINS) - {"LC_CTYPE"}:
        return {"status": "hold", "reason": "extra environment fields"}
    bad = _env_mismatches(_BASE_PINS)
    if bad:
        key, values = next(iter(bad.items()))
        return {"status": "fail", "mismatch": {"path": key, **values}}
    if sys.version_info[:3] != (3, 14, 4) or not __debug__ or os.uname().machine != "x86_64":
        return {
            "status": "hold",
            "expected": "x86_64 3.14.4 unoptimized",
            "actual": [os.uname().machine, sys.version, __debug__],
        }
    for name, want in runtime.VERSIONS.items():
        try:
            got = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            return {"status": "hold", "mismatch": {"path": name, "expected": want, "actual": "missing"}}
        if got != want:
            return {"status": "hold", "mismatch": {"path": name, "expected": want, "actual": got}}
    wheels = {name: runtime.wheel(name) for name in runtime.VERSIONS}
    wrong = compare(reference["wheels"], wheels, "$.wheels")
    if wrong:
        return {"status": "hold", "mismatch": wrong, "wheels": wheels}
    # The reference is fixed by digest. Check before comparing so two
    # equally incomplete inventories cannot produce a positive verdict.
    if len(reference["runtime"]["vectors"]) != 6 or any(
        len(bits) != 15 for bits in reference["runtime"]["vectors"].values()
    ):
        raise ValueError("missing reference vectors")
    live = runtime.inspect_runtime()
    evidence = _collect(runtime, sorted(wheels))
    # CPU capabilities and IFUNC addresses can differ on a different host.
    # Record both and require complete evidence. Never prune a reference vector.
    offsets = evidence["libm"]
    if (
        not isinstance(evidence["cpu"], list)
        or not evidence["cpu"]
        or offsets.get("status") != "resolved"
        or offsets.get("library") != "libm.so.6"
        or set(offsets.get("offsets", {})) != {"exp", "log", "pow"}
    ):
        return {"status": "hold", "reason": "CPU or libm evidence incomplete", "evidence": evidence}
    checks = (
        ("probe", reference["runtime"]["vectors"], evidence["probe"]),
        ("first", reference["runtime"], live),
        ("runtime", reference["runtime"], evidence["runtime"]),
        ("wheels", wheels, evidence["wheels"]),
    )
    for name, expected, found in checks:
        mismatch = compare(expected, found, "$." + name)
        if mismatch:
            return {"status": "fail", "mismatch": mismatch, "evidence": evidence}
    return {"status": "pass", "evidence": evidence}


def machine():
    """Record CPU and live ELF identity even when the wheel set cannot load."""
    flags = next(
        (
            line.split(":", 1)[1].split()
            for line in Path("/proc/cpuinfo").read_text().splitlines()
            if line.startswith("flags")
        ),
        [],
    )
    mapped = {}
    for line in Path("/proc/self/maps").read_text().splitlines():
        name = line.split()[-1]
        if name.endswith(("/libm.so.6", "/libc.so.6")):
            mapped[Path(name).name] = _sha256_file(name)
    return dict(
        flags=sorted(flags),
        glibc=os.confstr("CS_GNU_LIBC_VERSION"),
        elf=mapped,
        arch=os.uname().machine,
        libm=_libm_offsets(),
        python=[sys.version, _sha256_file(sys.executable)],
    )


def checked(runtime, reference):
    """Preserve system identity on a dependency hold, without retry or install."""
    host = machine()
    if not host["flags"] or not host["glibc"] or set(host["elf"]) != {"libc.so.6", "libm.so.6"}:
        return {"status": "hold", "machine": host, "reason": "missing machine evidence"}
    try:
        report = diagnose(runtime, reference)
    except Exception as exc:
        report = {"status": "hold", "reason": type(exc).__name__, "detail": str(exc)}
    return dict(report, machine=host)


def main(argv):
    """Emit one report for a fresh process without writing into its environment."""
    if len(argv) != 3 or not sys.flags.isolated or not sys.dont_write_bytecode:
        _emit({"status": "error", "usage": "python -I -B " + _USAGE})
        return 3
    try:
        original = Path(argv[2]).read_bytes()
        if hashlib.sha256(original).hexdigest() != ENV_SHA:
            raise ValueError("reference digest")
        reference = json.loads(original)
        runtime = _load_runtime(argv[1], RUNTIME_SHA)
        result = checked(runtime, reference)
    except Exception as exc:
        result = {"status": "hold", "reason": type(exc).__name__, "detail": str(exc)}
    _emit(result)
    return {"pass": 0, "fail": 1, "hold": 2}[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
