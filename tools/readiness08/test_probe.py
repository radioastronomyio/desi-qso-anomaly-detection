# Script Name  : test_probe.py
# Description  : DESI QSO synthetic readiness
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT (integration) for radioastronomyio
# Created      : 2027-01-01
# Usage        : See the adjacent README.
"""Synthetic pytest coverage for the 8.1 probe adapter.

Every case is manufactured: no real runtime module, host probe, wheel or
library is ever touched.  The ctypes/dladdr path is monkeypatched, the pinned
runtime surface is exercised through in-memory doubles, and the digest guard
uses a one-line synthetic module written to tmp_path (never the real runtime
file).  Independent checks live in other modules.
"""

import json
import sys

import pytest

try:  # package-relative when staged under tools/readiness08, flat otherwise
    from . import probe
except ImportError:  # pragma: no cover - flat test layout
    import probe

KEYS = ("exp", "log", "pow", "math.exp", "math.log", "math.pow")
_POOL_A = {"library": "libopenblas Synthetic_0", "version": "0.3.31.dev", "threads": 1, "coretype": "Haswell"}
_POOL_B = {"library": "libopenblas Synthetic_1", "version": "0.3.34.106.0", "threads": 1, "coretype": "Haswell"}
_FAKE_LIBM = {
    "status": "resolved",
    "library": "libmfixture.so",
    "offsets": {"exp": "0x10", "log": "0x20", "pow": "0x30"},
}
_WHEELS = {"numpy": ["9.9.9", "ab" * 32, "cd" * 32], "scipy": ["8.8.8", "ef" * 32, "12" * 32]}


def vectors(seed: int) -> dict[str, list[str]]:
    """90 deterministic big-endian double hex strings; low nibble pinned to 0 so
    the final hex digit flip used below is exactly a one-bit mutation."""
    return {key: [f"{seed:02x}{index:013x}0" for index in range(15)] for key in KEYS}


def expected_evidence() -> dict:
    return {
        "cpu": {"flags": {"avx2": True, "avx512f": False}, "arch": "x86_64"},
        "libm": dict(_FAKE_LIBM),
        "probe": vectors(0x11),
        "wheels": json.loads(json.dumps(_WHEELS)),
        "runtime": {
            "pools": [dict(_POOL_A), dict(_POOL_B)],
            "targets": {"exp": "glibc", "log": "glibc", "pow": "glibc"},
            "baseline": "X86_V2",
            "enabled": ["X86_V3"],
            "glibc": "2.43",
            "libm": "abcd1234",
            "rounding": "tonearest",
            "vectors": vectors(0x11),
            "python": ["3.14.4", "9f" * 32],
            "arch": "x86_64",
            "dtype": ["float64"],
        },
    }


class FakeRuntime:
    """In-memory double exposing exactly the adapter's pinned-runtime surface."""

    def __init__(self, *, fail_cpu=False, fail_inspect=False, fail_wheel=(), vectors_override=None):
        self.fail_cpu = fail_cpu
        self.fail_inspect = fail_inspect
        self.fail_wheel = set(fail_wheel)
        self._vectors = vectors_override if vectors_override is not None else vectors(0x11)

    def cpu_evidence(self):
        if self.fail_cpu:
            raise RuntimeError("synthetic cpu refusal")
        return json.loads(json.dumps(expected_evidence()["cpu"]))

    def probe(self):
        return json.loads(json.dumps(self._vectors))

    def wheel(self, name):
        if name in self.fail_wheel:
            raise RuntimeError(f"synthetic wheel refusal: {name}")
        return list(_WHEELS[name])

    def inspect_runtime(self):
        if self.fail_inspect:
            raise RuntimeError("synthetic inspection refusal")
        return json.loads(json.dumps(expected_evidence()["runtime"]))


@pytest.fixture(autouse=True)
def no_real_libm(monkeypatch):
    """Unit tests never touch host ctypes/dladdr or any loaded object."""
    monkeypatch.setattr(probe, "_libm_offsets", lambda: json.loads(json.dumps(_FAKE_LIBM)))


