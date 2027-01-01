# Script Name  : test_boundaries.py
# Description  : DESI QSO synthetic readiness
# Repository   : desi-qso-anomaly-detection
# Author       : GPT (coordinator acceptance) for radioastronomyio
# Created      : 2027-01-01
# Usage        : See the adjacent README.
"""Independent controls for readiness 08. All source files here contain fake bytes."""

import hashlib
import json

import pytest

from . import image


def sample():
    return [
        dict(source=f"parts/item{i}", kind=kind, destination=dest, sha256=hashlib.sha256(str(i).encode()).hexdigest())
        for i, (kind, dest) in enumerate(
            [
                ("interpreter", image.INTERPRETER_DEST),
                ("project", image.LAUNCHER_DEST),
                ("project", image.WORKER_PREFIX + "worker.py"),
                ("wheel", "/runtime/foo.py"),
                ("glibc", "/usr/lib/libc.so.6"),
                ("loader", "/lib64/ld.so"),
                ("libm", "/lib/libm.so.6"),
            ]
        )
    ]


def inputs(tmp_path):
    src = tmp_path / "frozen"
    (src / "parts").mkdir(parents=True)
    for i, record in enumerate(sample()):
        (src / record["source"]).write_bytes(str(i).encode())
    return src


@pytest.mark.parametrize(
    "field,value",
    [
        ("source", "../sibling"),
        ("destination", "/runtime/../../outside"),
        ("source", "parts/[i]"),
        ("destination", "/runtime/$variable"),
        ("destination", "/runtime/relative/.."),
        ("source", "parts/a\n"),
        ("source", "parts/../inside"),
        ("destination", "/runtime/escape?"),
    ],
)
def test_unsafe_map(tmp_path, field, value):
    records = sample()
    records[-1][field] = value
    with pytest.raises(ValueError):
        image.stage_context(records, inputs(tmp_path), tmp_path / "ctx")
    assert not (tmp_path / "ctx").exists()


def test_indirect_source_and_target(tmp_path):
    src = inputs(tmp_path)
    (src / "alias").symlink_to(src / "parts", target_is_directory=True)
    records = sample()
    records[0]["source"] = "alias/item0"
    with pytest.raises(ValueError):
        image.stage_context(records, src, tmp_path / "ctx")
    outside = tmp_path / "elsewhere"
    outside.mkdir()
    (tmp_path / "link").symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError):
        image.stage_context(sample(), src, tmp_path / "link" / "context")
    assert list(outside.iterdir()) == []


def test_order_and_content(tmp_path):
    src = inputs(tmp_path)
    a, b = tmp_path / "first", tmp_path / "second"
    assert image.stage_context(sample(), src, a) == image.stage_context(sample()[::-1], src, b)
    for name in ["Dockerfile", "inventory.json"]:
        assert (a / name).read_bytes() == (b / name).read_bytes()
    recipe = (a / "Dockerfile").read_text()
    assert "WORKDIR /opt/qual" in recipe and "USER 65532:65532" in recipe
    assert len(json.loads((a / "inventory.json").read_bytes())) == len(sample())


def test_two_distinct_runs_per_host_and_suite():
    calls = image.commands()
    assert len(calls) == 8
    roots = set()
    for n in range(0, 8, 2):
        create, verify = calls[n : n + 2]
        assert create[3:5] == ["scripts/08_qualify.py", "create"]
        assert verify == create[:4] + ["verify"] + create[5:]
        assert create[-1] not in roots
        roots.add(create[-1])


def test_pinned_layers_in_order():
    hashes = ["sha256:" + c * 64 for c in "abc"]
    image.check_layers(hashes, hashes[:])
    for wrong in ([], hashes[:-1], hashes[::-1], None):
        with pytest.raises(ValueError):
            image.check_layers(wrong, hashes)


def test_missing_inventories_and_changed_map(tmp_path):
    src = inputs(tmp_path)
    ctx = tmp_path / "build"
    recipe = {"root": str(src), "files": sample(), "dependencies": [r["destination"] for r in sample()]}
    data = json.dumps(recipe).encode()
    pin = "sha256:" + hashlib.sha256(data).hexdigest()
    with pytest.raises(ValueError, match="missing input"):
        image.stage_approved(None, pin, ctx, lambda root: True)
    with pytest.raises(ValueError, match="read-only"):
        image.stage_approved(data, pin, ctx, lambda root: False)
    with pytest.raises(ValueError, match="map pin"):
        image.stage_approved(data + b" ", pin, ctx, lambda root: True)
    recipe["dependencies"].append("/runtime/lib/extra.so")
    bad = json.dumps(recipe).encode()
    with pytest.raises(ValueError, match="dependency"):
        image.stage_approved(bad, "sha256:" + hashlib.sha256(bad).hexdigest(), ctx, lambda root: True)
    assert not ctx.exists()
    assert len(image.stage_approved(data, pin, ctx, lambda root: root == str(src))) == len(sample())


def test_runtime_dependency_and_duplicate_map(tmp_path):
    extra = dict(source="parts/other", kind="library", destination="/usr/lib/libextra.so", sha256="2" * 64)
    assert extra in image.validate_manifest([*sample(), extra])
    raw = b'{"root":"/fake","root":"/fake"}'
    with pytest.raises(ValueError, match="duplicate map field"):
        image.stage_approved(raw, "sha256:" + hashlib.sha256(raw).hexdigest(), str(tmp_path / "out"), lambda *_: True)
