#!/usr/bin/env python3
# Script Name  : schedule.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""One sealed, purpose-separated schedule. No system entropy or study key."""

import hashlib
import sys
from dataclasses import dataclass

import numpy as np

from ...full_fit import BANDS
from ..d4shapes import template
from ..signals import EDGES, FAMILIES, PRIOR, SUB, WAVE, curvature
from .fixtures import check, digest, encode
from .guard import approved

LABELS = ("hosts", "controls", "split", "plants", "geometry", "audit", "bootstrap")
RESERVED = "future-rating-order"
VERSION = "invented-shake256-v1"
RULES = ("vacuum-A", 530, 424, 8, 12, 1000, 200, 2, 0.01, 0.99, 64, 1435, 100, 2592, 2000, 1900)
FUTURE = ("all orders and fixtures", "renderer", "form schema", "disposition table", "independent private custodian")


def freeze(anchor):
    check(len(anchor) == 64, "input pins")
    return digest(encode([VERSION, approved(), anchor, RULES, BANDS, FAMILIES, FUTURE, RESERVED]))


def test_keys(pin):
    check(len(pin) == 64, "freeze required")
    return {k: "INVENTED-06-" + k for k in LABELS}


def attempt(family, level, position):
    check(0 <= level < 3 and 0 <= position < 5760, "attempt")
    return (FAMILIES.index(family) * 3 + level) * 5760 + position


def _stream(key, record, count):
    # Only factory entry. No unlabelled random generators exist downstream.
    check(sys._getframe(1).f_code is Factory.take.__code__, "stream outside custodian")
    raw = hashlib.shake_256(encode([key, record])).digest(8 * count)
    return np.frombuffer(raw, dtype="<u8")


class Factory:
    def __init__(self, pin, keys):
        check(keys == test_keys(pin), "missing commitment or substituted seed")
        self.pin = pin
        self.keys = keys.copy()
        self.records = {}

    def take(self, label, context, population, count):
        check(label in LABELS and (label, context) not in self.records, "unknown label or reroll")
        key = self.keys[label]
        check(key == test_keys(self.pin)[label], "changed test key")
        record = [VERSION, label, context, digest(encode(population)), digest(key.encode()), count]
        self.records[label, context] = record
        return _stream(key, record, count)

    def order(self, label, context, frame):
        rows = frame.sort_values("row_uid")
        ids = rows.row_uid.tolist()
        words = self.take(label, context, ids, len(ids))
        # Apply a separate labelled hash to each UID. Resolve ties by UID.
        return rows.index.to_numpy()[hash_order(ids, words)]


def hash_order(ids, words):
    keys = [digest(encode([u, int(w)])) for u, w in zip(ids, words, strict=True)]
    return np.lexsort((ids, keys))


def indices(factory):
    ranks = factory.take("audit", "attempts", list(range(259200)), 259200)
    return np.argsort(ranks, kind="stable")[:2592]


