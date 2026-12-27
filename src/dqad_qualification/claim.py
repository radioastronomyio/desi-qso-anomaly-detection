#!/usr/bin/env python3
# Script Name  : claim.py
# Description  : Offline DESI one-claim, durable key and schedule protocol
# Repository   : desi-qso-anomaly-detection
# Author       : Sol (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Through the qualification fixtures only.
"""Persist purpose material and verify it from disk before any commitment."""

import hashlib
from pathlib import Path

from .custody import (
    Journal,
    checked_directory,
    digest,
    encode,
    fsync_directory,
    is_digest,
    nothing,
    parse,
    private_child,
    publish,
    read_bytes,
    require,
    sign,
    verify,
    writer_lock,
)
from .state import run_alias

PURPOSES = ("hosts", "controls", "split", "plants", "geometry", "audit", "bootstrap")
RATING = "future-rating-order"
VERSION = "qualification-07-invented-v1"
BINDINGS = {"release", "freeze", "population", "selection", "preflight", "opening_sources"}
EVENTS = ("claim", "keys", "recovered", "commitment", "schedule")


def _found(path):
    # A broken symlink is evidence of a conflict, not permission to create.
    return path.exists() or path.is_symlink()


def _material(claim):
    return {
        purpose: digest(encode([VERSION, "invented-purpose-material", purpose, claim, index]))
        for index, purpose in enumerate(PURPOSES)
    }


class PurposeStream:
    """Deterministic synthetic tape, bound to purpose, population and context."""

    def __init__(self, claim, keys):
        require(keys == _material(claim), "changed or incomplete purpose material")
        self.claim = claim.copy()
        self.keys = keys.copy()
        self.records = {}

    def _bytes(self, purpose, context, population, count):
        require(type(purpose) is str and purpose in PURPOSES, "unknown or reserved purpose")
        require(type(context) is str and bool(context), "missing purpose context")
        require(type(count) is int and 0 <= count <= 12_000_000, "invalid fixture stream length")
        identity = purpose, context
        require(identity not in self.records, "purpose replay or reroll")
        key = self.keys[purpose]
        record = [
            VERSION,
            purpose,
            context,
            digest(encode(population)),
            digest(key.encode()),
            count,
            self.claim["freeze"],
            self.claim["selection"],
            self.claim["population"],
        ]
        self.records[identity] = record
        return hashlib.shake_256(encode([key, record])).digest(8 * count)

    def take_array(self, purpose, context, population, count):
        import numpy as np

        return np.frombuffer(self._bytes(purpose, context, population, count), dtype="<u8")

    def take(self, purpose, context, population, count):
        raw = self._bytes(purpose, context, population, count)
        return tuple(int.from_bytes(raw[start : start + 8], "little") for start in range(0, len(raw), 8))


