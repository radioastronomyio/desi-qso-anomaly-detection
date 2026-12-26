#!/usr/bin/env python3
# Script Name  : state.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Five-minute state producer and pure in-memory CAB acceptance fixtures."""

from datetime import UTC, datetime
from threading import Event, Lock, Thread
from time import monotonic

from .custody import parse
from .fixtures import check, encode

ALIASES = ("invented-host", "invented-run", "invented-phase")
COUNTS = ("planned", "completed", "produced", "verified", "elapsed", "ceiling")
FIELDS = {"schema", "host", "run", "phase", "state", "observed", "heartbeat", *COUNTS}


def instant(text):
    check(type(text) is str and len(text) == 20 and text.endswith("Z"), "UTC")
    result = datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    return int(result.timestamp())


def stamp(now):
    return datetime.fromtimestamp(now, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def snapshot(now, elapsed, completed, state):
    return dict(
        schema=1,
        host=ALIASES[0],
        run=ALIASES[1],
        phase=ALIASES[2],
        state=state,
        observed=stamp(now),
        heartbeat=stamp(now),
        planned=15,
        completed=completed,
        produced=0,
        verified=0,
        elapsed=elapsed,
        ceiling=86400,
    )


def validate(value):
    check(type(value) is dict and set(value) == FIELDS and all(type(k) is str for k in value), "fields")
    check(type(value["schema"]) is int and value["schema"] == 1, "schema")
    check(
        all(type(value[k]) is str for k in ("host", "run", "phase", "state"))
        and tuple(value[k] for k in ("host", "run", "phase")) == ALIASES
        and value["state"] in ("prepared", "running", "sealed", "failed"),
        "aliases",
    )
    check(all(type(value[k]) is int and 0 <= value[k] < 2**63 for k in COUNTS), "counter")
    check(
        value["completed"] <= value["planned"] == 15
        and value["verified"] <= value["produced"] == 0
        and (value["state"] != "sealed" or value["completed"] == 15),
        "progress",
    )
    check(instant(value["heartbeat"]) <= instant(value["observed"]), "future heartbeat")


def classify(now, raw=None, manifest=False, launch=False, terminal=None, previous=None):
    if raw is None:
        return (
            "sealed"
            if terminal is not None and terminal[:3] == ALIASES and terminal[3] <= now
            else "prepared"
            if manifest or launch
            else "unknown"
        ), None
    try:
        obs = parse(raw)
        validate(obs)
        seen = instant(obs["observed"])
        beat = instant(obs["heartbeat"])
        check(seen <= now and (previous is None or seen >= instant(previous["observed"])), "source time")
    except (KeyError, TypeError, ValueError):
        return "stale", previous
    if terminal is not None and terminal[:3] == ALIASES and beat <= terminal[3] <= now:
        return "sealed", obs
    state = obs["state"]
    return ("stale" if state == "running" and now - beat > 600 else state), obs


class Heartbeat:
    """Use an independent timer during long individual work units."""

    def __init__(self, vault):
        self.vault = vault
        self.start = monotonic()
        self.stop = Event()
        self.lock = Lock()
        self.count = 0
        self.error = False
        self.thread = Thread(target=self.loop, daemon=True)

    def write(self, state):
        with self.lock:
            check(not self.error, "heartbeat failure")
            now = datetime.now(UTC).timestamp()
            value = snapshot(now, int(monotonic() - self.start), self.count, state)
            self.vault.put("operations", "operations", "state.json", encode(value))

    def loop(self):
        while not self.stop.wait(240):
            try:
                self.write("running")
            except Exception:
                self.error = True
                self.stop.set()

    def __enter__(self):
        self.write("prepared")
        self.write("running")
        self.thread.start()
        return self

    def completed(self, n):
        check(n == self.count + 1, "unit order")
        self.count = n
        self.write("running")

    def __exit__(self, kind, value, tb):
        self.stop.set()
        self.thread.join()
        self.write("failed" if kind else "sealed")
