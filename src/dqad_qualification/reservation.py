#!/usr/bin/env python3
# Script Name  : reservation.py
# Description  : DESI QSO 07 offline qualification
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : See the qualification README.
"""Full-size synthetic reservation. No flux, array support or reader-set measurement."""

import hashlib
from collections import Counter

import numpy as np

from dqad_audit.vetting.preparation.schedule import hash_order

from .custody import digest, encode, require


def eligible():
    """Make only row metadata, with independent veto examples and repeated files."""
    for i in range(110000):
        yield (
            f"test-{i:06}",
            i % 3,
            i // 32,
            i % 5,
            i < 1000,
            1000 <= i < 1745,
            1745 <= i < 2745,
            2591 <= i < 3591,
            3591 <= i < 9351,
        )


def remaining(rows):
    pool = {uid: (group, tile, fold) for uid, group, tile, fold, *deny in rows if not any(deny)}
    require(len(pool) >= 98028, "inadequate host supply")
    return pool


def select(tape, pool, *, replay):
    def ordered(purpose, context, candidates):
        items = sorted(candidates)
        words = tape.take_array(purpose, context, items, len(items))
        if replay:
            return [
                item
                for _, item in sorted(
                    (hashlib.sha256(encode([uid, int(w)])).hexdigest(), uid)
                    for uid, w in zip(items, words, strict=True)
                )
            ]
        return [items[k] for k in hash_order(items, words)]

    hosts = ordered("hosts", "objects", pool)[:5760]
    spared = set(pool).difference(hosts)
    reader, validation = [], []
    for group in range(3):
        items = [k for k in spared if pool[k][0] == group]
        selected = ordered("controls", str(group), items)[:2000]
        require(len(selected) == 2000, "short controls")
        block = ordered("split", str(group), selected)
        reader += block[:1000]
        validation += block[1000:]
    require(len(set(hosts + reader + validation)) == 11760, "overlap")
    for role in (reader, validation):
        require(Counter(pool[i][0] for i in role) == {0: 1000, 1: 1000, 2: 1000}, "thirds")

    plants = tape.take_array("plants", "validation", validation, len(validation))
    shapes = []
    for family in range(15):
        # Commit every proposal now, without testing support. Three levels share it.
        geom = tape.take_array("geometry", str(family), hosts, 5760 * 64 * 2)
        shapes.append(digest(geom.reshape(5760, 64, 2).tobytes()))
    indices = tape.take_array("audit", "attempts", list(range(259200)), 259200)
    if replay:
        audit = sorted(range(len(indices)), key=lambda k: (int(indices[k]), k))[:2592]
    else:
        audit = np.argsort(indices, kind="stable")[:2592].tolist()
    files = sorted({pool[h][1] for h in hosts})
    m = len(files)
    words = tape.take_array("bootstrap", "files", files, 2000 * m + 64)
    limit = 2**64 // m * m
    if replay:
        # Chunked independent reduction, retaining the first 2000*m accepted words.
        blocks = [w[w <= limit - 1] for w in np.array_split(words, 32)]
        valid = np.concatenate(blocks)[: 2000 * m]
        samples = valid - (valid // m) * m
    else:
        valid = words[words < limit] if limit < 2**64 else words
        samples = valid[: 2000 * m] % m
    require(len(samples) == 2000 * m, "short bootstrap")
    return dict(
        hosts=hosts,
        reader=reader,
        validation=validation,
        files=files,
        plants=digest(plants.tobytes()),
        geometry=shapes,
        attempts=259200,
        shams=5760,
        order="(3*family+level)*5760+position",
        audit=audit,
        draws=digest(samples.reshape(2000, m).astype("<u8").tobytes()),
        rating="reserved only",
    )


def produce(tape):
    return select(tape, remaining(eligible()), replay=False)


def reconstruct(tape):
    # Rebuild from descending identities, independently apply the five exclusions.
    rows = list(eligible())
    pool = {r[0]: r[1:4] for r in reversed(rows) if not (r[4] or r[5] or r[6] or r[7] or r[8])}
    require(len(pool) == 100649, "invented population")
    return select(tape, pool, replay=True)