class ClaimStore:
    """Synthetic custodian. No operational roots, keys or authorities are accepted."""

    def __init__(self, root, binding):
        require(
            type(binding) is dict and set(binding) == BINDINGS and all(is_digest(x) for x in binding.values()),
            "incomplete release binding",
        )
        self.root = Path(root).absolute()
        self.identity = checked_directory(self.root)
        self.binding = binding.copy()
        self.witness = Journal(self.root, "claim-event", digest(encode(binding)), "audit-service")
        self.key_root = self.root / "custodian-keys"
        self.fresh = None
        self.claimant = False

    def _safe(self):
        info = checked_directory(self.root, self.identity.st_uid, self.identity.st_dev)
        require(info.st_ino == self.identity.st_ino, "changed claim root")

    def _history(self):
        history, _head = self.witness.read()
        require(tuple(e["stage"] for e in history) == EVENTS[: len(history)], "invalid claim witness order")
        return history

    def _append(self, stage, raw, fault):
        fault(f"before-{stage}-witness")
        self.witness.append({"stage": stage, "sha256": digest(raw)})
        fault(f"after-{stage}-witness")

    def _read(self, path, actor):
        raw = read_bytes(path)
        return verify(parse(raw), actor), raw

    def _claim(self, alias):
        history = self._history()
        require(history, "missing claim witness")
        body, raw = self._read(self.root / "claim.json", "release-controller")
        require(body == {"alias": alias, **self.binding} and history[0]["sha256"] == digest(raw), "claim conflict")
        return body, history

    def _ensure_match(self, raw, path, stage, history):
        index = EVENTS.index(stage)
        if len(history) > index:
            observed = read_bytes(path)
            require(history[index]["sha256"] == digest(observed) and observed == raw, "changed witnessed stage")
            return True
        return False

    def register(self, alias, release, *, fault=nothing):
        require(run_alias(alias), "invalid claim alias")
        body = verify(release, "release-controller")
        require(body == {"alias": alias, **self.binding}, "claim release mismatch")
        self._safe()
        with writer_lock(self.root):
            require(not self._history() and not _found(self.root / "claim.json"), "claim already consumed")
            if not _found(self.key_root):
                private_child(self.key_root)
            checked_directory(self.key_root, mount=self.identity.st_dev)
            require(not any(self.key_root.iterdir()), "unexpected prior recovery material")
            fault("before-claim")
            raw = encode(release)
            publish(self.root / "claim.json", raw, fault=lambda step: fault(f"claim:{step}"))
            fault("after-claim")
            self._append("claim", raw, fault)
            self.fresh = alias
            self.claimant = True
        return digest(raw)

    def persist_keys(self, alias, *, fault=nothing):
        self._safe()
        with writer_lock(self.root):
            claim, history = self._claim(alias)
            require(self.fresh == alias and len(history) == 1, "no authority to draw material a second time")
            path = self.key_root / "recovery.json"
            require(not _found(path), "key material already exists")
            checked_directory(self.key_root, mount=self.identity.st_dev)
            self.fresh = None  # Any error after generating material consumes this attempt.
            raw = encode(
                sign(
                    "selector",
                    {
                        "claim": claim,
                        "version": VERSION,
                        "purposes": list(PURPOSES),
                        "keys": _material(claim),
                    },
                )
            )
            publish(path, raw, fault=lambda step: fault(f"keys:{step}"))
            self._append("keys", raw, fault)

    def _keys(self, alias):
        claim, history = self._claim(alias)
        require(len(history) >= 2, "ambiguous consumed claim or incomplete material")
        checked_directory(self.key_root, mount=self.identity.st_dev)
        body, raw = self._read(self.key_root / "recovery.json", "selector")
        require(
            body == {"claim": claim, "version": VERSION, "purposes": list(PURPOSES), "keys": _material(claim)}
            and history[1]["sha256"] == digest(raw),
            "wrong recovery material or key integrity",
        )
        return claim, body["keys"], history, digest(raw)

    def recover_keys(self, alias, *, fault=nothing):
        self._safe()
        with writer_lock(self.root):
            require(not self.claimant, "volatile claimant cannot sign recovery")
            fault("before-recovery-readback")
            _claim, _keys, history, key_digest = self._keys(alias)
            fault("after-recovery-readback")
            raw = encode(sign("selector", {"alias": alias, "recovered": key_digest}))
            self._stage(self.root / "recovered.json", raw, "recovered", history, fault)
            return key_digest

    def _stage(self, path, raw, stage, history, fault):
        if self._ensure_match(raw, path, stage, history):
            return
        if _found(path):
            # A published name without a witness can only be completed if the
            # immutable approved inputs independently reproduce every byte.
            require(read_bytes(path) == raw, "unwitnessed publication conflict")
            fsync_directory(path.parent)
        else:
            fault(f"before-{stage}")
            publish(path, raw, fault=lambda step: fault(f"{stage}:{step}"))
            fault(f"after-{stage}")
        self._append(stage, raw, fault)

    def _commitment(self, alias, history, keys, keys_digest):
        require(len(history) >= 3, "commitment requires durable recovery")
        recovered = encode(sign("selector", {"alias": alias, "recovered": keys_digest}))
        self._ensure_match(recovered, self.root / "recovered.json", "recovered", history)
        return encode(
            sign(
                "selector",
                {
                    "alias": alias,
                    "binding": self.binding,
                    "rating_namespace": RATING,
                    "purposes": {purpose: digest(keys[purpose].encode()) for purpose in PURPOSES},
                },
            )
        )

    def commit(self, alias, *, fault=nothing):
        self._safe()
        with writer_lock(self.root):
            _claim, keys, history, keys_digest = self._keys(alias)
            raw = self._commitment(alias, history, keys, keys_digest)
            self._stage(self.root / "commitment.json", raw, "commitment", history, fault)
            return digest(raw)

    def run(self, alias, build, verify_schedule, *, fault=nothing):
        """Build and independently replay the exact private synthetic schedule.

        Both fixture implementations receive a new purpose stream. The sealed
        artifact includes its full call inventory and cannot contain raw seeds.
        """
        require(build is not verify_schedule, "independent schedule replay required")
        self._safe()
        with writer_lock(self.root):
            claim, keys, history, keys_digest = self._keys(alias)
            commitment = self._commitment(alias, history, keys, keys_digest)
            require(
                self._ensure_match(commitment, self.root / "commitment.json", "commitment", history),
                "schedule requires durable commitment",
            )
            writer, reader = PurposeStream(claim, keys), PurposeStream(claim, keys)
            value, expected = build(writer), verify_schedule(reader)
            records = [writer.records[key] for key in sorted(writer.records)]
            require(
                writer.records == reader.records
                and {purpose for purpose, _context in writer.records} == set(PURPOSES)
                and encode(value) == encode(expected),
                "divergent independent schedule replay",
            )
            raw = encode(
                sign(
                    "selector",
                    {
                        "alias": alias,
                        "commitment": digest(commitment),
                        "records": records,
                        "schedule": value,
                    },
                )
            )
            require(not any(key.encode() in raw for key in keys.values()), "raw purpose material leaked")
            path = self.root / "schedule.json"
            self._stage(path, raw, "schedule", history, fault)
            require(read_bytes(path) == raw, "schedule readback")
            return digest(raw)
