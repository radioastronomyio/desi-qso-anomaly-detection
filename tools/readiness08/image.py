# Script Name  : image.py
# Description  : DESI QSO synthetic readiness
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT (integration) for radioastronomyio
# Created      : 2027-01-01
# Usage        : See the adjacent README.
"""Deterministic allowlisted image recipe generation for readiness gate 8.2.

Builds an offline OCI recipe (FROM scratch + COPY JSON form) and a
deterministic file inventory from an explicitly allowlisted, hash-checked
manifest.  No engine is invoked and nothing is executed: this module only
stages a fresh build context under caller-supplied disposable directories.

Invariants:
* every input is pinned: safe relative source, normalized absolute image
  destination, and a 64-hex sha256 verified against the file's actual bytes;
* no wildcard copy, no host snapshot, no symlink and no path escape: a source
  link (including one escaping the input root) or a destination outside the
  approved image prefixes is a named refusal, never a warning;
* the fixed project-root command ``<pinned-python> -I -B scripts/08_qualify.py
  <action> <suite> <root>`` is preserved by requiring both launcher paths
  (interpreter and launcher script) plus the worker package layout;
* read-only sealed installed package files may be used only when recorded
  individually as inputs; they are read, never written;
* the operator run policy is validated as inert data (commands stay argv,
  no-network, unprivileged, no extra mounts, read-only rootfs, bounded temp)
  and is never executed by the builder.
"""

import hashlib
import hmac
import json
import os
import re
import shutil
import stat
from pathlib import Path, PurePosixPath
from typing import Any

REQUIRED_KINDS: tuple[str, ...] = ("interpreter", "loader", "libm", "glibc", "wheel", "project")
INTERPRETER_DEST = "/runtime/bin/python3.14"
PROJECT_ROOT = "/opt/qual"
LAUNCHER_DEST = PROJECT_ROOT + "/scripts/08_qualify.py"
WORKER_PREFIX = PROJECT_ROOT + "/src/dqad_qualification/"
APPROVED_PREFIXES: tuple[str, ...] = ("/runtime/", "/usr/lib/", "/lib64/", "/lib/", PROJECT_ROOT + "/")
RECORD_KEYS = frozenset({"source", "destination", "sha256", "kind"})
ACTIONS: tuple[str, ...] = ("create", "verify")
SUITES: tuple[str, ...] = ("06", "07")
MAX_TMP_BYTES = 1 << 30
_EXECUTE_MODE = 0o555
_DATA_MODE = 0o444


def _fail(code: str, expected: Any, actual: Any) -> ValueError:
    return ValueError(f"{code}: expected={expected!r} actual={actual!r}")


def _unsafe(path):
    # PurePosixPath preserves "..". A prefix test alone could copy outside
    # the build context or let a Docker wildcard pick up a second artifact.
    return (
        not path.parts
        or ".." in path.parts
        or any(ch in str(path) for ch in "*?[]$\\")
        or any(ord(ch) < 32 for ch in str(path))
    )


def _safe_relative(source: str) -> None:
    path = PurePosixPath(source)
    # Normalized equality rejects "", ".", "..", "//", trailing slashes and
    # any absolute form; glob characters forbid wildcard copying outright.
    if (
        not source
        or _unsafe(path)
        or path.is_absolute()
        or str(path) != source
        or "\\" in source
        or "*" in source
        or "?" in source
    ):
        raise _fail("unsafe_source", "normalized relative posix path", source)


def _safe_absolute(destination: str) -> None:
    path = PurePosixPath(destination)
    if (
        _unsafe(path)
        or not destination.startswith("/")
        or str(path) != destination
        or destination == "/"
        or "*" in destination
    ):
        raise _fail("unsafe_destination", "normalized absolute image path", destination)
    if not destination.startswith(APPROVED_PREFIXES):
        raise _fail("destination_outside_allowlist", APPROVED_PREFIXES, destination)


def validate_record(raw: Any) -> dict[str, str]:
    if not isinstance(raw, dict) or set(raw) != RECORD_KEYS:
        raise _fail("record_shape", sorted(RECORD_KEYS), sorted(raw) if isinstance(raw, dict) else type(raw).__name__)
    if any(not isinstance(raw[key], str) for key in RECORD_KEYS):
        raise _fail("record_types", "string fields", "non-string field")
    _safe_relative(raw["source"])
    _safe_absolute(raw["destination"])
    digest = raw["sha256"]
    if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
        raise _fail("bad_digest", "64 lower-case hex", digest)
    if raw["kind"] not in (*REQUIRED_KINDS, "library"):
        raise _fail("unknown_kind", (*REQUIRED_KINDS, "library"), raw["kind"])
    return {"source": raw["source"], "destination": raw["destination"], "sha256": digest, "kind": raw["kind"]}