@pytest.fixture
def clean_modules():
    yield
    sys.modules.pop(probe._RUNTIME_NAME, None)


def collected(rt: FakeRuntime) -> dict:
    return probe._collect(rt, sorted(_WHEELS))


def test_full_vectors_and_sections_match():
    evidence = collected(FakeRuntime())
    assert probe.compare(expected_evidence(), evidence) is None
    flat = [item for values in evidence["probe"].values() for item in values]
    assert len(flat) == 90 and all(len(item) == 16 for item in flat)


def test_altered_last_bit_is_first_mismatch():
    evidence = collected(FakeRuntime())
    flipped = "1" if evidence["probe"]["exp"][14][-1] == "0" else "0"
    evidence["probe"]["exp"][14] = evidence["probe"]["exp"][14][:-1] + flipped
    mismatch = probe.compare(expected_evidence(), evidence)
    assert mismatch["kind"] == "value" and mismatch["path"] == "$.probe.exp[14]"
    assert mismatch["expected"] != mismatch["actual"] and mismatch["actual"].endswith(flipped)


def test_row_permutation_fails_in_order():
    evidence = collected(FakeRuntime())
    swapped = evidence["probe"]["log"][:]
    swapped[0], swapped[1] = swapped[1], swapped[0]
    evidence["probe"]["log"] = swapped
    mismatch = probe.compare(expected_evidence(), evidence)
    assert mismatch["kind"] == "value" and mismatch["path"] == "$.probe.log[0]"


def test_missing_dependency_is_unknown_never_equal():
    evidence = collected(FakeRuntime(fail_wheel=("scipy",)))
    assert evidence["wheels"]["scipy"]["status"] == "unknown"  # marker, not a guess
    mismatch = probe.compare(expected_evidence(), evidence)
    # Refused evidence can never compare equal; the record is never fabricated.
    assert mismatch["path"] == "$.wheels.scipy" and mismatch["actual"]["status"] == "unknown"
    absent = collected(FakeRuntime(vectors_override={k: v for k, v in vectors(0x11).items() if k != "pow"}))
    mismatch = probe.compare(expected_evidence(), absent)
    # A wholly absent section is "missing", which the adapter maps to a hold.
    assert mismatch["kind"] == "missing" and mismatch["path"] == "$.probe.pow"


def test_wrong_library_fails():
    evidence = collected(FakeRuntime())
    evidence["libm"]["library"] = "libmother.so"
    mismatch = probe.compare(expected_evidence(), evidence)
    assert mismatch["kind"] == "value" and mismatch["path"] == "$.libm.library"


def test_unresolved_libm_offsets_never_equal(monkeypatch):
    monkeypatch.setattr(
        probe, "_libm_offsets", lambda: {"status": "unknown", "library": None, "offsets": {}, "error": "OSError"}
    )
    evidence = probe._collect(FakeRuntime(), sorted(_WHEELS))
    mismatch = probe.compare(expected_evidence(), evidence)
    assert mismatch["kind"] == "extra" and mismatch["path"] == "$.libm.error"


def test_extra_target_fails():
    evidence = collected(FakeRuntime())
    evidence["runtime"]["targets"]["extra_fn"] = "glibc"
    mismatch = probe.compare(expected_evidence(), evidence)
    assert mismatch["kind"] == "extra" and mismatch["path"] == "$.runtime.targets.extra_fn"


def test_pool_drift():
    expected = expected_evidence()
    lost = collected(FakeRuntime())
    lost["runtime"]["pools"] = [dict(_POOL_A)]  # a missing pool after imports
    mismatch = probe.compare(expected, lost)
    assert mismatch["kind"] == "missing" and mismatch["path"] == "$.runtime.pools"
    rethreaded = collected(FakeRuntime())
    rethreaded["runtime"]["pools"][1]["threads"] = 4
    mismatch = probe.compare(expected, rethreaded)
    assert mismatch["kind"] == "value" and mismatch["path"] == "$.runtime.pools[1].threads"


