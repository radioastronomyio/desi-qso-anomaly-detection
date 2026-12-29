#!/usr/bin/env python3
# Script Name  : custody.py
# Description  : Offline DESI qualification custody and durable record doubles
# Repository   : desi-qso-anomaly-detection
# Author       : Sol (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Through the qualification fixtures only.
"""Protected fixture channels and signed, append-only audit evidence."""

import fcntl
import hashlib
import hmac
import json
import os
import re
import stat
import tempfile
from contextlib import contextmanager
from pathlib import Path

ROLES = ("selector", "scorer", "verifier", "operations", "reader")
READ = {
    "selector": {"keys", "labels", "blinded", "schedule"},
    "scorer": {"blinded", "measurements"},
    "verifier": {"blinded", "schedule", "measurements", "audit", "seal"},
    "operations": {"state"},
    "reader": set(),
}
WRITE = {
    "selector": {"keys", "labels", "blinded", "schedule"},
    "scorer": {"measurements"},
    "verifier": {"seal"},
    "operations": {"state"},
    "reader": set(),
}
# A local MAC represents independent signers in the fixture, with no live key path.
SIGNERS = frozenset((*ROLES, "audit-service", "release-controller", "test-holder", "test-rater"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(value):
    """Exactly the canonical JSON encoder used by Order A."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(value).hexdigest()


def is_digest(value):
    return type(value) is str and re.fullmatch("[0-9a-f]{64}", value) is not None


def parse(raw):
    def unique(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), "duplicate JSON key")
        return result

    value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    require(encode(value) == raw, "noncanonical private record")
    return value


def sign(actor, value):
    require(actor in SIGNERS, "unknown fixture signer")
    key = f"qualification-07-invented-mac-v1/{actor}".encode()
    return {"actor": actor, "body": value, "mac": hmac.new(key, encode(value), "sha256").hexdigest()}


def verify(receipt, actor):
    require(type(receipt) is dict and set(receipt) == {"actor", "body", "mac"}, "signature shape")
    require(receipt["actor"] == actor and type(receipt["mac"]) is str, "signature actor")
    expected = sign(actor, receipt["body"])["mac"]
    require(hmac.compare_digest(receipt["mac"], expected), "signature integrity")
    return receipt["body"]


def nothing(_point):
    """Default fault hook for fixture publication."""


def checked_directory(path, uid=None, mount=None):
    path = Path(path).absolute()
    require(path == path.resolve(), "linked directory")
    info = path.lstat()
    require(stat.S_ISDIR(info.st_mode), "directory type")
    expected_uid = os.geteuid() if uid is None else uid
    require(info.st_uid == expected_uid and info.st_mode & 0o022 == 0, "wrong owner or shared path")
    require(mount is None or info.st_dev == mount, "different mount")
    return info


def private_child(path):
    """Create an isolated disposable fixture channel and flush the parent."""
    path.mkdir(mode=0o700)
    fsync_directory(path.parent)


def fsync_directory(path):
    with_fd = os.open(path, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
    try:
        os.fsync(with_fd)
    finally:
        os.close(with_fd)


def read_bytes(path, limit=16 * 1024 * 1024):
    directory = checked_directory(path.parent)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as file:
        file_info = os.fstat(file.fileno())
        require(
            stat.S_ISREG(file_info.st_mode)
            and file_info.st_nlink == 1
            and file_info.st_uid == directory.st_uid
            and file_info.st_dev == directory.st_dev
            and file_info.st_mode & 0o022 == 0,
            "insecure fixture file",
        )
        data = file.read(limit + 1)
        require(len(data) <= limit, "fixture record too large")
    return data


@contextmanager
def writer_lock(root):
    checked_directory(root)
    # Lock the pinned directory itself so there is no replaceable lock filename.
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    except BlockingIOError as error:
        raise ValueError("competing writer") from error
    finally:
        os.close(fd)


def publish(path, data, *, replace=False, fault=nothing):
    """Flush complete bytes, publish in the same directory, then flush the name."""
    directory = checked_directory(path.parent)
    if replace and os.path.lexists(path):
        read_bytes(path)
    fd, staged_name = tempfile.mkstemp(prefix=".staged-", dir=path.parent)
    staged = Path(staged_name)
    try:
        with os.fdopen(fd, "wb") as file:
            file.write(data)
            file.flush()
            fault("before-file-sync")
            os.fsync(file.fileno())
            fault("after-file-sync")
        require(read_bytes(staged) == data, "partial fixture write")
        require(checked_directory(path.parent).st_ino == directory.st_ino, "replaced directory")
        fault("before-publication")
        if replace:
            os.replace(staged, path)
        else:
            os.link(staged, path, follow_symlinks=False)
            staged.unlink()
        fault("after-publication")
        fault("before-directory-sync")
        fsync_directory(path.parent)
        fault("after-directory-sync")
    finally:
        # After a real crash harmless staging names can remain; readers ignore
        # those names and only trust authenticated objects and durable witnesses.
        staged.unlink(missing_ok=True)


class Journal:
    """Append-only fixture witness. The enclosing writer holds its directory lock."""

    def __init__(self, root, name, binding, signer):
        self.root = root
        self.name = name
        self.binding = binding
        self.signer = signer

    def read(self):
        files = sorted(path for path in self.root.iterdir() if path.name.startswith(f"{self.name}-"))
        previous = self.binding
        output = []
        for index, path in enumerate(files):
            require(path.name == f"{self.name}-{index:08}.json", "missing witness record")
            raw = read_bytes(path)
            body = verify(parse(raw), self.signer)
            require(
                body["index"] == index and body["previous"] == previous and body["binding"] == self.binding,
                "witness chain",
            )
            output.append(body["event"])
            previous = digest(raw)
        return output, previous

    def append(self, event, fault=nothing):
        history, previous = self.read()
        body = {"binding": self.binding, "event": event, "index": len(history), "previous": previous}
        raw = encode(sign(self.signer, body))
        path = self.root / f"{self.name}-{len(history):08}.json"
        publish(path, raw, fault=fault)
        require(read_bytes(path) == raw, "witness readback")
        return digest(raw)


class RoleVault:
    """Application-level role doubles for invented objects and privileged events."""

    def __init__(self, root):
        self.root = Path(root).absolute()
        self.identity = checked_directory(self.root)
        self.audit = self.root / "protected-events"
        self.objects = self.root / "role-objects"
        if not self.audit.exists():
            private_child(self.audit)
        if not self.objects.exists():
            private_child(self.objects)
        self.trail = Journal(self.audit, "event", "invented-seven-custody", "audit-service")

    def _checked(self):
        info = checked_directory(self.root, self.identity.st_uid, self.identity.st_dev)
        require(info.st_ino == self.identity.st_ino, "wrong custody root")
        checked_directory(self.objects, mount=info.st_dev)
        checked_directory(self.audit, mount=info.st_dev)

    def _event(self, actor, operation, alias, at, reason, outcome):
        require(type(at) is int and at >= 0, "audit UTC seconds")
        event = dict(actor=actor, event=operation, alias=alias, utc=at, reason=reason, outcome=outcome)
        self.trail.append(event)

    def access(self, role, alias, at, *, data=None, inherited=(), privileged=False):
        writing = data is not None
        operation = "write" if writing else "read"
        grants = WRITE if writing else READ
        actor = role if type(role) is str and role in ROLES else "unknown"
        object_alias = alias if type(alias) is str and alias in set().union(*READ.values()) else "unknown"
        self._checked()
        with writer_lock(self.audit):
            try:
                require(not inherited and not privileged, "unsafe session")
                require(object_alias in grants.get(actor, ()), "role denied")
                path = self.objects / f"{object_alias}.json"
                if writing:
                    require(type(data) is bytes, "fixture payload type")
                    payload = parse(data)
                    if alias == "state":
                        from .state import validate

                        validate(payload)
                    if alias == "seal":
                        verify(payload, "verifier")
                    publish(path, data)
                    result = None
                else:
                    result = read_bytes(path)
            except (ValueError, OSError):
                self._event(actor, operation, object_alias, at, "fixture-access", "denied")
                raise
            self._event(actor, operation, object_alias, at, "fixture-access", "allowed")
        return result

    def privileged_event(self, actor, operation, alias, at, reason, outcome):
        self._checked()
        require(
            actor in {"test-holder", "test-rater"}
            and operation in {"root-session", "sudo", "read", "write"}
            and alias in {"unrelated", "keys", "labels", "seal"}
            and reason in {"fixture-maintenance", "fixture-probe"}
            and outcome in {"denied", "allowed"},
            "unrecognized privileged event",
        )
        with writer_lock(self.audit):
            self._event(actor, operation, alias, at, reason, outcome)

    def reconcile(self, attestations, expected_events, expected_head):
        """Check independent expected coverage, including across a fresh process."""
        self._checked()
        with writer_lock(self.audit):
            events, head = self.trail.read()
        require(len(attestations) == 2, "missing holder attestation")
        for actor, receipt in zip(("test-holder", "test-rater"), attestations, strict=True):
            require(
                verify(receipt, actor) == {"non_access": True, "scope": "invented-seven-custody"},
                "invalid holder attestation",
            )
        require(events == expected_events and head == expected_head, "missing or altered audit coverage")
        require(
            not any(
                (event["actor"] not in ROLES or event["event"] in {"root-session", "sudo"})
                and event["alias"] in {"keys", "labels", "seal"}
                and event["outcome"] == "allowed"
                for event in events
            ),
            "privileged study event",
        )
        return head