def validate_manifest(records: Any) -> list[dict[str, str]]:
    """Normalize the manifest; any unpinned input is a named refusal."""
    if not isinstance(records, list) or not records:
        raise _fail("manifest_shape", "non-empty list", type(records).__name__)
    normalized = [validate_record(raw) for raw in records]
    kinds = {record["kind"] for record in normalized}
    missing = [kind for kind in REQUIRED_KINDS if kind not in kinds]
    if missing:
        raise _fail("missing_kinds", list(REQUIRED_KINDS), missing)
    destinations = [record["destination"] for record in normalized]
    set_dest = set(destinations)
    for destination in destinations:
        if any(str(parent) in set_dest for parent in PurePosixPath(destination).parents):
            raise ValueError("overlapping destination paths")
    if len(set(destinations)) != len(destinations):
        raise _fail("duplicate_destination", "unique", "repeated")
    if len({f["source"] for f in normalized}) != len(normalized):
        raise ValueError("duplicate_source")
    by_dest = {record["destination"]: record for record in normalized}
    # Both launcher paths and the worker layout must survive into the image so
    # the fixed command stays intact from the single project root.
    if by_dest.get(INTERPRETER_DEST, {}).get("kind") != "interpreter":
        raise _fail("missing_interpreter", INTERPRETER_DEST, "absent")
    if by_dest.get(LAUNCHER_DEST, {}).get("kind") != "project":
        raise _fail("missing_launcher", LAUNCHER_DEST, "absent")
    if not any(dest.startswith(WORKER_PREFIX) and by_dest[dest]["kind"] == "project" for dest in destinations):
        raise _fail("missing_worker_package", WORKER_PREFIX, "absent")
    return sorted(normalized, key=lambda record: record["destination"])


def _sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:  # read-only: sealed inputs are never written
        for block in iter(lambda: handle.read(1 << 16), b""):
            digest.update(block)
    return digest.hexdigest()


def stage_context(records: Any, input_root: str, context_root: str) -> list[dict[str, str]]:
    """Stage exactly the listed files into a fresh context; verify every byte.

    Sources may be read-only sealed installed package files, but each must be
    a regular file recorded individually in the manifest; links are refused
    rather than followed, and the copy is re-hashed after writing.
    """
    manifest = validate_manifest(records)
    if not Path(input_root).is_absolute() or not Path(context_root).is_absolute():
        raise ValueError("require absolute roots")
    real_input = os.path.realpath(input_root)
    context_abs = os.path.abspath(context_root)
    if os.path.realpath(context_abs) != context_abs or real_input != os.path.abspath(input_root):
        raise ValueError("linked root")
    if os.path.commonpath([context_abs, real_input]) in [context_abs, real_input]:
        raise ValueError("overlapping input and output")
    if not os.path.isdir(real_input):
        raise _fail("input_root_missing", "directory", input_root)
    if os.path.exists(context_abs) and (not os.path.isdir(context_abs) or os.listdir(context_abs)):
        raise _fail("context_not_fresh", "empty or absent", context_abs)
    inventory: list[dict[str, str]] = []
    for record in manifest:  # normalized and sorted by destination
        source = os.path.join(real_input, record["source"])
        if (
            os.path.realpath(source) != source
            or not os.path.isfile(source)
            or not stat.S_ISREG(os.stat(source).st_mode)
        ):
            raise _fail("source_not_plain_file", "regular non-link file", record["source"])
        real_source = os.path.realpath(source)
        if os.path.commonpath((real_source, real_input)) != real_input:
            raise _fail("source_escape", real_input, real_source)  # link escaping the root
        actual = _sha256_file(source)
        if not hmac.compare_digest(actual, record["sha256"]):
            raise _fail("digest_mismatch", record["sha256"], actual)
        target = os.path.join(context_abs, record["destination"].lstrip("/"))
        if not target.startswith(context_abs + os.sep):
            raise _fail("context_escape", context_abs, target)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(source, "rb") as reader, open(target, "xb") as writer:
            shutil.copyfileobj(reader, writer)
        copied = _sha256_file(target)  # content verified again after the copy
        if copied != record["sha256"]:
            raise _fail("copy_mismatch", record["sha256"], copied)
        mode = _EXECUTE_MODE if record["kind"] in ("interpreter", "loader") else _DATA_MODE
        # File modes and times inside the image are recipe inputs. Local ownership is preserved.
        os.utime(target, (0, 0))
        inventory.append({"destination": record["destination"], "sha256": record["sha256"], "mode": oct(mode)})
    inventory.sort(key=lambda record: record["destination"])
    with open(os.path.join(context_abs, "Dockerfile"), "w", encoding="utf-8") as handle:
        handle.write(render_recipe(manifest))
    with open(os.path.join(context_abs, "inventory.json"), "w", encoding="utf-8") as handle:
        json.dump(inventory, handle, sort_keys=True, indent=1)
        handle.write("\n")
    return inventory


