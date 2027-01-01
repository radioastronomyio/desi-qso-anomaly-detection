# Script Name  : test_recovery.py
# Description  : DESI QSO synthetic readiness
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT (integration) for radioastronomyio
# Created      : 2027-01-01
# Usage        : See the adjacent README.
"""Synthetic pytest for recovery.py and adapter.py (gate 8.3).

All fixtures are generated here: observations are 13-field synthetic JSON
objects, budgets use the fixed DESI numbers, grants are inert dicts checked by
local lambdas, and JobState/reader are in-memory doubles.  No host, service,
key material or real IO is involved beyond pytest's tmp_path.  Expected
results are written independently in each test, so any mutation of the modules
under test is caught by an explicit assertion.
"""

import json
import math

import pytest

try:
    from . import adapter, recovery
except ImportError:  # pragma: no cover - flat layout
    import adapter
    import recovery

REG = {
    "host": "ml01",
    "target": "desi-preflight",
    "run": "run-0123456789ab",
    "phase": "desi-preflight",
    "planned": 3,
    "ceiling": 3600,
}
NOW = 1_800_000_000


def base_obs() -> dict:
    return {
        "schema": 1,
        "host": "ml01",
        "run": "run-0123456789ab",
        "phase": "desi-preflight",
        "state": "running",
        "observed": "2027-01-01T00:00:00Z",
        "heartbeat": "2027-01-01T00:00:00Z",
        "planned": 3,
        "completed": 0,
        "produced": 0,
        "verified": 0,
        "elapsed": 0,
        "ceiling": 3600,
    }


def raw_of(obs: dict) -> bytes:
    return json.dumps(obs, separators=(",", ":")).encode("utf-8")


def validate(obs: dict):
    return recovery.validate_observation(obs, REG, NOW)


MALFORMED = [
    ({**base_obs(), "extra": 1}, "fields"),
    ({name: value for name, value in base_obs().items() if name != "elapsed"}, "fields"),
    ({**base_obs(), "schema": True}, "schema_not_1"),  # bool never equals schema int 1
    ({**base_obs(), "schema": 2}, "schema_not_1"),
    ({**base_obs(), "host": "ml02"}, "host_not_ml01"),
    ({**base_obs(), "run": "run-ABCDEF123456"}, "bad_run_alias"),
    ({**base_obs(), "run": "run-fedcba987654"}, "cross_run_or_phase_substitution"),
    ({**base_obs(), "phase": "desi-calibration"}, "cross_run_or_phase_substitution"),
    ({**base_obs(), "state": "sealed-ish"}, "bad_state"),
    ({**base_obs(), "heartbeat": "2027-01-02T00:00:00Z"}, "time_order_violation"),
    ({**base_obs(), "observed": "2020-01-01T00:00:00Z"}, "time_order_violation"),
    ({**base_obs(), "observed": "2027-01-01 00:00:00Z"}, "bad_timestamp"),
    ({**base_obs(), "planned": True}, "bad_counter:planned"),
    ({**base_obs(), "completed": 1.0}, "bad_counter:completed"),
    ({**base_obs(), "completed": float("nan")}, "bad_counter:completed"),
    ({**base_obs(), "elapsed": -1}, "bad_counter:elapsed"),
    ({**base_obs(), "verified": 2**53}, "bad_counter:verified"),
    ({**base_obs(), "planned": 4}, "unpinned_planned_or_ceiling"),
    ({**base_obs(), "completed": 4}, "completed_over_planned"),
    ({**base_obs(), "state": "prepared", "completed": 1}, "prepared_with_progress"),
    ({**base_obs(), "state": "sealed", "completed": 2}, "sealed_incomplete"),
    ({**base_obs(), "elapsed": 3601}, "ceiling_overrun_not_failed"),
]


@pytest.mark.parametrize("obs, code", MALFORMED)
def test_malformed_observations_refused(obs, code):
    with pytest.raises(ValueError, match=code):
        validate(obs)


def test_decode_strictness():
    assert recovery.decode_observation(raw_of(base_obs())) == base_obs()
    with pytest.raises(ValueError, match="duplicate_keys"):  # never last-wins
        recovery.decode_observation(b'{"schema": 1, "schema": 1}')
    with pytest.raises(ValueError, match="oversize_observation"):
        recovery.decode_observation(b"x" * 4097)
    with pytest.raises(ValueError, match="observation_not_object"):
        recovery.decode_observation(b"[1, 2]")


def test_valid_control_and_translation():
    observed = validate(base_obs())
    assert isinstance(observed, recovery.ValidatedObservation)
    assert validate({**base_obs(), "state": "failed", "elapsed": 3601})["elapsed"] == 3601
    translated = recovery.translate(observed, REG)
    assert (translated["planned"], translated["ceiling"], translated["phase"]) == (3, 3600, "delta")
    assert translated["produced"] == 0 and translated["verified"] == 0  # zero throughout
    assert translated["observed"] == base_obs()["observed"] and translated["completed"] == 0
    cal_reg = {
        "host": "ml01",
        "target": "desi-calibration",
        "run": "run-fedcba987654",
        "phase": "desi-calibration",
        "planned": 11,
        "ceiling": 14400,
    }
    cal_obs = {
        **base_obs(),
        "run": cal_reg["run"],
        "phase": cal_reg["phase"],
        "planned": 11,
        "ceiling": 14400,
        "completed": 5,
        "elapsed": 7200,
    }
    cal_translated = recovery.translate(recovery.validate_observation(cal_obs, cal_reg, NOW), cal_reg)
    assert (cal_translated["planned"], cal_translated["ceiling"], cal_translated["phase"]) == (11, 14400, "epsilon")
    assert cal_translated["completed"] == 5 and cal_translated["elapsed"] == 7200  # preserved
    with pytest.raises(ValueError, match="translate_requires_validated_observation"):
        recovery.translate(base_obs(), REG)  # plain dict refused
    with pytest.raises(ValueError, match="unapproved_target"):
        recovery.translate(observed, dict(REG, target="wrong"))