def file_draws(factory, files):
    n = len(files)
    check(n and files == sorted(set(files)), "file order")
    words = factory.take("bootstrap", "files", files, 2000 * n + 64)
    # Rejection avoids modulo bias. Exhaustion is a stop, not another draw.
    limit = (2**64 // n) * n
    if limit < 2**64:
        words = words[words < limit]
    check(len(words) >= 2000 * n, "short bootstrap")
    return (words[: 2000 * n] % n).astype("<i4").reshape(2000, n)


def proposals(factory, name, ids):
    words = factory.take("geometry", name, ids, 129 * len(ids))
    return (words.reshape(len(ids), 129) >> 11).astype(float) / 2**53


def primary(name, z, good, u):
    for n, (a, b) in enumerate(u[1:].reshape(64, 2), 1):
        if name in ("broad", "trough", "narrow"):
            lines = [(1440 + 2120 * a, 1.5 + 2.5 * b if name == "narrow" else 8 + 20 * b, 1.0)]
        elif name == "doublet":
            ratio = (1 + a * z) / (1 + z)
            lines = [(2796 * ratio, 1.6, 1.0), (2803 * ratio, 1.6, 0.7)]
        elif name == "core":
            lines = [(1549.0, 2 + 2 * a, 1.0)]
        else:
            lines = None
        value = template(EDGES, good, BANDS, lines=lines, plateau=lines is None)
        if value is not None and np.any(value[0]):
            return *value, n
        if lines is None:
            break
    return None, (), n


def secondary(i, z, good, sign, a):
    if i == 6:
        y = np.sin(2 * np.pi * SUB / 240 + 2 * np.pi * a).mean(axis=1)
    elif i == 7:
        y = curvature(WAVE)
    elif i in (8, 9):
        loc, width = ((2250, 12), (2400, 14))[i - 8]
        if not good[np.abs(WAVE - loc) <= 1.5 * width].any():
            return None
        y = np.exp(-0.5 * ((SUB - loc) / width) ** 2).mean(axis=1)
    elif i == 10:
        if not good[WAVE < 2500].any() or not good[WAVE > 2500].any():
            return None
        y = (WAVE - 2500) / 1060
    elif i == 11:
        y = (SUB * (1 + z) >= (5780, 7570)[int(2 * a)]).mean(axis=1)
    elif i == 12:
        y = np.exp(-0.5 * ((SUB * (1 + z) - (5577.5, 6301.5, 6365.0)[int(3 * a)]) / 4) ** 2).mean(axis=1)
    elif i == 13:
        lo, hi = ((6860, 6950), (7580, 7700))[int(2 * a)]
        y = ((SUB * (1 + z) >= lo) & (SUB * (1 + z) < hi)).mean(axis=1)
    else:
        y = np.zeros(530)
        for step in (1, 2, 3):
            src = np.arange(530) - sign * step
            valid = good & (src >= 0) & (src < 530) & good[np.clip(src, 0, 529)]
            if not valid.any():
                return None
            y[valid] = 1
    y = np.where(good, y, 0.0)
    return y if y.any() else None


def geometry(factory, hosts, good):
    result = {}
    for i, name in enumerate(FAMILIES):
        u = proposals(factory, name, hosts.row_uid.tolist())
        signs = np.where(u[:, 0] < 0.5, -1, 1)
        shapes = np.zeros(good.shape)
        touched = np.zeros(good.shape, bool)
        attempts = np.ones(len(hosts), int)
        for j, z in enumerate(hosts.z):
            if i < 6:
                shape, idx, attempts[j] = primary(name, z, good[j], u[j])
                touched[j, list(idx)] = True
            else:
                shape = secondary(i, z, good[j], signs[j], u[j, 1])
                if shape is not None:
                    touched[j] = shape != 0
            if shape is not None:
                shapes[j] = shape
        outside = touched.any(axis=1) & ~touched[:, PRIOR].any(axis=1) & (i < 6)
        result[name] = (shapes, touched, signs, attempts, outside)
    return result


@dataclass(frozen=True)
class Schedule:
    pin: str
    records: list
    pools: dict
    geometry: dict
    plants: np.ndarray
    audit: np.ndarray
    files: list
    bootstrap: np.ndarray
    commitment: str

    def body(self):
        roles = ("hosts", "reader", "validation")
        check(set(self.pools) == set(roles) and set(self.geometry) == set(FAMILIES), "schedule labels")
        values = [*(self.pools[key] for key in roles), self.plants, self.audit, self.bootstrap]
        for name in FAMILIES:
            values.extend(self.geometry[name])
        return [
            self.pin,
            self.records,
            self.files,
            roles,
            FAMILIES,
            [[a.dtype.str, a.shape, digest(a.tobytes())] for a in values],
        ]

    def verify(self, pin):
        check(self.pin == pin and self.commitment == digest(encode(self.body())), "unsealed schedule")


def seal(p, pin, keys):
    from .controls import select

    check(pin == freeze(p.source.anchor), "changed freeze")
    factory = Factory(pin, keys)
    pools = select(p, factory)
    hosts = p.full.loc[pools["hosts"]]
    files = sorted(set(hosts.tile_id))
    plants = factory.take(
        "plants", "validation", p.full.loc[pools["validation"]].row_uid.tolist(), len(pools["validation"])
    )
    plans = geometry(factory, hosts, p.arrays["ivar"][hosts.index] > 0)
    draws = file_draws(factory, files)
    audit = indices(factory)
    records = list(factory.records.values())
    check({r[1] for r in records} == set(LABELS), "missing commitment")
    args = pin, records, pools, plans, plants, audit, files, draws
    return Schedule(*args, digest(encode(Schedule(*args, "").body())))
