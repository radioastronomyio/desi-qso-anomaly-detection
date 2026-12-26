#!/usr/bin/env python3
# Script Name  : test_toy_corpus.py
# Description  : Positive and corrupted DESI 05 in-memory population fixtures
# Repository   : desi-qso-anomaly-detection
# Author       : GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : python -B -m pytest -p no:cacheprovider src/dqad_audit/vetting/test_toy_corpus.py
"""Synthetic inputs only. No calls to a study loader."""

from dataclasses import replace
from fractions import Fraction

import numpy as np
import pytest

from dqad_audit.full_keys import fraction_key
from dqad_audit.full_manifest import admit
from dqad_audit.vetting import toy_corpus as toy


@pytest.fixture(scope="module")
def corpus():
    return toy.build_corpus()


def test_complete_replay_and_binding(corpus):
    audit = toy.validate_corpus(corpus)
    assert audit["discovery"] == 143548
    assert audit["union1000"] == 1846
    assert audit["candidate_calibrations"] == 131
    assert audit["candidates"] == 197
    assert audit["distinct_host_files"] < 5760
    assert len(audit["shard_digests"]) == len(set(audit["shard_digests"])) == 72
    assert all(r["min_references"] >= 1000 and r["min_development"] >= 1000 for r in audit["rotations"])
    assert toy.validate_corpus(toy.build_corpus()) == audit