def render_recipe(manifest: list[dict[str, str]]) -> str:
    """FROM scratch plus COPY JSON form; one exact file per line, no wildcards."""
    lines = ["FROM scratch"]
    for record in validate_manifest(manifest):
        mode = _EXECUTE_MODE if record["kind"] in ("interpreter", "loader") else _DATA_MODE
        lines.append(f"COPY --chmod={mode:o} " + json.dumps([record["destination"].lstrip("/"), record["destination"]]))
    lines.extend(["WORKDIR " + PROJECT_ROOT, "USER 65532:65532"])
    return "\n".join(lines) + "\n"


def _pinned_digest(value: Any) -> str:
    if (
        not isinstance(value, str)
        or not value.startswith("sha256:")
        or len(value) != 71
        or any(char not in "0123456789abcdef" for char in value[7:])
    ):
        raise _fail("image_not_pinned", "sha256:<64 hex>", value)
    return value


def _writable_dir(value: Any, code: str) -> str:
    if not isinstance(value, str) or not value.startswith("/") or str(PurePosixPath(value)) != value or value == "/":
        raise _fail(code, "normalized absolute directory", value)
    return value


def validate_run_policy(policy: Any) -> dict[str, Any]:
    """Validate inert operator settings; commands stay argv and never run."""
    if not isinstance(policy, dict):
        raise _fail("policy_shape", "object", type(policy).__name__)
    required = {
        "image",
        "network",
        "user",
        "readonly_rootfs",
        "capabilities",
        "mounts",
        "output_root",
        "tmp_root",
        "tmp_size_bytes",
        "output_size_bytes",
        "commands",
    }
    if set(policy) != required:
        raise _fail("policy_fields", sorted(required), sorted(policy))
    _pinned_digest(policy["image"])
    if policy["network"] != "none":
        raise _fail("network_not_none", "none", policy["network"])
    if not isinstance(policy["user"], str) or not re.fullmatch(r"[1-9][0-9]{0,8}(?::[1-9][0-9]{0,8})?", policy["user"]):
        raise _fail("unprivileged_required", "non-root user", policy["user"])
    if policy["readonly_rootfs"] is not True or policy["capabilities"] != []:
        raise _fail(
            "hardening_settings",
            {"readonly_rootfs": True, "capabilities": []},
            {"readonly_rootfs": policy["readonly_rootfs"], "capabilities": policy["capabilities"]},
        )
    output_root = _writable_dir(policy["output_root"], "bad_output_root")
    tmp_root = _writable_dir(policy["tmp_root"], "bad_tmp_root")
    if type(policy["output_size_bytes"]) is not int or not 0 < policy["output_size_bytes"] <= 4 * (1 << 30):
        raise ValueError("unbounded output")
    if output_root != "/out" or tmp_root != "/tmp":
        raise _fail("shared_writable_target", "distinct", output_root)
    size = policy["tmp_size_bytes"]
    if type(size) is not int or not 0 < size <= MAX_TMP_BYTES:
        raise _fail("tmp_not_bounded", f"0 < bytes <= {MAX_TMP_BYTES}", size)
    if not isinstance(policy["mounts"], list):
        raise _fail("mount_inventory_shape", "list", type(policy["mounts"]).__name__)
    seen: dict[str, str] = {}
    for mount in policy["mounts"]:
        if not isinstance(mount, dict) or set(mount) != {"target", "mode"}:
            raise _fail("mount_record_shape", {"target", "mode"}, mount)
        if mount["mode"] not in ("ro", "rw"):
            raise _fail("mount_mode", "ro|rw", mount["mode"])
        if mount["target"] in seen:
            raise _fail("duplicate_mount", "unique", mount["target"])
        seen[mount["target"]] = mount["mode"]
    # The mount inventory is exact: root read-only plus the two declared
    # writable targets; any additional mount, ro or rw, is an extra refusal.
    if (
        set(seen) != {"/", output_root, tmp_root}
        or seen["/"] != "ro"
        or seen[output_root] != "rw"
        or seen[tmp_root] != "rw"
    ):
        raise _fail("mount_inventory", [["/", "ro"], [output_root, "rw"], [tmp_root, "rw"]], sorted(seen.items()))
    expected = commands()
    if policy["commands"] != expected:
        # Canonical argv sequence: create then verify per suite from a distinct
        # fresh output root per repeat, pinned interpreter and launcher.  Data only; not run.
        raise _fail("command_argv", expected, policy["commands"])
    return dict(policy)


