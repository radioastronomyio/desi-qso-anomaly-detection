#!/usr/bin/env python3
# Script Name  : signals.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Spec 04 lines 102-113. Lock each geometry using support alone before scoring."""

from dataclasses import dataclass
from hashlib import sha256

import numpy as np

from ..full_fit import BANDS
from .d4shapes import template

FAMILIES = (
    "broad",
    "trough",
    "narrow",
    "doublet",
    "plateau",
    "core",
    "sine",
    "curvature",
    "new_emission_2250",
    "new_trough_2400",
    "reverse",
    "joint",
    "sky",
    "oxygen",
    "shift",
)
EDGES = np.arange(1440.0, 3561.0, 4)
WAVE = EDGES[:-1] + 2
SUB = EDGES[:-1, None] + (np.arange(32) + 0.5) / 8
PRIOR = np.logical_or.reduce([(EDGES[:-1] < hi) & (EDGES[1:] > lo) for lo, hi in ((2214, 2286), (2358, 2442))])


@dataclass(frozen=True)
class Plan:
    family: str
    touched: tuple
    shape: np.ndarray
    outside: bool
    sign: int


def place(family, uid, z, good, seed):
    """Counterparts share this plan across strengths and methods, never across UIDs."""
    i = FAMILIES.index(family)
    good = np.asarray(good, bool)
    if good.shape != (530,) or not good.any():
        return None
    stream = sha256(f"toy/place/{seed}/{uid}/{family}".encode()).digest()
    rng = np.random.default_rng(int.from_bytes(stream, "big"))
    sign = 1 if rng.integers(2) else -1
    if i < 6:
        for _ in range(1 if i == 4 else 64):
            if i < 3:
                lines = [(rng.uniform(1440, 3560), rng.uniform(1.5, 4) if i == 2 else rng.uniform(8, 28), 1.0)]
            elif i == 3:
                ratio = (1 + rng.uniform(0, z)) / (1 + z)
                lines = [(2796 * ratio, 1.6, 1.0), (2803 * ratio, 1.6, 0.7)]
            elif i == 4:
                lines = None
            else:
                lines = [(1549.0, rng.uniform(2, 4), 1.0)]
            geom = template(EDGES, good, BANDS, lines=lines, plateau=i == 4)
            if geom is not None:
                values, indices = geom
                shape = np.asarray(values)
                if not np.isfinite(shape).all() or not shape.any():
                    continue
                shape.flags.writeable = False
                return Plan(family, indices, shape, not PRIOR[list(indices)].any(), sign)
        return None
    obs = SUB * (1 + z)
    if i == 6:
        shape = np.sin(2 * np.pi * SUB / 240 + rng.uniform(0, 2 * np.pi)).mean(axis=1)
    elif i == 7:
        shape = curvature(WAVE)
    elif i in (8, 9):
        loc, width = [(2250, 12), (2400, 14)][i - 8]
        if not good[np.abs(WAVE - loc) <= 1.5 * width].any():
            return None
        shape = np.exp(-0.5 * ((SUB - loc) / width) ** 2).mean(axis=1)
    elif i == 10:
        if not good[WAVE < 2500].any() or not good[WAVE > 2500].any():
            return None
        shape = (WAVE - 2500) / 1060
    elif i == 11:
        shape = (obs >= rng.choice([5780, 7570])).mean(axis=1)
    elif i == 12:
        shape = np.exp(-0.5 * ((obs - rng.choice([5577.5, 6301.5, 6365.0])) / 4) ** 2).mean(axis=1)
    elif i == 13:
        lo, hi = [(6860, 6950), (7580, 7700)][rng.integers(2)]
        shape = ((obs >= lo) & (obs < hi)).mean(axis=1)
    else:
        paired = []
        for level in (1, 2, 3):
            src = np.arange(530) - sign * level
            pair = good & (src >= 0) & (src < 530) & good[np.clip(src, 0, 529)]
            if not pair.any():
                return None
            paired.append(pair)
        shape = np.any(paired, axis=0).astype(float)
    shape = np.where(good, shape, 0.0)
    if not shape.any():
        return None
    shape.flags.writeable = False
    return Plan(family, tuple(np.flatnonzero(shape)), shape, False, sign)


def curvature(wave):
    """Signed quadratic curvature on the 530 rest bins: equal R-band means, zero mean, unit |peak|."""
    u = (np.asarray(wave, float) - 2500.0) / 1060.0
    a, b = [(wave >= lo) & (wave < hi) for lo, hi in BANDS[9:]]
    c = ((u[a] ** 2).mean() - (u[b] ** 2).mean()) / (u[b].mean() - u[a].mean())
    t = u * u + c * u
    t = t - t.mean()
    return t / np.abs(t).max()


def apply(plan, x, good, scale, level):
    """Preserve bad pixels bitwise, including for paired shifts and legacy profiles."""
    from types import SimpleNamespace

    from ..full_injections import signal

    if level not in (-1, 0, 1, 2):
        raise ValueError("unknown strength")
    if level == -1:
        return x.copy()
    i = FAMILIES.index(plan.family)
    em = (0.15, 0.40, 0.80)[level]
    tr = (0.10, 0.25, 0.50)[level]
    bb = (0.04, 0.10, 0.20)[level]
    if 8 <= i <= 10:
        p = SimpleNamespace(
            profile=FAMILIES[i],
            family=("emission", "trough", "slope")[i - 8],
            position_or_direction=("2250", "2400", "blue")[i - 8],
        )
        y, ok = signal(x[None, :], good[None, :], np.array([scale]), p, (em, tr, bb)[i - 8])
        if not ok[0]:
            raise ValueError("unplaceable replication")
        return y[0]
    if i == 14:
        src = np.arange(530) - plan.sign * (level + 1)
        take = np.clip(src, 0, 529)
        return np.where(good & (src == take) & good[take], x[take], x)
    a = np.asarray(plan.shape)
    if i in (1, 3, 13) or (i == 5 and plan.sign < 0):
        y = x * (1 - a * ((0.20, 0.45, 0.75)[level] if i == 3 else tr))
    elif i in (6, 7, 11):
        y = x * (1 + a * plan.sign * bb)
    else:
        y = x + scale * a * em * (plan.sign if i == 12 else 1)
    return np.where(good, y, x)
