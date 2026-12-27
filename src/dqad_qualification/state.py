#!/usr/bin/env python3
# Script Name  : state.py
# Description  : Offline DESI job-state writer, terminal and recovery witness
# Repository   : desi-qso-anomaly-detection
# Author       : Sol (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Through the qualification fixtures only.
"""CAB local v1 producer and a fixture reader for DESI's two phases."""

import json
import re
from datetime import UTC, datetime
from pathlib import Path

from .custody import (
    Journal,
    checked_directory,
    digest,
    encode,
    is_digest,
    nothing,
    parse,
    private_child,
    publish,
    read_bytes,
    require,
    verify,
    writer_lock,
)

PHASES = {"desi-preflight": 3, "desi-calibration": 11}
MAX_INT = 2**53 - 1
COUNTS = "planned completed produced verified elapsed ceiling".split()
FIELDS = {"schema", "host", "run", "phase", "state", "observed", "heartbeat", *COUNTS}
TERMINALS = {"failed", "sealed"}
STATES = {"prepared", "running", *TERMINALS}
BUNDLE = "8de552a20d53c55c4d38bd60f2c4e950f4a8e6ce26d3ac3e97507fd93fc419b5"


def integer(value):
    return type(value) is int and 0 <= value <= MAX_INT


def run_alias(value):
    return type(value) is str and re.fullmatch(r"run-[0-9a-f]{12}", value) is not None


def stamp(value):
    require(integer(value), "UTC source time")
    return datetime.fromtimestamp(value, UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def instant(value):
    require(type(value) is str and len(value) == 20 and value.endswith("Z"), "UTC seconds")
    n = int(datetime.fromisoformat(value).timestamp())
    require(value == stamp(n), "noncanonical UTC seconds")
    return n


def validate(value, now=None):
    require(type(value) is dict and set(value) == FIELDS, "CAB fields")
    require(type(value["schema"]) is int and value["schema"] == 1 and value["host"] == "ml01", "CAB schema")
    require(
        run_alias(value["run"])
        and type(value["phase"]) is str
        and value["phase"] in PHASES
        and type(value["state"]) is str
        and value["state"] in STATES,
        "unknown CAB alias",
    )
    require(all(integer(value[key]) for key in COUNTS), "invalid counter")
    require(
        value["produced"] == value["verified"] == 0
        and value["ceiling"] > 0
        and value["completed"] <= value["planned"] == PHASES[value["phase"]],
        "invalid CAB progress",
    )
    state = value["state"]
    require(
        (state != "prepared" or value["completed"] == 0)
        and (state != "sealed" or value["completed"] == value["planned"])
        and (state == "failed" or value["elapsed"] <= value["ceiling"]),
        "invalid CAB state",
    )
    observed = instant(value["observed"])
    require(instant(value["heartbeat"]) <= observed and (now is None or observed <= now), "future time")
    return value


def decode(raw, now):
    require(type(raw) is bytes and len(raw) <= 4096, "CAB byte limit")

    def unique(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), "duplicate CAB field")
        return result

    return validate(json.loads(raw.decode("utf-8"), object_pairs_hook=unique), now)


def check_bundle(manifest, files):
    """Verify the five pinned contract files given as an offline byte mapping."""
    require(digest(manifest) == BUNDLE, "CAB manifest digest")
    rows = [line.split("  ") for line in manifest.decode().splitlines()]
    require(len(rows) == 5 and len(files) == 5, "CAB file count")
    for sha, name in rows:
        require(name in files and digest(files[name]) == sha, "CAB contract change")


def _transition(previous, value):
    if previous is None:
        require(value["state"] == "prepared" and value["completed"] == 0 and value["elapsed"] == 0, "launch state")
        return
    if previous == value:
        return
    require(previous["state"] not in TERMINALS, "immutable terminal outcome")
    require(
        all(previous[key] == value[key] for key in ("run", "phase", "host", "planned", "ceiling")),
        "changed registration",
    )
    require(instant(value["observed"]) > instant(previous["observed"]), "conflicting or old source time")
    for key in ("heartbeat", "completed", "elapsed", "produced", "verified"):
        require(value[key] >= previous[key], "regressed observation")
    require(
        (previous["state"] != "running" or value["state"] != "prepared")
        and (value["state"] != "sealed" or previous["state"] == "running"),
        "invalid state transition",
    )


