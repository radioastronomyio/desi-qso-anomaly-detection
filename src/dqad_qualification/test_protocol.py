#!/usr/bin/env python3
# Script Name  : test_protocol.py
# Description  : Invented fixtures for DESI custody, claims and CAB job state
# Repository   : desi-qso-anomaly-detection
# Author       : Sol (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Run only after the fixture and oracle checkpoint is committed.
"""Offline positive and adversarial fixtures for qualification 7.2 and 7.4."""

import os

import pytest

from .claim import BINDINGS, PURPOSES, ClaimStore
from .custody import (
    READ,
    ROLES,
    WRITE,
    RoleVault,
    checked_directory,
    digest,
    encode,
    publish,
    read_bytes,
    sign,
    writer_lock,
)
from .state import JobState, decode, observation

ALIAS = "run-abcdef012345"
OTHER = "run-abcdef012346"
AT = 1_700_000_000


class Interrupted(Exception):
    pass


def fail_at(expected):
    def inject(step):
        if step == expected:
            raise Interrupted(step)

    return inject


def release(job, *, ceiling=1000, predecessor=None, failed=None):
    return sign(
        "release-controller",
        dict(
            run=job.run,
            phase=job.phase,
            ceiling=ceiling,
            freeze="a" * 64,
            claim="b" * 64 if job.phase == "desi-calibration" else None,
            predecessor=predecessor.binding() if predecessor else None,
            retry=failed.binding() if failed else None,
        ),
    )


def prepare(tmp_path, *, ceiling=1000):
    job = JobState(tmp_path, ALIAS, "desi-preflight")
    job.register(release(job, ceiling=ceiling))
    job.publish(observation(job, AT), AT)
    job.publish(observation(job, AT + 1, 1, state="running"), AT + 1)
    return job


def recovery(job, tail, *, incident="c" * 64, remaining=8):
    _last, head, _events = job.checkpoint()
    return sign(
        "release-controller",
        dict(
            binding=job.binding(),
            checkpoint=head,
            incident=incident,
            stop_upper=tail,
            remaining=remaining,
            claim=job.registration()["claim"],
        ),
    )


def terminal(job, value, at):
    job.finish(sign("verifier", {"binding": job.binding(), "snapshot": value}), at)


def test_restarted_job_source_time_and_failure_precedence(tmp_path):
    job = prepare(tmp_path)
    original = job.destination.read_bytes()
    assert job.destination.relative_to(tmp_path / "public").as_posix() == (f"{ALIAS}/ops/desi-preflight/job-state.json")
    fresh = JobState(tmp_path, ALIAS, "desi-preflight")
    assert fresh.inspect(original, AT + 601) == ("running", decode(original, AT + 601), None)
    assert fresh.inspect(original, AT + 602)[::2] == ("stale", "heartbeat expired")
    failed = observation(job, AT + 10, 10, state="failed")
    # Simulate the terminal receipt reaching the independent witness while a
    # client is still reading the previous heartbeat.
    terminal(fresh, failed, AT + 10)
    reboot = JobState(tmp_path, ALIAS, "desi-preflight")
    assert reboot.inspect(original, AT + 11) == ("failed", failed, None)
    later = encode(observation(job, AT + 12, 12, state="running"))
    assert reboot.inspect(later, AT + 12) == ("failed", failed, "terminal conflict")
    with pytest.raises(ValueError, match="immutable"):
        reboot.publish(decode(later, AT + 12), AT + 12)
    next_job = JobState(tmp_path, ALIAS, "desi-calibration")
    with pytest.raises(ValueError, match="unsealed predecessor"):
        next_job.register(release(next_job, predecessor=reboot), predecessor=reboot)
    retry = JobState(tmp_path, OTHER, "desi-preflight")
    with pytest.raises(ValueError, match="retry"):
        retry.register(release(retry, failed=reboot))
    retry.register(release(retry, failed=reboot, ceiling=1200), failed=reboot)
    assert reboot.terminal() == failed
    assert retry.registration()["ceiling"] == 1200


def test_seal_freeze_and_zero_calibration_entry(tmp_path):
    job = prepare(tmp_path)
    for i in range(1, 4):
        at = AT + i + 1
        job.publish(
            observation(job, at, i + 1, i, "running"),
            at,
            proof=sign("verifier", {"binding": job.binding(), "unit": i}),
        )
    value = observation(job, AT + 5, 5, 3, "sealed")
    assert job.inspect(encode(value), AT + 5)[::2] == ("hold", "unconfirmed terminal")
    with pytest.raises(ValueError, match="terminal"):
        job.publish(value, AT + 5)
    terminal(job, value, AT + 5)
    assert job.terminal() == value
    next_job = JobState(tmp_path, ALIAS, "desi-calibration")
    next_job.register(release(next_job, predecessor=job), predecessor=job)
    first = observation(next_job, AT + 6)
    next_job.publish(first, AT + 6)
    assert first["planned"] == 11 and first["completed"] == first["elapsed"] == 0
    assert next_job.inspect(encode(first), AT + 6) == ("prepared", first, None)


