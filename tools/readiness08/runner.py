# Script Name  : runner.py
# Description  : DESI QSO synthetic readiness
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT (integration) for radioastronomyio
# Created      : 2027-01-01
# Usage        : See the adjacent README.
"""Offline fixture orchestration for readiness gate 8.2.

Pure planner/validator: this module never spawns a process, touches a host or
invokes an engine.  Every side effect is an injected delegate supplied by the
coordinator: probe/pins/mounts gates, the private launcher, a root scanner and
the required timing/receipt validators.  Plans freeze before any launch, the
reference inventory is validated input known before the run and is never
derived from observed outputs, so no result can bless itself.  Missing
evidence stays "pending" and is never promoted to pass or equality.
"""

import re
from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Callable, Mapping, Sequence

try:
    from . import image
except ImportError:  # pragma: no cover - flat test layout
    import image

# Pin contract handed to the injected pins gate (values fixed by gate 8.1).
_PINS: dict[str, str] = {
    "OPENBLAS_CORETYPE": "Haswell",
    "NPY_DISABLE_CPU_FEATURES": "X86_V4,AVX512_ICL,AVX512_SPR",
    "OPENBLAS_NUM_THREADS": "1",
    "OMP_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "BLIS_NUM_THREADS": "1",
    "NUMEXPR_NUM_THREADS": "1",
}
_SUITES: tuple[str, ...] = ("06", "07")
_GATES: tuple[str, ...] = ("probe", "pins", "mounts")
_DELEGATES: tuple[str, ...] = _GATES + ("launch", "scan_root", "timing", "receipts")
_HEX = re.compile(r"[0-9a-f]{64}\Z")
_OCT = re.compile(r"0o[0-7]{3,4}\Z")


@dataclass(frozen=True)
class RootPlan:
    host: str
    suite: str
    root: str
    action: str  # frozen "create" then "verify" order
    argv: tuple[str, ...]


@dataclass(frozen=True)
class RunResult:
    status: str  # "pass" | "fail" | "pending"
    plans: tuple[RootPlan, ...]
    failures: tuple[dict[str, Any], ...]
    pending: tuple[str, ...]
    evidence: Mapping[str, Any]


def _fail(field: str, expected: Any, actual: Any) -> dict[str, Any]:
    return {"field": field, "expected": expected, "actual": actual}


def _abs_dir(value: Any, where: str) -> str:
    # Fresh roots and reference paths: normalized absolute directories, never
    # "/" and never containing ".." components.
    if (
        not isinstance(value, str)
        or not value.startswith("/")
        or value == "/"
        or set(value.split("/")[1:]) & {"", ".", ".."}
        or any(ord(c) < 32 for c in value)
    ):
        raise ValueError(f"{where}: not a normalized absolute path: {value!r}")
    return value


def plan_runs(hosts: Sequence[str], roots: Mapping[str, Mapping[str, Sequence[str]]]) -> tuple[RootPlan, ...]:
    if len(hosts) != 2 or len(set(hosts)) != 2 or any(not isinstance(item, str) or not item for item in hosts):
        raise ValueError("hosts: exactly two distinct host labels required")
    if set(roots) != set(hosts):
        raise ValueError("roots: unexpected host")
    plans: list[RootPlan] = []
    for host in sorted(hosts):
        if set(roots.get(host, {})) != set(_SUITES):
            raise ValueError(f"roots[{host}]: both suites {_SUITES} required")
        seen: list[str] = []
        for suite in _SUITES:
            if len(roots[host][suite]) != 2:
                raise ValueError(f"roots[{host}][{suite}]: exactly two fresh roots required")
            for root in roots[host][suite]:
                if not _abs_dir(root, f"roots[{host}][{suite}]").startswith("/out/"):
                    raise ValueError("outside output mount")
                seen.append(root)
        ordered = sorted(seen)
        if len(set(ordered)) != 4 or any(b.startswith(a + "/") for a in seen for b in seen):
            raise ValueError(f"roots[{host}]: roots must be fresh and disjoint: {ordered!r}")
        for suite in _SUITES:
            for root in roots[host][suite]:
                for action in ("create", "verify"):
                    plans.append(
                        RootPlan(
                            host,
                            suite,
                            root,
                            action,
                            (image.INTERPRETER_DEST, "-I", "-B", "scripts/08_qualify.py", action, suite, root),
                        )
                    )
    return tuple(plans)


def _validate_reference(references: Mapping[str, Any]) -> None:
    """Reference is frozen input, checked before any launch (no self blessing)."""
    if not isinstance(references, Mapping) or set(references) != set(_SUITES):
        raise ValueError(f"references: exactly suites {_SUITES} required")
    for suite, reference in references.items():
        files = reference.get("files") if isinstance(reference, Mapping) else None
        if not isinstance(files, list) or not files:
            raise ValueError(f"references[{suite}]: closed non-empty file list required")
        paths: list[str] = []
        for record in files:
            if (
                not isinstance(record, Mapping)
                or set(record) != {"path", "sha256", "mode"}
                or not _HEX.match(record["sha256"])
                or not _OCT.match(str(record["mode"]))
            ):
                raise ValueError(f"references[{suite}]: unpinned record shape or digest")
            paths.append(_abs_dir(record["path"], f"references[{suite}]"))
        if len(set(paths)) != len(paths) or paths != sorted(paths):
            raise ValueError(f"references[{suite}]: paths must be unique and pre-sorted")