class JobState:
    """One durable phase with a registered path and separate authenticated witnesses."""

    def __init__(self, root, run, phase):
        require(run_alias(run) and type(phase) is str and phase in PHASES, "unknown phase registration")
        self.root = Path(root).absolute()
        self.run = run
        self.phase = phase
        info = checked_directory(self.root)
        self.mount = info.st_dev
        self.base = self.root / "private" / run / phase
        self.destination = self.root / "public" / run / "ops" / phase / "job-state.json"

    def _directories(self, path):
        current = self.root
        for component in path.relative_to(self.root).parts:
            current /= component
            if not current.exists():
                private_child(current)
            checked_directory(current, mount=self.mount)

    def register(self, release, *, predecessor=None, failed=None):
        body = verify(release, "release-controller")
        fields = {"run", "phase", "ceiling", "freeze", "claim", "predecessor", "retry"}
        require(type(body) is dict and set(body) == fields, "release fields")
        require(body["run"] == self.run and body["phase"] == self.phase, "release binding")
        require(
            integer(body["ceiling"]) and body["ceiling"] > 0 and is_digest(body["freeze"]), "release limit or freeze"
        )
        require(
            is_digest(body["claim"]) if self.phase == "desi-calibration" else body["claim"] is None, "selection claim"
        )
        prior = None
        if failed is not None:
            outcome = failed.terminal()
            prior = failed.registration()
            require(
                outcome is not None
                and outcome["state"] == "failed"
                and failed.run != self.run
                and failed.phase == self.phase
                and prior["freeze"] == body["freeze"]
                and prior["claim"] == body["claim"]
                and body["retry"] == failed.binding(),
                "failed retry changed scientific commitments",
            )
            # A retry stays in the failed phase, inheriting its original prerequisite.
            require(body["predecessor"] == prior["predecessor"], "retry changed predecessor")
        else:
            require(body["retry"] is None, "unlinked failed retry")
            if self.phase == "desi-calibration":
                require(predecessor is not None, "missing predecessor")
                outcome = predecessor.terminal()
                require(
                    predecessor.phase == "desi-preflight"
                    and predecessor.run == self.run
                    and outcome is not None
                    and outcome["state"] == "sealed"
                    and body["predecessor"] == predecessor.binding(),
                    "unsealed predecessor",
                )
            else:
                require(predecessor is None and body["predecessor"] is None, "unexpected predecessor")
        with writer_lock(self.root):
            self._directories(self.base)
            self._directories(self.destination.parent)
            record = {"release": release, "prior": prior, "bundle": BUNDLE, "planned": PHASES[self.phase]}
            publish(self.base / "registration.json", encode(record))

    def _record(self):
        checked_directory(self.base, mount=self.mount)
        record = parse(read_bytes(self.base / "registration.json"))
        require(record["bundle"] == BUNDLE and record["planned"] == PHASES[self.phase], "changed CAB registration")
        body = verify(record["release"], "release-controller")
        require(body["run"] == self.run and body["phase"] == self.phase, "wrong registered alias")
        return record

    def registration(self):
        return self._record()["release"]["body"]

    def binding(self):
        return digest(encode(self._record()))

    def _history(self):
        return Journal(self.base, "checkpoint", self.binding(), "verifier")

    def _events(self):
        events, head = self._history().read()
        if self.destination.exists():
            try:
                public = decode(read_bytes(self.destination, 4096), MAX_INT)
            except (ValueError, OSError):
                public = None
            require(
                public is None
                or any(event["kind"] == "observation" and event["snapshot"] == public for event in events),
                "lost durable progress",
            )
        return events, head

    @staticmethod
    def _last(events):
        observations = [event["snapshot"] for event in events if event["kind"] == "observation"]
        return observations[-1] if observations else None

    def terminal(self):
        record = self.base / "terminal.json"
        if not record.exists():
            events, _head = self._events()
            last = self._last(events)
            require(last is None or last["state"] not in TERMINALS, "lost terminal receipt")
            return None
        body = verify(parse(read_bytes(record)), "verifier")
        require(body["binding"] == self.binding(), "terminal receipt out of scope")
        events, _head = self._events()
        last = self._last(events)
        validate(body["snapshot"])
        _transition(last, body["snapshot"])
        require(body["snapshot"]["state"] in TERMINALS, "wrong terminal state")
        return body["snapshot"]

    def checkpoint(self):
        events, head = self._events()
        last = self._last(events)
        require(last is not None, "missing durable checkpoint")
        return last, head, events

    def inspect(self, raw, now):
        """Fixture reader. Preserve observation time on replay or invalid input."""
        try:
            terminal = self.terminal()
            events, _head = self._events()
            last = self._last(events)
        except (OSError, ValueError, KeyError, TypeError):
            return "hold", None, "lost or contradictory durable evidence"
        try:
            if raw is None:
                return (terminal["state"], terminal, None) if terminal else ("hold", last, "missing observation")
            observation = decode(raw, now)
            require(
                observation["run"] == self.run
                and observation["phase"] == self.phase
                and observation["ceiling"] == self.registration()["ceiling"],
                "unregistered observation",
            )
            if terminal is not None:
                late_conflict = observation != terminal and (
                    observation["state"] in TERMINALS or observation["observed"] >= terminal["observed"]
                )
                return terminal["state"], terminal, "terminal conflict" if late_conflict else None
            if observation["state"] in TERMINALS:
                return "hold", last, "unconfirmed terminal"
            _transition(last, observation)
            require(observation == last, "unwitnessed observation")
            if observation["state"] == "running" and now - instant(observation["heartbeat"]) > 600:
                return "stale", last, "heartbeat expired"
            if observation["state"] == "running" and observation["elapsed"] >= observation["ceiling"]:
                return "hold", last, "ceiling reached"
            return observation["state"], last, None
        except (OSError, ValueError, KeyError, TypeError):
            if terminal is not None:
                return terminal["state"], terminal, "invalid observation"
            return "hold", last, "invalid observation"

    def publish(self, observation, now, *, proof=None, fault=nothing):
        validate(observation, now)
        with writer_lock(self.base):
            events, _head = self._events()
            last = self._last(events)
            require(observation["run"] == self.run and observation["phase"] == self.phase, "observation scope")
            require(observation["ceiling"] == self.registration()["ceiling"], "changed ceiling")
            terminal = self.terminal()
            if terminal is not None:
                require(observation == terminal, "immutable terminal outcome")
            _transition(last, observation)
            if last != observation:
                completed_before = last["completed"] if last else 0
                require(observation["completed"] - completed_before in {0, 1}, "skipped verified unit")
                if observation["completed"] > completed_before:
                    require(
                        verify(proof, "verifier") == {"binding": self.binding(), "unit": observation["completed"]},
                        "missing independent unit verification",
                    )
                if last is not None:
                    old_charge = last["elapsed"]
                    for event in events:
                        if event["kind"] == "incident":
                            old_charge = max(old_charge, event["charge"])
                    require(observation["elapsed"] >= old_charge, "regressed durable charge")
                    if last["state"] == "running" and old_charge == last["elapsed"]:
                        require(
                            instant(observation["heartbeat"]) - instant(last["heartbeat"]) <= 240,
                            "missed active charge cadence",
                        )
                if observation["state"] in TERMINALS:
                    require(
                        terminal == observation,
                        "terminal requires separate authenticated evidence",
                    )
                self._history().append({"kind": "observation", "snapshot": observation})
            checked_directory(self.destination.parent, mount=self.mount)
            publish(self.destination, encode(observation), replace=True, fault=fault)

    def finish(self, receipt, now):
        body = verify(receipt, "verifier")
        require(set(body) == {"binding", "snapshot"} and body["binding"] == self.binding(), "terminal binding")
        observation = body["snapshot"]
        validate(observation, now)
        with writer_lock(self.base):
            events, _head = self._events()
            last = self._last(events)
            previous = self.terminal()
            require(
                last is not None
                and observation["state"] in TERMINALS
                and observation["completed"] == last["completed"],
                "missing verified final units",
            )
            require(
                observation["run"] == self.run
                and observation["phase"] == self.phase
                and observation["ceiling"] == self.registration()["ceiling"],
                "terminal out of scope",
            )
            minimum_charge = max([last["elapsed"], *(e["charge"] for e in events if e["kind"] == "incident")])
            require(observation["elapsed"] >= minimum_charge, "terminal omitted interruption charge")
            _transition(last, observation)
            if previous is None:
                publish(self.base / "terminal.json", encode(receipt))
            else:
                require(previous == observation, "contradictory terminal receipt")
        self.publish(observation, now)

    def recover(self, order, now, *, fault=nothing):
        requested = verify(order, "release-controller")
        fields = {"binding", "incident", "checkpoint", "stop_upper", "remaining", "claim"}
        require(set(requested) == fields and requested["binding"] == self.binding(), "recovery scope")
        require(requested["claim"] == self.registration()["claim"], "changed consumed claim")
        require(is_digest(requested["incident"]), "missing incident alias")
        require(integer(requested["remaining"]) and 0 < requested["remaining"], "unbounded remaining work")
        require(integer(requested["stop_upper"]) and requested["stop_upper"] <= now, "unbounded interrupted work")
        with writer_lock(self.base):
            require(self.terminal() is None, "terminal aliases cannot recover")
            last, head, events = self.checkpoint()
            require(last["state"] == "running", "no verified interrupted work")
            incidents = [e for e in events if e["kind"] == "incident"]
            for event in incidents:
                if event["request"]["incident"] == requested["incident"]:
                    require(event["request"] == requested, "conflicting incident replay")
                    require(events[-1] == event, "incident already superseded")
                    return event["charge"], last["completed"] + 1
            require(head == requested["checkpoint"], "stale or missing recovery checkpoint")
            require(not incidents or events[-1]["kind"] == "observation", "no new observation since recovery")
            bound_start = instant(last["observed"])
            require(requested["stop_upper"] >= bound_start, "worker stop precedes checkpoint")
            charge = last["elapsed"] + max(240, requested["stop_upper"] - bound_start)
            remaining_margin = (5 * requested["remaining"] + 3) // 4
            require(charge + remaining_margin <= last["ceiling"], "recovery would exceed ceiling")
            self._history().append(
                {"kind": "incident", "request": requested, "charge": charge, "last_source": last["observed"]},
                fault=fault,
            )
            return charge, last["completed"] + 1


def observation(job, at, elapsed=0, completed=0, state="prepared", *, heartbeat=None):
    return validate(
        dict(
            schema=1,
            host="ml01",
            run=job.run,
            phase=job.phase,
            state=state,
            observed=stamp(at),
            heartbeat=stamp(at if heartbeat is None else heartbeat),
            planned=PHASES[job.phase],
            completed=completed,
            produced=0,
            verified=0,
            elapsed=elapsed,
            ceiling=job.registration()["ceiling"],
        ),
        at,
    )