PREFLIGHT_EDGES = [
    ((3350, 241, 8), False),
    ((3350, 240, 8), True),
    ((3351, 240, 8), False),
    ((3360, 240, 8), False),
    ((3359, 240, 8), False),
    ((3358, 240, 1), True),
    ((3359, 240, 1), False),
    ((3290, 300, 8), True),
    ((3290, 301, 8), False),
]
CALIBRATION_EDGES = [
    ((14150, 241, 8), False),
    ((14160, 240, 8), False),
    ((14159, 240, 8), False),
    ((14150, 240, 8), True),
    ((14151, 240, 8), False),
    ((14158, 240, 1), True),
    ((14159, 240, 1), False),
    ((14090, 300, 8), True),
    ((14090, 301, 8), False),
]


@pytest.mark.parametrize("ceiling, edges", ((3600, PREFLIGHT_EDGES), (14400, CALIBRATION_EDGES)))
def test_budget_edges_both_phases(ceiling, edges):
    for (last, gap, remaining), expected in edges:
        assert recovery.budget_allows(last, gap, remaining, ceiling) is expected
        plan = recovery.recovery_decision(last, gap, remaining, ceiling)
        assert plan["charge"] == last + max(240, gap)  # C = L + max(240, G)
        assert plan["reserve"] == math.ceil(5 * remaining / 4)
        if expected:
            assert plan["left"] == 0  # independent expectation: allowed rows fit exactly


def test_restart_and_claim_ownership(tmp_path):
    """A refusal spends an attempt even if zero additional seconds were charged."""
    file = tmp_path / "claims.json"
    alias = REG["run"]
    grant = dict(alias=alias, incident="attempt", id="g1", not_after=NOW + 60)
    first = recovery.RecoveryLedger(file, create=True)
    reply = first.decide(alias, "attempt", 3351, 240, 8, 3600, NOW, grant, grant.__eq__)
    assert reply["reason"] == "budget_exceeded"
    assert first.charge(alias) == 0
    fresh = "run-fedcba987654"
    signed = dict(grant, alias=fresh, incident="retry", id="g2")
    for bad in (None, grant, dict(signed, id="bad"), dict(signed, not_after=NOW - 1), dict(signed, alias=alias)):
        again = recovery.RecoveryLedger(file)
        result = again.decide(fresh, "retry", 3350, 240, 8, 3600, NOW, bad, signed.__eq__)
        assert not result["allowed"] and not again.charge(fresh)
    for _ in range(2):
        again = recovery.RecoveryLedger(file)
        assert again.decide(fresh, "retry", 3350, 240, 8, 3600, NOW, signed, signed.__eq__)["allowed"]
        assert again.charge(fresh) == 3590
        assert again.state["refusals"] == [reply]
    with pytest.raises(ValueError, match="conflicting"):
        again.decide(fresh, "retry", 3300, 240, 8, 3600, NOW, signed, signed.__eq__)
    for used in (alias, fresh):
        extra = dict(alias=used, incident=used, id="extra", not_after=NOW + 60)
        assert again.decide(used, used, 1, 1, 8, 3600, NOW, extra, extra.__eq__)["reason"] == "no_claim"


def test_proof_before_translation():
    """A double can test call ordering. Only a paired replay proves integration."""
    from dataclasses import replace

    reg = adapter.Registration()
    native = adapter.make_observation_bytes(reg)

    class DoubleJobState:
        destination = "one"

        def registration(self):
            return dict(REG, claim="claim", predecessor=None)

        def binding(self):
            return "bound"

        def inspect(self, raw, now):
            assert raw == native
            return None, base_obs(), None

    job = DoubleJobState()
    proof = adapter.Witness(reg, "bound", "claim", "one", None, lambda *_: True, lambda *_: native)
    paired = adapter.Gate83Adapter(lambda: job, lambda *args, **kwargs: args)
    registration, raw = paired.check(job, proof, NOW)
    assert registration["phase"] == "delta"
    assert json.loads(raw) == dict(base_obs(), host="unit", phase="delta")
    for change in (
        dict(binding="bad"),
        dict(commitment=None),
        dict(destination="two"),
        dict(check=None),
        dict(check=lambda *_: False),
        dict(registered=replace(reg, ceiling=5000)),
    ):
        with pytest.raises(ValueError):
            paired.check(job, replace(proof, **change), NOW)
    with pytest.raises(ValueError):
        paired.assess(job, proof, None, NOW, str, receipts=("bad",))


@pytest.mark.parametrize("field,value", [("produced", 1), ("verified", 1), ("run", "run-000000000000")])
def test_mutated_after_validation(field, value):
    original = validate(base_obs())
    original[field] = value
    with pytest.raises(ValueError):
        recovery.translate(original, REG)