@pytest.mark.parametrize(
    "field,bad",
    [
        ("elapsed", False),
        ("completed", -1),
        ("ceiling", 999),
        ("heartbeat", "2024-01-01T00:00:00Z"),
        ("host", "wrong-host"),
        ("phase", "future-reader"),
        ("planned", 11),
        ("verified", 1),
        ("elapsed", 0.0),
        ("run", "run-forbidden"),
        ("elapsed", 0),
        ("private", "unexpected"),
    ],
)
def test_invalid_cab_snapshot_keeps_last_time(tmp_path, field, bad):
    job = prepare(tmp_path)
    good = decode(job.destination.read_bytes(), AT + 2)
    assert job.inspect(encode({**good, field: bad}), AT + 2) == ("hold", good, "invalid observation")
    duplicate = job.destination.read_bytes().replace(b'"schema":1', b'"schema":1,"schema":1')
    assert job.inspect(duplicate, AT + 2) == ("hold", good, "invalid observation")


def test_lost_progress_simultaneous_and_atomic_replace(tmp_path):
    writer = prepare(tmp_path)
    good = writer.destination.read_bytes()
    next_value = observation(writer, AT + 2, 2, state="running")
    with writer_lock(writer.base):
        with pytest.raises(ValueError, match="competing writer"):
            writer.publish(next_value, AT + 2)
    with pytest.raises(Interrupted):
        writer.publish(next_value, AT + 2, fault=fail_at("before-publication"))
    assert writer.destination.read_bytes() == good
    fresh = JobState(tmp_path, ALIAS, "desi-preflight")
    fresh.publish(next_value, AT + 2)
    assert fresh.destination.read_bytes() == encode(next_value)
    (writer.base / "checkpoint-00000002.json").unlink()
    assert fresh.inspect(encode(next_value), AT + 2)[::2] == ("hold", "lost or contradictory durable evidence")


@pytest.mark.parametrize("gap,expected", [(1, 241), (240, 241), (241, 242)])
def test_interruption_charge_and_idempotent_replay(tmp_path, gap, expected):
    writer = prepare(tmp_path)
    old = writer.destination.read_bytes()
    order = recovery(writer, AT + 1 + gap)
    assert writer.recover(order, AT + 500) == (expected, 1)
    fresh = JobState(tmp_path, ALIAS, "desi-preflight")
    assert fresh.recover(order, AT + 600) == (expected, 1)
    assert old == fresh.destination.read_bytes()
    new = observation(fresh, AT + 600, expected + 1, state="running")
    fresh.publish(new, AT + 600)
    second = recovery(fresh, AT + 601, incident="d" * 64)
    assert fresh.recover(second, AT + 900) == (expected + 241, 1)
    with pytest.raises(ValueError, match="superseded"):
        fresh.recover(order, AT + 900)


def test_missing_bounds_exhaustion_and_accounting_crash(tmp_path):
    job = prepare(tmp_path, ceiling=300)
    with pytest.raises(ValueError, match="unbounded"):
        job.recover(recovery(job, None), AT + 300)
    with pytest.raises(ValueError, match="exceed"):
        job.recover(recovery(job, AT + 2, remaining=100), AT + 300)
    order = recovery(job, AT + 2)
    with pytest.raises(Interrupted):
        job.recover(order, AT + 300, fault=fail_at("after-directory-sync"))
    fresh = JobState(tmp_path, ALIAS, "desi-preflight")
    assert fresh.recover(order, AT + 300) == (241, 1)
    last, _head, events = fresh.checkpoint()
    assert last["elapsed"] == 1
    assert [e["charge"] for e in events if e["kind"] == "incident"] == [241]


ALIASES = tuple(sorted(set().union(*READ.values())))


