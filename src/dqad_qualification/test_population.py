#!/usr/bin/env python3
# Script Name  : test_population.py
# Description  : DESI QSO 07 hard stops and prespecified rank-only checks
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Run with the authorized offline qualification test suite.
"""Exercise arithmetic edges which cannot enter the synthetic study ledger."""

from hashlib import sha256

import numpy as np
import pandas as pd
import pytest

from dqad_audit import full_keys
from dqad_audit.vetting import insertion, paired
from dqad_audit.vetting.literal_audit import LiteralResort
from dqad_audit.vetting.preparation import trial_run

from . import case_oracles as oracle
from .case_population import (
    FAMILIES,
    FILES,
    KEY_FIELDS,
    N2_INDEX_DIGEST,
    N_INVALID_HOST,
    score,
    source,
)
from .population import compare_arrays, ranks


def rank_only(frame):
    return pd.DataFrame(frame, columns=["B", "V3", "sham_B", "sham_V3"])


def test_inadmissible_top_100_sham_arithmetic():
    # Deliberately inadmissible for selection. Top-100 sham arithmetic stays
    # covered independently of the production selection hold at rank 1,000.
    rows = rank_only([(101, 101, 100, 101), (100, 100, 101, 100), (101, 100, 101, 100)])
    assert trial_run.contrast(rows.B, rows.V3, rows.sham_B, rows.sham_V3, 100).tolist() == [-1, 1, 0]
    assert [oracle.contrast(row, 100) for row in rows.itertuples(index=False)] == [-1, 1, 0]
    rows.loc[0, "B"] = 0
    with pytest.raises(ValueError, match="rank zero"):
        trial_run.contrast(rows.B, rows.V3, rows.sham_B, rows.sham_V3, 100)


def test_rank_only_forced_digest_tie_resolves_by_uid(monkeypatch):
    # Inject the same digest for every UID inside this rank-only unit test.
    # Two exact count representations denote the same rational value.
    constant = sha256(b"manufactured equality")
    monkeypatch.setattr(insertion, "sha256", lambda _: constant)
    monkeypatch.setattr(full_keys, "digest", lambda _: constant.hexdigest())
    columns = ["row_uid", "target_id", *KEY_FIELDS]
    raw = pd.DataFrame([("z", 1, 0.25, 1.0, *([2, 4] * 5)), ("a", 2, 0.25, 1.0, *([1, 2] * 5))], columns=columns)
    order = full_keys.orders(raw)
    assert all(raw.row_uid.iloc[order[method]].tolist() == ["a", "z"] for method in order)
    data = []
    for uid, _, v0, z, *counts in raw.itertuples(index=False, name=None):
        v, b = full_keys.fraction_key(counts)
        data.append(dict(uid=uid, V0=v0, Z=z, V3=v, B=b))
    for method in order:
        fast = insertion.Replacement(data, method)
        independent = LiteralResort(fast)
        assert independent.rank(data[1]) == fast.rank(data[1]) == 1
        assert independent.rank(data[0]) == fast.rank(data[0]) == 2


def test_exact_file_interval_boundary_and_empty_cell():
    rows = []
    files = FILES[:2]
    for i, name in enumerate(FAMILIES):
        for level in range(3):
            for host, file in enumerate(files):
                ok = (i, level, host) != (0, 0, 1)
                rows.append(
                    dict(
                        family=name,
                        level=level,
                        host=host,
                        file=file,
                        primary=True,
                        reason="ok" if ok else "absent support",
                        B=100 if ok else 0,
                        V3=100 if ok else 0,
                        sham_B=1250,
                        sham_V3=1250,
                    )
                )
    frame = pd.DataFrame(rows)
    for n, result in ((1899, None), (1900, [0.0, 0.0])):
        draws = np.ones((2000, 2), dtype=int)
        draws[:n, 0] = 0
        result_at_cut = trial_run.bootstrap(frame, files, draws)
        for stats in result_at_cut.values():
            assert stats["valid"] == n and stats["invalid"] == 2000 - n
            assert stats["point"] == stats["all_attempts"] == 0.0 and stats["interval"] == result
    frame.loc[0, ["B", "V3", "reason"]] = [0, 0, "absent support"]
    for stats in trial_run.bootstrap(frame, files, draws).values():
        assert stats["point"] is None and stats["all_attempts"] == 0.0 and stats["valid"] == 0


def test_secondary_distinct_hosts_and_file_requirements_per_cell():
    rows = rank_only([(100, 101, 1200, 1200)] * 200).assign(
        host=np.arange(200),
        file=np.where(np.arange(200) < 199, "first", "second"),
        reason="ok",
        outside=True,
    )
    assert trial_run.secondary(rows, 100) == {"hosts": 200, "files": 2, "estimate": 1.0}
    for broken, hosts, files in (
        (pd.concat([rows.iloc[:199], rows.iloc[[0]]]), 199, 1),
        (rows.assign(file="first"), 200, 1),
        (rows.assign(outside=rows.host < 199), 199, 1),
    ):
        assert trial_run.secondary(broken, 100) == {"hosts": hosts, "files": files, "estimate": "insufficient support"}


def test_all_invalid_audit_keeps_shams_and_does_not_sort(monkeypatch):
    arrays = source()
    original, _, _ = score(arrays["n2_original"], np.zeros(len(arrays["n2_uid"]), int), arrays["n2_uid"], arrays)
    original = original.assign(target_id=np.arange(len(original)))
    orders = full_keys.orders(original)
    hosts = arrays["n2_host"][:2]
    modified, reasons, _ = score(
        arrays["n2_plant"][:2],
        arrays["n2_mask_index"][:2],
        arrays["n2_uid"][-N_INVALID_HOST:][hosts],
        arrays,
    )

    def prohibited(*args):
        raise AssertionError("attempted a literal sort of an invalid projection")

    monkeypatch.setattr(LiteralResort, "check", prohibited)
    shams, planted = ranks(original, modified, hosts, [True, True], reasons, orders, False)
    assert reasons.tolist() == ["absent support", "invalid projection"]
    assert shams.tolist() == [[1611] * 3, [1610] * 3]
    assert planted.tolist() == [[0] * 3, [0] * 3]
    frame = rank_only([(0, 0, 1611, 1611), (0, 0, 1610, 1610)]).assign(
        V0=[0, 0],
        sham_V0=[1611, 1610],
        fold=0,
        third=0,
        outside=True,
        family=FAMILIES[0],
        level=0,
        reason=reasons,
        host=hosts,
        s_tail=True,
    )
    (cell,) = paired.ledger(frame)["cells"]
    assert cell["valid"] == 0 and cell["attempted"] == 2 and cell["s_tail"] == 0
    assert cell["contrast_1435"] == cell["all_sensitivity_1435"] == 0
    frame.loc[0, "B"] = 1
    with pytest.raises(ValueError, match="rank and support disagree"):
        paired.ledger(frame)
    frame.loc[0, ["B", "reason"]] = [0, "ok"]
    with pytest.raises(ValueError, match="rank and support disagree"):
        paired.ledger(frame)


def test_audit_index_change_denied():
    arrays = source()
    audit = arrays["n2_audit_indices"]
    assert len(np.unique(audit)) == 2592
    assert sha256(audit.tobytes()).hexdigest() == N2_INDEX_DIGEST
    changed = audit.copy()
    changed[23] += 1
    with pytest.raises(ValueError, match="committed n2_audit_indices"):
        compare_arrays({"n2_audit_indices": changed}, {"n2_audit_indices": audit}, "committed")
