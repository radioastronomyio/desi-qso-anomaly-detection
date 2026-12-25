"""DESI QSO 02 | full W2 search, fixed definitions and exact ranking keys."""

import hashlib
import json
import os
from fractions import Fraction
from math import lcm
from pathlib import Path

import numpy as np
import pandas as pd

from .w2_integrity import require, sha

DOC = Path(__file__).resolve().parents[2] / "docs/experiments/2026-12-24-full-w2-pca"
METHODS = ["V0", "V3", "B"]
CHANNELS = "VTEDR"
KLIST = [50, 100, 125, 500, 1000]


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def root():
    return Path(os.environ["T"])


def clean(x):
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (np.ndarray, pd.Series, list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, np.generic):
        return clean(x.item())
    if isinstance(x, float) and not np.isfinite(x):
        return None
    return x


def emit(name, data):
    path = root() / "results" / name
    with path.open("x") as file:
        json.dump(clean(data), file, allow_nan=False, sort_keys=True, indent=1)
        file.write("\n")


def identity(df):
    for key in ["row_uid", "target_id"]:
        require(df[key].notna().all() and df[key].is_unique, "missing or duplicated " + key)


def cdf(ref, x):
    # Half the tied mass. Neutral only when a feature has no support.
    require(len(ref) > 0 and np.isfinite(ref).all(), "empty/invalid reference")
    return np.where(np.isfinite(x), np.searchsorted(ref, x) + np.searchsorted(ref, x, side="right"), len(ref)), 2 * len(
        ref
    )


def standardized(ref, v):
    q, m, r = np.quantile(ref, [0.25, 0.5, 0.75], method="linear")
    require(np.isfinite(r - q) and r > q, "IQR")
    return (v - m) / (r - q)


def exact(df, drop=None, unit=None):
    """Integer multiples of 1/(8*unit). Python integers avoid silent overflow."""
    for c in CHANNELS:
        for key in ("u" + c, "n" + c):
            col = df[key].to_numpy()
            require(np.isfinite(col).all() and np.all(col == col.astype(np.int64)), "noninteger cdf")
    if unit is None:
        unit = lcm(2, *(int(i) for c in CHANNELS for i in np.unique(df["n" + c])))

    def scaled(c):
        num = df["u" + c].to_numpy()
        den = df["n" + c].to_numpy()
        require(((den > 0) & (num >= 0) & (num <= den)).all(), "cdf counts")
        if c == drop:
            return unit // 2
        out = np.empty(len(df), object)
        for n in np.unique(den):
            require(unit % int(n) == 0, "incompatible denominator")
            mask = den == n
            out[mask] = num[mask].astype(np.int64).astype(object) * (unit // int(n))
        return out

    v, t, e, d, r = map(scaled, CHANNELS)
    return v, 8 * v + 2 * t + e + d + 4 * np.maximum(0, r - unit // 2), unit


def fraction_key(vals):
    v, t, e, d, r = [Fraction(int(u), int(n)) for u, n in zip(vals[::2], vals[1::2], strict=True)]
    return v, v + t / 4 + (e + d) / 8 + max(Fraction(0), r - Fraction(1, 2)) / 2


def orders(df, policy="Z", drop=None):
    """Return positional indices. H and uid ascend, score and secondary keys descend."""
    identity(df)
    v, b, _ = exact(df, drop)
    z, x = df.Z.to_numpy(), df.V0.to_numpy()
    require(np.isfinite(x).all() and np.isfinite(z).all(), "invalid rank key")
    uid = df.row_uid.to_numpy()
    end = (uid, np.array([digest(u) for u in uid]))
    tail = {"H": (), "V0": (-x,), "Z": (-x, -z)}[policy]
    return dict(V0=np.lexsort((*end, -x)), V3=np.lexsort((*end, *tail, -v)), B=np.lexsort((*end, *tail, -v, -b)))


def supplement(a, b, k=100, total=125):
    require(len(a) == len(set(a)) and len(b) == len(set(b)) and set(a) == set(b), "conflicting list")
    require(0 < k < total <= len(a), "budget")
    chosen = list(a[:k])
    for depth, t in enumerate(b, 1):
        if t not in chosen:
            chosen.append(t)
        if len(chosen) == total:
            return chosen, depth
    raise ValueError("short list")


def thirds(groups, mask):
    counts = np.bincount(np.asarray(groups)[mask], minlength=3)
    return counts, counts / counts.sum() if counts.sum() else np.full(3, np.nan)


def check_profiles(frame):
    spec = dict(
        trough="1508",
        emission="1909",
        doublet="2796/2803",
        slope="red",
        smooth="1508",
        reverse="blue",
        new_emission_2250="2250",
        new_trough_2400="2400",
    )
    for c, step in [("trough", 16), ("emission", 12), ("doublet", 8)]:
        for delta in [-step, step]:
            spec[c + str(delta)] = "/".join(str(int(v) + delta) for v in spec[c].split("/"))
    require(
        len(frame) == 14 and dict(zip(frame.profile, frame.position_or_direction, strict=True)) == spec, "profile map"
    )
    for p in frame.itertuples():
        fam = next(
            (c for c in ["trough", "emission", "doublet"] if c in p.profile),
            "trough" if p.profile == "smooth" else "slope",
        )
        inside = p.profile not in ["new_emission_2250", "new_trough_2400", "reverse"]
        require(
            p.family == fam
            and p.band == ("in" if inside else "out")
            and p.trial == ("original" if p.profile == fam else "stress"),
            "signal assignment",
        )
    return frame


def profiles():
    return check_profiles(pd.read_csv(DOC / "profiles.csv"))


def contract():
    config = json.loads((DOC / "contract.json").read_text())
    for name, h in config["pins"].items():
        require(sha(DOC / name) == h, "pinned file drift " + name)
    profiles()
    return config