def test_all_five_role_directions_and_private_proofs(tmp_path):
    vault = RoleVault(tmp_path)
    values = {alias: encode({"invented": alias}) for alias in ALIASES}
    job_root = tmp_path / "job"
    job_root.mkdir(mode=0o700)
    job = prepare(job_root)
    values["state"] = job.destination.read_bytes()
    values["seal"] = encode(sign("verifier", {"invented": "seal"}))
    for alias in ALIASES:
        for role in ROLES:
            if alias not in WRITE[role]:
                with pytest.raises(ValueError, match="role denied"):
                    vault.access(role, alias, AT, data=values[alias])
        if alias != "audit":
            owner = next(role for role in ROLES if alias in WRITE[role])
            vault.access(owner, alias, AT, data=values[alias])
    for alias in ALIASES:
        for role in ROLES:
            if alias in READ[role] and alias != "audit":
                assert vault.access(role, alias, AT) == values[alias]
            elif alias == "audit" and role == "verifier":
                # Absence of the service-owned object is distinct from denial.
                with pytest.raises(FileNotFoundError):
                    vault.access(role, alias, AT)
            else:
                with pytest.raises(ValueError, match="role denied"):
                    vault.access(role, alias, AT)
    with pytest.raises(ValueError, match="unsafe session"):
        vault.access("scorer", "blinded", AT, inherited=(19,))
    with pytest.raises(ValueError, match="unsafe session"):
        vault.access("selector", "labels", AT, privileged=True)
    with pytest.raises(ValueError, match="role denied"):
        vault.access("selector", "../fixture-sibling/labels", AT)
    with pytest.raises(ValueError, match="wrong owner"):
        checked_directory(vault.objects, uid=os.geteuid() + 1)
    with pytest.raises(ValueError, match="duplicate"):
        vault.access("scorer", "measurements", AT, data=b'{"x":0,"x":1}')
    with pytest.raises(ValueError, match="signature"):
        bad_signature = sign("verifier", {"invented": "bad"})
        bad_signature["mac"] = "0" * 64
        vault.access("verifier", "seal", AT, data=encode(bad_signature))
    vault.privileged_event("test-holder", "sudo", "unrelated", AT, "fixture-maintenance", "allowed")
    vault.privileged_event("test-rater", "read", "keys", AT, "fixture-probe", "denied")
    got_events, head = vault.trail.read()
    attest = [
        sign(role, {"non_access": True, "scope": "invented-seven-custody"}) for role in ("test-holder", "test-rater")
    ]
    restarted = RoleVault(tmp_path)
    assert restarted.reconcile(attest, got_events, head) == head
    with pytest.raises(ValueError, match="attestation"):
        restarted.reconcile(attest[:1], got_events, head)
    with pytest.raises(ValueError, match="coverage"):
        restarted.reconcile(attest, got_events[:-1], head)
    vault.privileged_event("test-rater", "read", "seal", AT, "fixture-probe", "allowed")
    compromised, latest_head = vault.trail.read()
    with pytest.raises(ValueError, match="privileged"):
        restarted.reconcile(attest, compromised, latest_head)


def test_link_shared_partial_and_duplicate_publication(tmp_path):
    vault = RoleVault(tmp_path)
    path = vault.objects / "blinded.json"
    vault.access("selector", "blinded", AT, data=b'{"x":1}')
    with pytest.raises(FileExistsError):
        vault.access("selector", "blinded", AT, data=b'{"x":2}')
    with pytest.raises(Interrupted):
        publish(path, b'{"x":2}', replace=True, fault=fail_at("before-file-sync"))
    assert read_bytes(path) == b'{"x":1}'
    os.link(path, vault.objects / "labels.json")
    with pytest.raises(ValueError, match="insecure"):
        vault.access("selector", "labels", AT)
    (vault.objects / "labels.json").unlink()
    (vault.objects / "labels.json").symlink_to(path)
    with pytest.raises(OSError):
        vault.access("selector", "labels", AT)
    vault.objects.chmod(0o770)
    with pytest.raises(ValueError, match="shared path"):
        vault.access("selector", "blinded", AT)


def claim_fixture(tmp_path):
    bindings = {field: digest(encode(["invented", field])) for field in BINDINGS}
    return ClaimStore(tmp_path, bindings), sign("release-controller", {"alias": ALIAS, **bindings})


def build_schedule(tape):
    rows = ["made-up-a", "made-up-b", "made-up-c"]
    return dict(
        (purpose, min(zip(tape.take(purpose, "small-population", rows, len(rows)), rows))[1]) for purpose in PURPOSES
    )


def replay_schedule(tape):
    rows = sorted({"made-up-c", "made-up-a", "made-up-b"})
    out = {}
    for purpose in reversed(PURPOSES):
        words = tape.take(purpose, "small-population", rows, len(rows))
        out[purpose] = rows[min(range(len(rows)), key=lambda i: (words[i], rows[i]))]
    return out


