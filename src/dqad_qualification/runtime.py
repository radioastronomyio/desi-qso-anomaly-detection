#!/usr/bin/env python3
# Script Name  : runtime.py
# Description  : DESI QSO 07 offline qualification
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : See the qualification README.
"""Check platform, wheels, active numerical dispatch and the V3-1 probe."""

import ctypes
import hashlib
import importlib.metadata as meta
import json
import math
import os
import struct
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent
ENV = dict.fromkeys(
    "OPENBLAS_NUM_THREADS OMP_NUM_THREADS MKL_NUM_THREADS BLIS_NUM_THREADS NUMEXPR_NUM_THREADS".split(), "1"
)
ENV.update(OPENBLAS_CORETYPE="Haswell", NPY_DISABLE_CPU_FEATURES="X86_V4,AVX512_ICL,AVX512_SPR")
VERSIONS = dict(numpy="2.5.4", scipy="1.18.1", pandas="3.0.6", pyarrow="26.0.0", pytest="9.1.1", threadpoolctl="3.7.0")


def require(ok, name):
    if not ok:
        raise ValueError(name)


def encoded(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def wheel(name):
    dist = meta.distribution(name)
    require(dist.version == VERSIONS[name], "package version")
    wheel_info = dist.read_text("WHEEL")
    require(wheel_info and dist.files, "missing wheel record")
    h = hashlib.sha256()
    for ent in sorted(dist.files, key=str):
        # Installation-generated scripts contain local interpreter paths.
        if (
            str(ent).startswith("../")
            or ent.suffix == ".pyc"
            or ent.name in {"RECORD", "INSTALLER", "REQUESTED", "direct_url.json"}
        ):
            continue
        h.update(encoded([str(ent), sha(Path(ent.locate()))]))
    return [dist.version, hashlib.sha256(wheel_info.encode()).hexdigest(), h.hexdigest()]


def probe():
    import numpy as np

    # Positive, exactly specified binary inputs, including values around 1.
    x = np.array(
        [2.0**-20, 0.0625, 0.125, 0.3, 0.7, 1 - 2**-53, 1.0, 1 + 2**-52, 1.125, 1.7, 2.0, 3.25, 6.875, 13.5, 26.25],
        dtype="<f8",
    )
    a = np.array([-1.5, 0.5, 1.5, 0.125, 2.125] * 3, dtype="<f8")
    out = {
        "exp": np.exp(x),
        "log": np.log(x),
        "pow": np.power(x, a),
        "math.exp": list(map(math.exp, x)),
        "math.log": list(map(math.log, x)),
        "math.pow": list(map(math.pow, x, a)),
    }
    return {name: [struct.pack(">d", float(y)).hex() for y in ys] for name, ys in out.items()}


def inspect_runtime():
    require(
        __debug__
        and sys.version_info[:3] == (3, 14, 4)
        and sys.byteorder == "little"
        and os.uname().machine == "x86_64"
        and all(os.environ.get(k) == v for k, v in ENV.items()),
        "runtime drift",
    )
    import numpy.linalg
    import scipy.linalg
    import threadpoolctl as tc
    from numpy._core import _multiarray_umath as um

    require(numpy.linalg and scipy.linalg and tc.__version__ == VERSIONS["threadpoolctl"], "linear algebra")
    info = tc.threadpool_info()
    pools = sorted(
        [d["internal_api"], d["version"], d.get("architecture"), d["num_threads"], sha(Path(d["filepath"]))]
        for d in info
    )
    require(
        [p[:4] for p in pools] == [["openblas", v, "Haswell", 1] for v in ("0.3.31.dev", "0.3.34.106.0")],
        "library drift",
    )
    enabled = [k for k in um.__cpu_dispatch__ if um.__cpu_features__[k]]
    table = {op: {k: v["current"] for k, v in variants.items()} for op, variants in um.__cpu_targets_info__.items()}
    require(
        list(um.__cpu_baseline__) == ["X86_V2"]
        and enabled == ["X86_V3"]
        and {v for ops in table.values() for v in ops.values()} == {"X86_V3", "baseline(X86_V2)"},
        "ufunc dispatch",
    )
    mappings = Path("/proc/self/maps").read_text().splitlines()
    libraries = {Path(line.split()[-1]) for line in mappings if line.endswith("/libm.so.6")}
    require(len(libraries) == 1 and ctypes.CDLL(None).fegetround() == 0, "libm/rounding")
    return dict(
        pools=pools,
        targets=table,
        baseline="X86_V2",
        enabled=enabled,
        glibc=os.confstr("CS_GNU_LIBC_VERSION"),
        libm=sha(libraries.pop()),
        rounding="nearest",
        vectors=probe(),
        python=[sys.version, sha(Path(sys.executable))],
        arch="x86_64",
        dtype=["<f8", "<i8"],
    )


def cpu_evidence():
    line = next(line for line in Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("flags"))
    return sorted(line.partition(":")[2].split())


def qualify(pin):
    actual = inspect_runtime()
    require(actual["vectors"] == pin["runtime"]["vectors"], "V3-1 float64 vectors")
    require(actual == pin["runtime"], "V3-1 runtime or library")
    return actual


def full_pin():
    return {"runtime": inspect_runtime(), "wheels": {k: wheel(k) for k in VERSIONS}}


def inventory():
    # All programs, fixtures and oracle files under the sibling package.
    files = {}
    for p in HOME.rglob("*"):
        require(not p.is_symlink(), "linked source")
        if p.is_file() and "__pycache__" not in p.parts and p != HOME / "sources.json" and p.name != "README.md":
            files[p.relative_to(HOME).as_posix()] = sha(p)
    return files
