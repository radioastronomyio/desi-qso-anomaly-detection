#!/usr/bin/env python3
# Script Name  : historic.py
# Description  : DESI QSO 07 offline qualification
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : See the qualification README.
"""Read the closed rehearsal and audit ordered membership, signatures and science."""

import hashlib
import hmac
import json

import numpy as np
import pandas as pd

from .runtime import HOME, encoded, require, sha
from .streams import SIX, load, raw


def digest(x):
    return hashlib.sha256(encoded(x)).hexdigest()


def native(root):
    from dqad_audit.vetting.preparation import guard, schedule

    audit = root / "audit"
    files = raw(root)
    expected = {f"audit/{n}" for n in SIX + ["resources.json", "manifest.json", "signature"]}
    require(set(files) == expected | {"keys/test.json", "operations/state.json", "status/mock.json"}, "06 member names")
    manifest = encoded({k: files["audit/" + k] for k in [*SIX, "resources.json"]})
    require((audit / "manifest.json").read_bytes() == manifest, "06 manifest")
    require(
        hmac.compare_digest(
            (audit / "signature").read_bytes(), hmac.digest(b"INVENTED-06-MANIFEST", manifest, "sha256")
        ),
        "06 signature",
    )
    frozen = load(audit / "freeze.json")
    require(
        frozen["invented"] is True and frozen["versions"] == ["3.14.4", "2.5.4", "3.0.6", "1.18.1", "26.0.0", "9.1.1"],
        "06 stack",
    )
    require(frozen["source"] == guard.approved() and frozen["pin"] == schedule.freeze(frozen["anchor"]), "06 source")
    require(
        load(root / "keys/test.json") == dict(keys=schedule.test_keys(frozen["pin"]), signature="INVENTED-06-MANIFEST"),
        "06 purpose map",
    )
    require(
        load(root / "status/mock.json")
        == {"capability": {"promotion_possible": "no"}, "result": {"status": "complete"}},
        "06 mock receipt",
    )
    state = load(root / "operations/state.json")
    require(
        state["state"] == "sealed"
        and state["completed"] == state["planned"] == 15
        and state["produced"] == state["verified"] == 0,
        "06 terminal",
    )
    plan = load(audit / "schedule.json")
    limits = load(audit / "thresholds.json")
    pin, records, tiles, roles, families, items = plan["body"]
    require(pin == frozen["pin"] and digest(plan["body"]) == plan["commitment"], "plan integrity")
    require(digest([plan["commitment"], limits["cuts"], limits["audit"]]) == limits["seal"], "fit integrity")
    require(
        load(audit / "after.json")
        == dict(
            pin=pin,
            schedule=plan["commitment"],
            anchor=frozen["anchor"],
            thresholds=limits["seal"],
            attempts=259200,
            shams=5760,
        ),
        "closing checks",
    )
    require(
        len({(x[1], x[2]) for x in records}) == len(records) and set(x[1] for x in records) == set(schedule.LABELS),
        "purposes",
    )
    require(
        roles == ["hosts", "reader", "validation"] and len(items) == 81 and tuple(families) == schedule.FAMILIES,
        "dimensions",
    )
    counters = limits["audit"]
    require(
        counters["reserved_reader"] == 3000
        and counters["reader_calls"] == 0
        and sum(x["validation"] for x in counters["roles"]) == 3000,
        "reservations",
    )
    with (
        np.load(audit / "pools.npz", allow_pickle=False) as roleset,
        np.load(audit / "draws.npz", allow_pickle=False) as draws,
    ):
        for suffix in ("", "_uids"):
            groups = [roleset[n + suffix] for n in roles]
            require(
                list(map(len, groups)) == [5760, 3000, 3000] and len(np.unique(np.concatenate(groups))) == 11760,
                "identity",
            )
        names = ["plants", "audit", "bootstrap"] + [f"{k}_{i}" for k in families for i in range(5)]
        arrays = [(roleset, k) for k in roles] + [(draws, k) for k in names]
        for (src, k), sig in zip(arrays, items, strict=True):
            a = src[k]
            require([a.dtype.str, list(a.shape), hashlib.sha256(a.tobytes()).hexdigest()] == sig, "array seal")
        chosen = draws["audit"]
        require(len(chosen) == len(np.unique(chosen)) == 2592 and min(chosen) >= 0 and max(chosen) < 259200, "draw")
    ledger = pd.read_parquet(audit / "ledger.parquet")
    require(
        list(ledger.columns)
        == "family level primary host file fold third outside reason s_tail sham_V0 sham_V3 sham_B V0 V3 B".split(),
        "column order",
    )
    require(
        np.array_equal(ledger.host, np.tile(np.arange(5760), 45))
        and np.array_equal(ledger.family, np.repeat(families, 17280))
        and np.array_equal(ledger.level, np.repeat(np.tile(np.arange(3), 15), 5760))
        and sorted(set(ledger.file)) == tiles,
        "ordered attempts",
    )
    report = load(audit / "challenge.json")
    valid = ledger.reason.eq("ok")
    require(
        ledger.reason.value_counts().to_dict() == {"ok": 258939, "unplaceable": 261} and valid.iloc[chosen].all(),
        "historical outcomes",
    )
    require(report["audit"] == dict(attempted=2592, valid=2592, invalid={}, full_resorts=7776), "literal sorts")
    for key in ("V0", "V3", "B"):
        rank = ledger[key]
        shams = ledger["sham_" + key]
        require(
            rank[~valid].eq(0).all()
            and rank[valid].between(1, 143548).all()
            and shams.between(1 if key == "V0" else 1001, 143548).all(),
            "rank support",
        )
    require(
        int(ledger.loc[valid, "V3"].min()) == 1847 and int(ledger.loc[valid, "B"].min()) == 101, "historical minima"
    )
    return files


def archives(old):
    expected = json.loads((HOME / "archive.json").read_text())
    require(len(old) == 2 and old[0].resolve() != old[1].resolve(), "two original runs")
    for p, pins in zip(old, expected, strict=True):
        require(native(p) == pins, "archive drift")
    for k in SIX:
        require(sha(old[0] / "audit" / k) == sha(old[1] / "audit" / k), "original repeat")