def test_frozen_bins_and_disjoint_files(corpus):
    d = corpus.discovery
    for r in corpus.rotations:
        cal = r.calibration.sort_values(["snr", "row_uid"])
        np.testing.assert_array_equal(cal.snr_bin, 12 * np.arange(len(cal)) // len(cal))
        assert set(cal.index).isdisjoint(r.evaluation)
        assert set(d.tile_id.iloc[r.development]).isdisjoint(d.tile_id.iloc[r.validation])
        assert set(corpus.candidates).isdisjoint(r.development)
        assert set(corpus.reader).isdisjoint(r.validation)
        assert set(corpus.controls).isdisjoint(r.development)
        assert set(corpus.hosts).isdisjoint(r.development)
    for group in (corpus.reader, corpus.validation):
        np.testing.assert_array_equal(np.bincount(d.group.values[group]), [1000] * 3)


def test_deny_each_identity_and_mixed_page(corpus):
    assert toy.check_mixed_page(corpus)["selected_per_mode"] == 1
    for key in ("row_uid", "target_id"):
        rows = corpus.eligible.iloc[:1].copy()
        rows.loc[0, key] = corpus.denied[key].iloc[0]
        with pytest.raises(ValueError, match="denied identity"):
            admit(rows, corpus.manifest, corpus.denied)
    bad = corpus.manifest.copy()
    bad.loc[0, "array_length"] += 1
    with pytest.raises(ValueError, match="identity mismatch"):
        admit(corpus.eligible, bad, corpus.denied)


@pytest.mark.parametrize("swap", ["hosts", "reader"])
def test_overlapping_pools_abort(corpus, swap):
    x = getattr(corpus, swap).copy()
    x[0] = corpus.validation[0]
    with pytest.raises(ValueError, match="overlap"):
        toy.validate_corpus(replace(corpus, **{swap: x}))


@pytest.mark.parametrize(
    "case, reason",
    [
        ("fold", "rotation"),
        ("index", "shifted"),
        ("uid", "identity"),
        ("different_model", "calibration scores"),
        ("validation", "validation rotation"),
        ("leaked_host", "development leakage"),
    ],
)
def test_detect_corrupted_bindings(corpus, case, reason):
    r = corpus.rotations[0]
    cal = r.calibration.copy()
    # Equal numeric values cannot excuse an identity collision or an index reset.
    if case == "fold":
        r = corpus.rotations[1]
    elif case == "index":
        r = replace(r, calibration=cal.reset_index(drop=True))
    elif case == "uid":
        cal.iloc[0, cal.columns.get_loc("row_uid")] = cal.row_uid.iloc[1]
        r = replace(r, calibration=cal)
    elif case == "different_model":
        cal["V0"] = corpus.rotations[1].calibration.V0.to_numpy()
        r = replace(r, calibration=cal)
    elif case == "validation":
        r = replace(r, validation=corpus.rotations[1].validation)
    elif case == "leaked_host":
        r = replace(r, development=np.r_[r.development, corpus.hosts[0]])
    dev = np.concatenate([fold.development for fold in corpus.rotations])
    with pytest.raises(ValueError, match=reason):
        toy._validate_rotation(corpus, 0, r, dev)


def _sham(uid, high=False):
    pairs = [16000 if high else 8000, 16000] * 5
    v, b = fraction_key(pairs)
    return dict(
        uid=uid,
        V0=4.0 if high else 0.5,
        Z=20.0 if high else 0.0,
        V3=v,
        B=b,
        **dict(zip(toy.CDF_FIELDS, pairs, strict=True)),
    )


def test_realistic_rebinding_and_balanced_cuts(corpus):
    # Deliberately scramble the inputs, keeping scores tied to test digest order.
    shams = [_sham(corpus.rows[i]["uid"]) for i in reversed(corpus.hosts)]
    key = corpus.hosts[0]
    shams[-1]["V0"] = 0.55
    changed = toy.rebind(corpus, shams)
    assert changed.rows[key]["V0"] == 0.55 and changed.rows[corpus.hosts[-1]]["V0"] == 0.5
    assert not changed.discovery.iloc[corpus.hosts].V0.equals(corpus.discovery.iloc[corpus.hosts].V0)
    assert toy.validate_corpus(changed)["hosts"] == 5760
    results = toy.check_boundaries(changed)
    for method in ("V0", "V3", "B"):
        assert results[method]["shams"] == 5760
        for k in (100, 1435):
            trial = results[method]["cuts"][str(k)]
            assert (trial["at"], trial["after"]) == (k, k + 1)
            assert trial["up"] <= k < trial["down"]
    with pytest.raises(ValueError, match="identity"):
        toy.rebind(corpus, [shams[1], *shams[1:]])
    with pytest.raises(ValueError, match="fraction"):
        toy.rebind(corpus, [dict(shams[0], B=Fraction(1)), *shams[1:]])
    with pytest.raises(ValueError, match="top 1000"):
        toy.rebind(corpus, [_sham(shams[0]["uid"], high=True), *shams[1:]])


def test_neutral_missing_feature_and_exact_key(corpus):
    last = corpus.discovery.iloc[-1]
    assert np.isnan(last["T"])
    assert last.uT * 2 == last.nT
    assert fraction_key([last[name] for name in toy.CDF_FIELDS]) == (corpus.rows[-1]["V3"], corpus.rows[-1]["B"])


def test_mixed_page_rejects_wrong_offset(corpus, monkeypatch):
    from dqad_audit import full_cache

    original = full_cache.selected

    def shifted(table, offsets, mode):
        return original(table, [offsets[0] + 1], mode)

    monkeypatch.setattr(full_cache, "selected", shifted)
    with pytest.raises(ValueError, match="denied offset"):
        toy.check_mixed_page(corpus)


def test_original_bin_clamps_and_uses_uid_tie_break(corpus):
    cal = corpus.rotations[0].calibration.sort_values(["snr", "row_uid"])
    rows = cal.iloc[[0, 2000, 2000, -1]].copy()
    rows["snr"] = [-10.0, cal.snr.iloc[2000], cal.snr.iloc[2000], 1e6]
    rows["row_uid"] = ["toy-low", "a", "z", "toy-high"]
    np.testing.assert_array_equal(toy._own_bins(cal, rows), [0, 0, 1, 11])


def test_rejects_numeric_corruption(corpus):
    frame = corpus.discovery.copy()
    frame.loc[0, "B"] += 0.01
    with pytest.raises(ValueError, match="displayed rank value"):
        toy._validate_keys(replace(corpus, discovery=frame))