def render_operator_recipe(image_digest: str, policy: Any) -> str:
    """Inert operator instructions pinned by the image digest.

    Documentation only: the builder never executes, launches or contacts
    anything.  A separately authorized operator repeats these steps on each
    host without privileges, network, devices or host sockets.
    """
    normalized = validate_run_policy(policy)
    if image_digest != normalized["image"]:
        raise ValueError("operator image pin drift")
    lines = [
        "# readiness 8.2 operator recipe (inert documentation; never run from the builder)",
        f"# image pinned by digest: {image_digest}",
        "# per host: unprivileged user, network=none, no capabilities or devices,",
        "# read-only root filesystem, writable only the fresh bounded output and temp dirs,",
        f"#   output={normalized['output_root']} tmp={normalized['tmp_root']} ({normalized['tmp_size_bytes']} bytes)",
        "# build and confirm the digest before any run:",
        "#   <engine> build --network none --no-cache -f Dockerfile <context>",
        "#   <engine> inspect <ref>  # digest must equal the pin above",
        "# run each action as exact argv (json, not shell):",
    ]
    lines += ["#   " + json.dumps(argv) for argv in normalized["commands"]]
    return "\n".join(lines) + "\n"


def commands():
    """Two independent creates per suite, each verified against its own root."""
    return [
        [INTERPRETER_DEST, "-I", "-B", "scripts/08_qualify.py", action, suite, f"/out/{suite}-{n}"]
        for suite in SUITES
        for n in (1, 2)
        for action in ACTIONS
    ]


def check_layers(actual, expected):
    """Compare the ordered OCI layer digests with a separately sealed receipt."""
    if not isinstance(expected, list) or not expected or actual != expected:
        raise ValueError("missing or changed layers")
    for value in expected:
        _pinned_digest(value)


def stage_approved(raw, pin, context_root, check_mount):
    """Stage only a separately pinned map from a proven read-only input root.

    The map and read-only check belong to the coordinator. Neither can be
    inferred from the directory being staged. A partial list can be a useful
    test fixture, but cannot stand in for the operator's complete closure.
    """
    if not isinstance(raw, bytes) or not raw:
        raise ValueError("missing input map")
    if _pinned_digest(pin) != "sha256:" + hashlib.sha256(raw).hexdigest():
        raise ValueError("input map pin")

    def distinct(pairs):
        # The person who signed the map and the builder must see the same
        # paths. A last-key-wins decoder would silently choose one version.
        if len(pairs) != len(dict(pairs)):
            raise ValueError("duplicate map field")
        return dict(pairs)

    package = json.loads(raw.decode("utf-8"), object_pairs_hook=distinct)
    if type(package) is not dict or set(package) != {"root", "files", "dependencies"}:
        raise ValueError("invalid input map")
    root = package["root"]
    manifest = validate_manifest(package["files"])
    required = package["dependencies"]
    if type(required) is not list or sorted(required) != [f["destination"] for f in manifest]:
        raise ValueError("missing dependency mapping")
    if type(root) is not str or not root.startswith("/") or not callable(check_mount) or check_mount(root) is not True:
        raise ValueError("missing read-only evidence")
    return stage_context(manifest, root, context_root)