def _check_inventory(observed: Any, suite: str, reference: Mapping[str, Any]) -> dict[str, Any] | None:
    if not isinstance(observed, list) or not observed:
        return _fail(f"{suite}:scan", "non-empty record list", "missing")
    found: dict[str, tuple[str, str]] = {}
    for record in observed:
        if not isinstance(record, Mapping) or set(record) != {"path", "sha256", "mode", "link"}:
            return _fail(f"{suite}:scan_record", "path/sha256/mode/link", record)
        if record["path"] in found:
            return _fail(f"{suite}:duplicate", "one file per path", record["path"])
        if record["link"] is not False:
            return _fail(f"{suite}:symlink", "regular file", record["path"])
        found[record["path"]] = (str(record["sha256"]), str(record["mode"]))
    expected = {f["path"]: (f["sha256"], str(f["mode"])) for f in reference["files"]}
    for path in sorted(set(expected) - set(found)):
        return _fail(f"{suite}:missing_file", path, "absent")
    for path in sorted(set(found) - set(expected)):
        return _fail(f"{suite}:extra_file", "closed inventory", path)
    for path in sorted(expected):
        if expected[path] != found[path]:
            return _fail(f"{suite}:bytes[{path}]", expected[path], found[path])
    return None


def _gate_ok(delegate: Callable[[str], Any], host: str) -> bool:
    try:
        result = delegate(host)
    except Exception:
        return False  # a crashing gate is not a pass; it becomes a hold
    return isinstance(result, Mapping) and result.get("status") == "pass"


def _launch(
    delegate: Callable[..., Any], plan: RootPlan, prefix: str, failures: list[dict[str, Any]], pending: list[str]
) -> Mapping[str, Any] | None:
    try:
        result = delegate(plan.argv, plan.host)
    except Exception as exc:
        failures.append(_fail(f"{prefix}{plan.action}", "pass", type(exc).__name__))
        return None
    if result is None:  # absent evidence stays pending, never equality
        pending.append(f"{prefix}{plan.action}:absent")
        return None
    if not isinstance(result, Mapping) or result.get("status") != "pass":
        failures.append(
            _fail(
                f"{prefix}{plan.action}", "pass", result.get("status") if isinstance(result, Mapping) else "malformed"
            )
        )
        return None
    return result


def _accept(check: Callable[[Any], Any], record: Any) -> bool:
    try:
        return check(record) is True
    except Exception:
        return False


def run_orchestration(config: Mapping[str, Any]) -> RunResult:
    """Plan, gate, launch via injected delegates and validate.  Data flow only."""
    delegates: Mapping[str, Any] = config["delegates"]
    absent = [name for name in _DELEGATES if not callable(delegates.get(name))]
    if absent:
        raise ValueError(f"delegates: required delegates absent: {absent}")
    plans = plan_runs(config["hosts"], config["roots"])
    references = deepcopy(config["references"])
    _validate_reference(references)  # frozen before any launch call
    digests: Mapping[str, str] = config["image_digests"]
    if (
        set(digests) != set(config["hosts"])
        or len(set(digests.values())) != 1
        or any(not isinstance(value, str) or not value.startswith("sha256:") for value in digests.values())
    ):
        raise ValueError("image_digests: one pinned sha256 digest shared by both hosts required")
    image_pin = image._pinned_digest(next(iter(digests.values())))
    failures = []
    pending = []
    evidence = {"image_digest": image_pin, "hosts": {}}
    for host in sorted(config["hosts"]):
        gates = {gate: _gate_ok(delegates[gate], host) for gate in _GATES}
        evidence["hosts"][host] = gates
        pending.extend(f"{host}:{name}" for name, ok in gates.items() if not ok)
    # Gate the pair together so an unavailable peer never triggers costly
    # suites on the other host. Every root stays tied to the host that ran it.
    if not pending:
        for plan in plans:
            prefix = f"{plan.host}:{plan.suite}:{plan.root}:{plan.action}:"
            result = _launch(delegates["launch"], plan, prefix, failures, pending)
            if result is None:
                break
            if result.get("image") != image_pin:
                failures.append(_fail(prefix + "image", image_pin, result.get("image")))
                break
            for kind, key in (("timing", "timings"), ("receipts", "receipts")):
                records = result.get(key)
                if not isinstance(records, list) or not records:
                    pending.append(prefix + key)
                elif not all(_accept(delegates[kind], record) for record in records):
                    failures.append(_fail(prefix + key, "valid", "refused"))
            # The scanner supplies a closed inventory after native envelope
            # checks. Re-read after verify too, so a rewritten root fails.
            try:
                snapshot = delegates["scan_root"](plan.host, plan.root)
                problem = _check_inventory(snapshot, plan.suite, references[plan.suite])
            except Exception as exc:
                problem = _fail(prefix + "scan", "verified inventory", type(exc).__name__)
            if problem:
                failures.append(problem)
            if pending or failures:
                break
    status = "fail" if failures else ("pending" if pending else "pass")
    return RunResult(status, plans, tuple(failures), tuple(pending), evidence)