def test_claim_persist_readback_and_reconstruct(tmp_path):
    store, order = claim_fixture(tmp_path)
    store.register(ALIAS, order)
    with pytest.raises(ValueError, match="competing writer"):
        with writer_lock(tmp_path):
            ClaimStore(tmp_path, store.binding).register(ALIAS, order)
    store.persist_keys(ALIAS)
    with pytest.raises(ValueError, match="volatile"):
        store.recover_keys(ALIAS)
    fresh = ClaimStore(tmp_path, store.binding)
    with pytest.raises(ValueError, match="durable recovery"):
        fresh.commit(ALIAS)
    with pytest.raises(ValueError, match="second time"):
        fresh.persist_keys(ALIAS)
    fresh.recover_keys(ALIAS)
    commitment = fresh.commit(ALIAS)
    digest_one = fresh.run(ALIAS, build_schedule, replay_schedule)
    fresh = ClaimStore(tmp_path, store.binding)
    assert fresh.commit(ALIAS) == commitment
    assert fresh.run(ALIAS, build_schedule, replay_schedule) == digest_one
    with pytest.raises(ValueError, match="consumed"):
        fresh.register(OTHER, sign("release-controller", {"alias": OTHER, **store.binding}))

    def wrong_purpose(tape):
        tape.take("future-rating-order", "small-population", [], 0)

    with pytest.raises(ValueError, match="reserved purpose"):
        fresh.run(ALIAS, build_schedule, wrong_purpose)
    with pytest.raises(ValueError, match="divergent"):
        fresh.run(ALIAS, build_schedule, lambda tape: {**replay_schedule(tape), "audit": "wrong"})
    (tmp_path / "schedule.json").write_bytes(b"{}")
    with pytest.raises(ValueError, match="changed witnessed"):
        fresh.run(ALIAS, build_schedule, replay_schedule)


@pytest.mark.parametrize(
    "point",
    [
        "claim:before-file-sync",
        "claim:after-file-sync",
        "claim:before-publication",
        "claim:after-publication",
        "claim:before-directory-sync",
        "claim:after-directory-sync",
        "before-claim-witness",
        "after-claim-witness",
        "keys:before-file-sync",
        "keys:after-file-sync",
        "keys:before-publication",
        "keys:after-publication",
        "keys:before-directory-sync",
        "keys:after-directory-sync",
        "before-keys-witness",
    ],
)
def test_ambiguous_consumed_claim_never_commits(tmp_path, point):
    store, order = claim_fixture(tmp_path)
    with pytest.raises(Interrupted):
        if point.startswith("claim:") or point in {"before-claim-witness", "after-claim-witness"}:
            store.register(ALIAS, order, fault=fail_at(point))
        else:
            store.register(ALIAS, order)
            store.persist_keys(ALIAS, fault=fail_at(point))
    reboot = ClaimStore(tmp_path, store.binding)
    with pytest.raises(ValueError, match="witness|ambiguous"):
        reboot.recover_keys(ALIAS)
    assert not (tmp_path / "commitment.json").exists()


@pytest.mark.parametrize(
    "point",
    [
        "after-keys-witness",
        "before-recovery-readback",
        "after-recovery-readback",
        "before-recovered",
        "after-recovered",
        "before-recovered-witness",
        "after-recovered-witness",
        "before-commitment",
        "commitment:after-file-sync",
        "after-commitment",
        "before-commitment-witness",
        "after-commitment-witness",
        "before-schedule",
        "schedule:after-file-sync",
        "after-schedule",
        "before-schedule-witness",
        "after-schedule-witness",
    ],
)
def test_resume_durable_stages_without_redraw(tmp_path, point):
    store, order = claim_fixture(tmp_path)
    store.register(ALIAS, order)
    with pytest.raises(Interrupted):
        store.persist_keys(ALIAS, fault=fail_at(point))
        fresh = ClaimStore(tmp_path, store.binding)
        fresh.recover_keys(ALIAS, fault=fail_at(point))
        fresh.commit(ALIAS, fault=fail_at(point))
        fresh.run(ALIAS, build_schedule, replay_schedule, fault=fail_at(point))
    fresh = ClaimStore(tmp_path, store.binding)
    raw = (tmp_path / "custodian-keys" / "recovery.json").read_bytes()
    fresh.recover_keys(ALIAS)
    fresh.commit(ALIAS)
    first = fresh.run(ALIAS, build_schedule, replay_schedule)
    assert first == fresh.run(ALIAS, build_schedule, replay_schedule)
    assert (tmp_path / "custodian-keys" / "recovery.json").read_bytes() == raw