def test_flags_missing_is_hold():
    evidence = collected(FakeRuntime(fail_cpu=True))
    assert evidence["cpu"]["status"] == "unknown"
    mismatch = probe.compare(expected_evidence(), evidence)
    assert mismatch["kind"] == "missing" and mismatch["path"].startswith("$.cpu.")


def test_inspection_refusal_still_yields_probe_vectors():
    evidence = collected(FakeRuntime(fail_inspect=True))
    assert evidence["probe"] == vectors(0x11)  # 90 patterns survive refusal
    assert evidence["runtime"]["status"] == "unknown"  # refusal recorded, never faked
    mismatch = probe.compare(expected_evidence(), evidence)
    # No successful fallback: the refused section still blocks a pass even
    # though every other section matches exactly.
    assert mismatch["kind"] == "missing" and mismatch["path"].startswith("$.runtime.")


def test_variant_drift_holds():
    expected = expected_evidence()
    expected["libm"]["variants"] = {"exp": "synthetic-ifma"}
    assert "libm.variants:provided_but_unresolved" in probe._reference_holds(expected)
    expected["libm"].pop("offsets")
    assert "libm.offsets:missing" in probe._reference_holds(expected)
    assert probe._reference_holds(expected_evidence()) == []


def test_missing_reference_section_holds():
    expected = expected_evidence()
    expected.pop("probe")
    assert "missing_section:probe" in probe._reference_holds(expected)


def test_compare_type_strictness_and_shapes():
    assert probe.compare({"a": True}, {"a": 1})["kind"] == "type"  # bool is not int
    assert probe.compare({"a": 0}, {"a": 0.0})["kind"] == "type"  # int is not float
    assert probe.compare([1, 2], {"0": 1})["kind"] == "type"  # list is not dict
    assert probe.compare({"a": [1]}, {"a": (1,)})["kind"] == "type"  # list is not tuple


def test_env_pin_check(monkeypatch):
    pins = dict(probe._BASE_PINS)
    for key, value in pins.items():
        monkeypatch.setenv(key, value)
    assert probe._env_mismatches(pins) == {}
    monkeypatch.setenv("OMP_NUM_THREADS", "8")
    mismatches = probe._env_mismatches(pins)
    assert set(mismatches) == {"OMP_NUM_THREADS"}
    assert mismatches["OMP_NUM_THREADS"] == {"expected": "1", "actual": "8"}
    monkeypatch.delenv("OPENBLAS_CORETYPE")
    assert probe._env_mismatches(pins)["OPENBLAS_CORETYPE"]["actual"] is None


_SYNTHETIC_MODULE = "MARKER = 'synthetic-ok'\n"


def test_load_runtime_digest_guard(tmp_path, clean_modules):
    module_path = tmp_path / "runtime_stub.py"
    module_path.write_text(_SYNTHETIC_MODULE, encoding="utf-8")
    good = probe._sha256_file(str(module_path))
    with pytest.raises(ValueError, match="digest mismatch"):
        probe._load_runtime(str(module_path), "0" * 64)  # wrong digest: never executed
    assert probe._RUNTIME_NAME not in sys.modules  # guard fires before any exec
    module = probe._load_runtime(str(module_path), good)
    assert module.MARKER == "synthetic-ok"
    assert sys.modules[probe._RUNTIME_NAME] is module


def test_diagnose_without_environment_or_distributions(monkeypatch):
    """Prove failure happens before any numerical import or target calculation."""
    from types import SimpleNamespace

    for key in list(probe.os.environ):
        monkeypatch.delenv(key)
    module = SimpleNamespace(VERSIONS={"missing_test_package": "0.0"})
    with monkeypatch.context() as patch:
        patch.delenv("OPENBLAS_CORETYPE", raising=False)
        assert probe.diagnose(module, {})["status"] == "fail"
    for key, value in probe._BASE_PINS.items():
        monkeypatch.setenv(key, value)
    assert probe.diagnose(module, {})["status"] == "hold"


def test_safe_number_and_encoded_unknown():
    assert probe._jsonable([0.5, float("nan")]) == [0.5, "nan"]
