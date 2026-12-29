#!/usr/bin/env python3
# Script Name  : test_reboot.py
# Description  : Fresh-process qualification for DESI custody and recovery
# Repository   : desi-qso-anomaly-detection
# Author       : Sol (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Run only after checkpointing the fixtures and expected outcomes.
"""Simulate worker death and verify restart from durable synthetic evidence."""

import multiprocessing
import os

from .claim import ClaimStore
from .state import JobState
from .test_protocol import (
    ALIAS,
    AT,
    build_schedule,
    claim_fixture,
    prepare,
    recovery,
    replay_schedule,
)

KEYS_EXIT = 73
WORKER_EXIT = 74
ACCOUNTING_EXIT = 75


def _crash_at(point, exit_code):
    def interrupt(step):
        if step == point:
            os._exit(exit_code)

    return interrupt


def _claim_and_die(root):
    store, order = claim_fixture(root)
    store.register(ALIAS, order)
    store.persist_keys(ALIAS, fault=_crash_at("after-keys-witness", KEYS_EXIT))


def _job_and_die(root):
    prepare(root)
    os._exit(WORKER_EXIT)


def _account_and_die(root, order):
    writer = JobState(root, ALIAS, "desi-preflight")
    writer.recover(order, AT + 300, fault=_crash_at("after-directory-sync", ACCOUNTING_EXIT))


def _child(target, expected_exit, *args):
    process = multiprocessing.get_context("spawn").Process(target=target, args=args)
    process.start()
    try:
        process.join(20)
        assert process.exitcode == expected_exit
    finally:
        if process.is_alive():
            process.terminate()
            process.join()
        process.close()


def test_keys_survive_abrupt_process_death(tmp_path):
    _child(_claim_and_die, KEYS_EXIT, tmp_path)
    store, _order = claim_fixture(tmp_path)
    path = tmp_path / "custodian-keys" / "recovery.json"
    original = path.read_bytes()
    assert not (tmp_path / "commitment.json").exists()
    store.recover_keys(ALIAS)
    committed = store.commit(ALIAS)
    selected = store.run(ALIAS, build_schedule, replay_schedule)
    reopened = ClaimStore(tmp_path, store.binding)
    assert reopened.commit(ALIAS) == committed
    assert reopened.run(ALIAS, build_schedule, replay_schedule) == selected
    assert path.read_bytes() == original


def test_two_abrupt_restarts_keep_one_charge_and_source_time(tmp_path):
    _child(_job_and_die, WORKER_EXIT, tmp_path)
    controller = JobState(tmp_path, ALIAS, "desi-preflight")
    original = controller.destination.read_bytes()
    order = recovery(controller, AT + 2)
    _child(_account_and_die, ACCOUNTING_EXIT, tmp_path, order)
    observer = JobState(tmp_path, ALIAS, "desi-preflight")
    assert observer.recover(order, AT + 300) == (241, 1)
    assert observer.destination.read_bytes() == original
    _last, _head, events = observer.checkpoint()
    assert [event["charge"] for event in events if event["kind"] == "incident"] == [241]
    assert observer.terminal() is None
