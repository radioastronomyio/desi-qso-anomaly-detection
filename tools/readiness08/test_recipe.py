# Script Name  : test_recipe.py
# Description  : DESI QSO synthetic readiness
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT (integration) for radioastronomyio
# Created      : 2027-01-01
# Usage        : See the adjacent README.
"""Focused synthetic pytest for image.py and runner.py (gate 8.2).

All fixtures are invented: files exist only under tmp_path, digests are
computed from those synthetic bytes, and no engine, host, network or
subprocess is ever touched.  The runner is exercised purely through injected
delegates, including a recording launch double, so the passing control and
every mutation below check orchestration logic only.
"""

import hashlib
import os

import pytest

try:
    from . import image, runner
except ImportError:  # pragma: no cover - flat layout
    import image
    import runner


def hexdig(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def pinned(value: int) -> str:
    return f"{value:02x}" * 32  # synthetic digest-shaped pin, not real content


def base_records() -> list[dict[str, str]]:
    return [
        {
            "source": "runtime/bin/python3.14",
            "destination": image.INTERPRETER_DEST,
            "sha256": pinned(1),
            "kind": "interpreter",
        },
        {
            "source": "runtime/lib/ld.so",
            "destination": "/lib64/ld-linux-x86-64.so.2",
            "sha256": pinned(2),
            "kind": "loader",
        },
        {"source": "runtime/lib/libm.so.6", "destination": "/lib64/libm.so.6", "sha256": pinned(3), "kind": "libm"},
        {"source": "runtime/lib/libc.so.6", "destination": "/lib64/libc.so.6", "sha256": pinned(4), "kind": "glibc"},
        {
            "source": "wheels/numpy-9.9.9.whl",
            "destination": "/opt/qual/wheels/numpy-9.9.9.whl",
            "sha256": pinned(5),
            "kind": "wheel",
        },
        {"source": "scripts/08_qualify.py", "destination": image.LAUNCHER_DEST, "sha256": pinned(6), "kind": "project"},
        {
            "source": "src/dqad_qualification/__init__.py",
            "destination": image.WORKER_PREFIX + "__init__.py",
            "sha256": pinned(7),
            "kind": "project",
        },
        {
            "source": "src/dqad_qualification/core.py",
            "destination": image.WORKER_PREFIX + "core.py",
            "sha256": pinned(8),
            "kind": "project",
        },
    ]


def make_input(tmp_path) -> str:
    root = tmp_path / "sealed"
    for record in base_records():
        target = root / record["source"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(record["source"].encode())  # invented content only
    return str(root)


def stamped_records(root: str) -> list[dict[str, str]]:
    records = base_records()
    for record in records:
        with open(os.path.join(root, record["source"]), "rb") as handle:
            record["sha256"] = hexdig(handle.read())
    return records


MUTATIONS = [
    ("missing_kinds", lambda recs: recs[:1] + recs[2:]),  # loader dropped
    ("duplicate_destination", lambda recs: recs + [dict(recs[0])]),
    ("duplicate_source", lambda recs: recs + [{**recs[0], "destination": "/opt/qual/dup"}]),
    ("unsafe_source", lambda recs: [{**recs[0], "source": "../outside"}] + recs[1:]),
    ("destination_outside_allowlist", lambda recs: [{**recs[0], "destination": "/etc/passwd"}] + recs[1:]),
    ("bad_digest", lambda recs: [{**recs[0], "sha256": pinned(1)[:-1]}] + recs[1:]),
    ("unknown_kind", lambda recs: [{**recs[0], "kind": "kernel"}] + recs[1:]),
    ("missing_interpreter", lambda recs: [{**recs[0], "destination": "/runtime/bin/python3.13"}] + recs[1:]),
    ("missing_launcher", lambda recs: recs[:5] + [{**recs[5], "destination": "/opt/qual/other.py"}] + recs[6:]),
    (
        "missing_worker_package",
        lambda recs: (
            recs[:6]
            + [
                {**recs[6], "destination": "/opt/qual/src/other/__init__.py"},
                {**recs[7], "destination": "/opt/qual/src/other/core.py"},
            ]
        ),
    ),
    ("record_shape", lambda recs: [{**recs[0], "note": "extra"}] + recs[1:]),
]


@pytest.mark.parametrize("code, mutate", MUTATIONS)
def test_manifest_mutation_refused(code, mutate):
    with pytest.raises(ValueError, match=code):
        image.validate_manifest(mutate(base_records()))


def test_stage_valid_control(tmp_path):
    sealed = make_input(tmp_path)
    records = stamped_records(sealed)
    context = str(tmp_path / "context")
    inventory = image.stage_context(records, sealed, context)
    assert [row["destination"] for row in inventory] == sorted(row["destination"] for row in inventory)
    recipe = (tmp_path / "context" / "Dockerfile").read_text(encoding="utf-8")
    assert recipe == image.render_recipe(image.validate_manifest(records))
    assert recipe.startswith("FROM scratch\n") and json_copies(recipe)
    staged = {
        os.path.relpath(os.path.join(dp, name), context) for dp, _, names in os.walk(context) for name in names
    } - {"Dockerfile", "inventory.json"}
    assert staged == {record["destination"].lstrip("/") for record in base_records()}
    assert 'COPY --chmod=555 ["runtime/bin/python3.14"' in recipe


def json_copies(recipe: str) -> bool:
    body = recipe.splitlines()[1:-2]
    return (
        all(line.startswith("COPY --chmod=") and " [" in line and line.endswith("]") for line in body)
        and len(body) == 8
    )


def test_input_data_and_link_escape_refused(tmp_path):
    sealed = make_input(tmp_path)
    records = stamped_records(sealed)
    victim = os.path.join(sealed, records[0]["source"])
    with open(victim, "wb") as handle:
        handle.write(b"tampered")  # input changed after the digest was pinned
    with pytest.raises(ValueError, match="digest_mismatch"):
        image.stage_context(records, sealed, str(tmp_path / "ctx-a"))
    outside = tmp_path / "outside.txt"
    outside.write_bytes(b"x")
    os.unlink(victim)
    os.symlink(outside, victim)  # link escaping the sealed root: refused, not followed
    with pytest.raises(ValueError, match="source_not_plain_file"):
        image.stage_context(records, sealed, str(tmp_path / "ctx-b"))


def canonical_commands(output_root="/out"):
    return [
        [image.INTERPRETER_DEST, "-I", "-B", "scripts/08_qualify.py", action, suite, f"{output_root}/{suite}-{i}"]
        for suite in ("06", "07")
        for i in [1, 2]
        for action in ("create", "verify")
    ]


def base_policy() -> dict:
    return {
        "image": "sha256:" + "ab" * 32,
        "network": "none",
        "user": "65534",
        "readonly_rootfs": True,
        "capabilities": [],
        "mounts": [{"target": "/", "mode": "ro"}, {"target": "/out", "mode": "rw"}, {"target": "/tmp", "mode": "rw"}],
        "output_root": "/out",
        "tmp_root": "/tmp",
        "tmp_size_bytes": 1 << 20,
        "output_size_bytes": 1 << 29,
        "commands": canonical_commands(),
    }


POLICY_MUTATIONS = [
    ("network_not_none", {"network": "bridge"}),
    ("unprivileged_required", {"user": "root"}),
    ("hardening_settings", {"readonly_rootfs": False}),
    ("image_not_pinned", {"image": "latest"}),
    ("tmp_not_bounded", {"tmp_size_bytes": 0}),
    ("shared_writable_target", {"tmp_root": "/out"}),
    ("mount_inventory", {"mounts": base_policy()["mounts"] + [{"target": "/data", "mode": "ro"}]}),  # extra mount
    ("mount_inventory", {"mounts": [dict(m, mode="rw") if m["target"] == "/" else m for m in base_policy()["mounts"]]}),
    ("command_argv", {"commands": base_policy()["commands"][:-1]}),  # dropped final verify
    ("command_argv", {"commands": [cmd + ["-p", "no:cacheprovider"] for cmd in base_policy()["commands"]]}),
]


@pytest.mark.parametrize("code, patch", POLICY_MUTATIONS)
def test_policy_mutation_refused(code, patch):
    with pytest.raises(ValueError, match=code):
        image.validate_run_policy({**base_policy(), **patch})


def ref_files(suite: str) -> list[dict[str, str]]:
    return [
        {"path": f"/data/{suite}/alpha", "sha256": hexdig(f"{suite}alpha".encode()), "mode": "0o444"},
        {"path": f"/data/{suite}/beta", "sha256": hexdig(f"{suite}beta".encode()), "mode": "0o555"},
    ]


def observed(files: list[dict[str, str]]) -> list[dict[str, object]]:
    return [{"path": row["path"], "sha256": row["sha256"], "mode": row["mode"], "link": False} for row in files]


def build_config():
    hosts = ["ml01a", "ml01b"]
    roots = {
        host: {"06": [f"/out/{host}/06a", f"/out/{host}/06b"], "07": [f"/out/{host}/07a", f"/out/{host}/07b"]}
        for host in hosts
    }
    references = {suite: {"files": ref_files(suite)} for suite in ("06", "07")}
    suite_by_root = {root: suite for host in hosts for suite, pair in roots[host].items() for root in pair}
    calls: list[list[str]] = []

    def launch(argv, host):
        calls.append(list(argv))
        if argv[4] == "create":
            return {
                "status": "pass",
                "image": "sha256:" + "ab" * 32,
                "timings": [{"seconds": 1}],
                "receipts": [{"id": "r"}],
            }
        return {
            "status": "pass",
            "image": "sha256:" + "ab" * 32,
            "timings": [{"seconds": 2}],
            "receipts": [{"id": "t"}],
        }

    delegates = {
        "probe": lambda host: {"status": "pass"},
        "pins": lambda host: {"status": "pass"},
        "mounts": lambda host: {"status": "pass"},
        "launch": launch,
        "scan_root": lambda host, root: observed(references[suite_by_root[root]]["files"]),
        "timing": lambda record: True,
        "receipts": lambda record: True,
    }
    config = {
        "hosts": hosts,
        "roots": roots,
        "references": references,
        "image_digests": {host: "sha256:" + "ab" * 32 for host in hosts},
        "delegates": delegates,
    }
    return config, calls


def test_valid_control_passes():
    config, calls = build_config()
    result = runner.run_orchestration(config)
    assert result.status == "pass" and not result.failures and not result.pending
    assert len(result.plans) == 16 and len(calls) == 16
    assert calls[0] == [image.INTERPRETER_DEST, "-I", "-B", "scripts/08_qualify.py", "create", "06", "/out/ml01a/06a"]
    assert calls[1][4] == "verify" and calls[1][6] == "/out/ml01a/06a"


def test_one_missing_host_refused():
    config, _ = build_config()
    with pytest.raises(ValueError, match="two distinct"):
        runner.plan_runs(["ml01a"], config["roots"])
    with pytest.raises(ValueError, match="two distinct"):
        runner.plan_runs(["ml01a", "ml01a"], config["roots"])
    with pytest.raises(ValueError, match="image_digests"):
        runner.run_orchestration({**config, "image_digests": {"ml01a": config["image_digests"]["ml01a"]}})


def test_probe_failure_prevents_launch_calls():
    config, calls = build_config()
    config["delegates"]["probe"] = lambda host: {"status": "fail"} if host == "ml01a" else {"status": "pass"}
    result = runner.run_orchestration(config)
    assert result.status == "pending" and "ml01a:probe" in result.pending and not result.failures
    assert not any("/out/ml01a/" in " ".join(argv) for argv in calls)  # held host never launched
    config2, calls2 = build_config()

    def pins(host):
        if host == "ml01b":
            raise RuntimeError("synthetic pins refusal")
        return {"status": "pass"}

    config2["delegates"]["pins"] = pins
    result2 = runner.run_orchestration(config2)
    assert result2.status == "pending" and "ml01b:pins" in result2.pending
    assert not any("/out/ml01b/" in " ".join(argv) for argv in calls2)


def test_unexpected_file_fails_and_blocks_verify():
    config, calls = build_config()
    base_scan = config["delegates"]["scan_root"]
    extra = {"path": "/data/06/gamma", "sha256": hexdig(b"gamma"), "mode": "0o444", "link": False}
    config["delegates"]["scan_root"] = lambda host, root: (
        base_scan(host, root) + [extra] if root == "/out/ml01a/06a" else base_scan(host, root)
    )
    result = runner.run_orchestration(config)
    assert result.status == "fail" and any(f["field"].endswith("extra_file") for f in result.failures)
    assert not any(argv[4] == "verify" and argv[6] == "/out/ml01a/06a" for argv in calls)
    assert len(calls) == 1  # first error must stop both hosts


def test_altered_bit_in_recorded_bytes_fails():
    config, _ = build_config()
    base_scan = config["delegates"]["scan_root"]

    def scan(host, root):
        rows = base_scan(host, root)
        if root == "/out/ml01a/06a":
            first = rows[0]  # single-nibble flip: the altered-bit analog for typed bytes
            first["sha256"] = ("1" if first["sha256"][0] == "0" else "0") + first["sha256"][1:]
        return rows

    config["delegates"]["scan_root"] = scan
    result = runner.run_orchestration(config)
    assert result.status == "fail" and any(f["field"].endswith(":bytes[/data/06/alpha]") for f in result.failures)


def test_resealed_mismatch_and_symlink_fail():
    for patch_rows, code in (
        (lambda rows: [{**rows[0], "mode": "0o400"}] + rows[1:], ":bytes[/data/06/alpha]"),
        (lambda rows: [{**rows[0], "link": True}] + rows[1:], ":symlink"),
    ):
        config, _ = build_config()
        base_scan = config["delegates"]["scan_root"]
        config["delegates"]["scan_root"] = lambda host, root, patch_rows=patch_rows: (
            patch_rows(observed(ref_files("06"))) if root == "/out/ml01a/06a" else base_scan(host, root)
        )
        result = runner.run_orchestration(config)
        assert result.status == "fail" and any(f["field"].endswith(code) for f in result.failures)


def test_incomplete_inventory_fails():
    config, calls = build_config()
    base_scan = config["delegates"]["scan_root"]
    config["delegates"]["scan_root"] = lambda host, root: (
        base_scan(host, root)[1:] if root == "/out/ml01a/06a" else base_scan(host, root)
    )
    result = runner.run_orchestration(config)
    assert result.status == "fail" and any(item["field"].endswith("missing_file") for item in result.failures)
    assert not any(argv[4] == "verify" and argv[6] == "/out/ml01a/06a" for argv in calls)


def test_unordered_or_duplicated_reference_rejected():
    config, _ = build_config()
    flipped = {**config["references"], "06": {"files": list(reversed(ref_files("06")))}}
    with pytest.raises(ValueError, match="pre-sorted"):
        runner.run_orchestration({**config, "references": flipped})
    dup = ref_files("07") + [{"path": ref_files("07")[0]["path"], "sha256": hexdig(b"d"), "mode": "0o444"}]
    with pytest.raises(ValueError, match="unique"):
        runner.run_orchestration({**config, "references": {**config["references"], "07": {"files": dup}}})


@pytest.mark.parametrize("missing", ["timings", "receipts"])
@pytest.mark.parametrize("stage", ["create", "verify"])
def test_missing_proof_never_passes(missing, stage):
    config, calls = build_config()
    original = config["delegates"]["launch"]

    def launch(argv, host):
        result = original(argv, host)
        if stage == argv[4]:
            del result[missing]
        return result

    config["delegates"]["launch"] = launch
    result = runner.run_orchestration(config)
    assert result.status == "pending" and len(calls) == (1 if stage == "create" else 2)


def test_reject_duplicate_observed_path():
    config, _ = build_config()
    original = config["delegates"]["scan_root"]

    def duplicate(host, root):
        rows = original(host, root)
        return rows + [rows[0]]

    config["delegates"]["scan_root"] = duplicate
    assert runner.run_orchestration(config).status == "fail"
