# Script Name  : recovery.py
# Description  : DESI QSO synthetic readiness
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT (integration) for radioastronomyio
# Created      : 2027-01-01
# Usage        : See the adjacent README.
"""Independent observation decode/validate, DESI translation and recovery
decisions for readiness gate 8.3.

Split deliberately from the reader adapter and its tests: this module owns
pure validation, pure budget decisions and a restart-persistent ledger.  It
never verifies signatures itself. grant checks go through a callback the
coordinator supplies, and no keys or crypto live here.

Invariants:
* observations decode independently (strict UTF-8, <=4096 bytes, duplicate
  keys refused) and pass the 13-field native check before anything consumes
  them; translation accepts only the validated marker type;
* translation maps onto the two approved DESI shapes only; unit count, delta
  name and ceiling come from the approved map, never from the observation, so
  a generic reader decision cannot bypass the stricter DESI check;
* budget is pure: C = L + max(240, G) and C + ceil(5R/4) <= ceiling;
* a passing time check alone supplies no release or authority: the ledger also
  requires an unconsumed claim and, after a time refusal, a new signed grant
  bound to the alias and independently verified by the callback;
* charges, refusals, grants and burned claims persist across restart; replay
  of an identical incident returns the stored decision and never charges
  twice; prior charges and refused records are preserved, never overwritten.
"""

import fcntl
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

FIELDS = frozenset(
    {
        "schema",
        "host",
        "run",
        "phase",
        "state",
        "observed",
        "heartbeat",
        "planned",
        "completed",
        "produced",
        "verified",
        "elapsed",
        "ceiling",
    }
)
STATES: tuple[str, ...] = ("prepared", "running", "failed", "sealed")
MAX_OBSERVATION_BYTES = 4096
INT_LIMIT = 2**53 - 1
RUN_PATTERN = re.compile(r"run-[0-9a-f]{12}\Z")
UTC_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\Z")
DESI_SHAPES = {
    "desi-preflight": {"unit": "unit", "delta": "delta", "units": 3, "ceiling": 3600},
    "desi-calibration": {"unit": "unit", "delta": "epsilon", "units": 11, "ceiling": 14400},
}


class ValidatedObservation(dict):
    """Marker type produced only by validate_observation; translation input."""


def decode_observation(raw: bytes) -> dict[str, Any]:
    """Strict UTF-8 JSON decode; oversize records and duplicate keys refused."""
    if len(raw) > MAX_OBSERVATION_BYTES:
        raise ValueError(f"oversize_observation: {len(raw)} > {MAX_OBSERVATION_BYTES} bytes")

    def pairs_hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        names = [name for name, _ in pairs]
        if len(set(names)) != len(names):
            raise ValueError("duplicate_keys")
        return dict(pairs)

    observation = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs_hook)
    if not isinstance(observation, dict):
        raise ValueError("observation_not_object")
    return observation


def _utc_seconds(value: Any) -> int:
    if not isinstance(value, str) or not UTC_PATTERN.match(value):
        raise ValueError(f"bad_timestamp: {value!r}")
    moment = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return int(moment.timestamp())


def validate_observation(
    observation: dict[str, Any], registration: Mapping[str, Any], now: int
) -> ValidatedObservation:
    """Native 13-field check; check time bounds both observation times."""
    if type(now) is not int or not isinstance(observation, dict):
        raise ValueError("invalid clock or observation")
    if set(observation) != FIELDS:
        raise ValueError(f"fields: expected exactly 13, divergent={sorted(set(observation) ^ FIELDS)}")
    if type(observation["schema"]) is not int or observation["schema"] != 1:
        raise ValueError("schema_not_1")
    if observation["host"] != "ml01":
        raise ValueError(f"host_not_ml01: {observation['host']!r}")
    if type(observation["run"]) is not str or not RUN_PATTERN.fullmatch(observation["run"]):
        raise ValueError("bad_run_alias")
    if observation["run"] != registration["run"] or observation["phase"] != registration["phase"]:
        raise ValueError("cross_run_or_phase_substitution")
    if observation["state"] not in STATES:
        raise ValueError(f"bad_state: {observation['state']!r}")
    observed, heartbeat = _utc_seconds(observation["observed"]), _utc_seconds(observation["heartbeat"])
    if heartbeat > observed or observed > now:
        raise ValueError("time_order_violation")  # heartbeat <= observed <= check time
    for name in ("planned", "completed", "produced", "verified", "elapsed", "ceiling"):
        value = observation[name]
        # type() is int: booleans and floats (incl. nonfinite) are refused
        # before any comparison can launder them into a counter.
        if type(value) is not int or not 0 <= value <= INT_LIMIT:
            raise ValueError(f"bad_counter:{name}")
    if observation["planned"] != registration["planned"] or observation["ceiling"] != registration["ceiling"]:
        raise ValueError("unpinned_planned_or_ceiling")
    if observation["planned"] <= 0 or observation["ceiling"] <= 0:
        raise ValueError("nonpositive_planned_or_ceiling")
    if observation["completed"] > observation["planned"]:
        raise ValueError("completed_over_planned")
    if observation["state"] == "prepared" and observation["completed"] != 0:
        raise ValueError("prepared_with_progress")
    if observation["state"] == "sealed" and observation["completed"] != observation["planned"]:
        raise ValueError("sealed_incomplete")
    if observation["elapsed"] > observation["ceiling"] and observation["state"] != "failed":
        raise ValueError("ceiling_overrun_not_failed")  # only a failed observation may exceed the ceiling
    phase = registration["phase"]
    shape = DESI_SHAPES.get(phase)
    if shape is None or registration.get("target") != phase or registration.get("host") != "ml01":
        raise ValueError("unapproved_target")
    if (
        type(registration["planned"]) is not int
        or type(registration["ceiling"]) is not int
        or observation["planned"] != shape["units"]
        or observation["ceiling"] != shape["ceiling"]
    ):
        raise ValueError("registration drift")
    if observation["produced"] or observation["verified"]:
        raise ValueError("not a counts-only fixture")
    return ValidatedObservation(observation)


def translate(observation: ValidatedObservation, registration: Mapping[str, Any]) -> dict[str, Any]:
    """Map a validated observation onto the approved DESI target shape only.

    A plain dict (i.e. anything not produced by validate_observation) is
    refused here, so unvalidated data can never be translated; unit count,
    delta and ceiling come from the approved map, not from the observation.
    """
    if not isinstance(observation, ValidatedObservation):
        raise ValueError("translate_requires_validated_observation")
    # Revalidate so a mutable dict subclass cannot smuggle a changed field.
    validate_observation(observation, registration, _utc_seconds(observation["observed"]))
    shape = DESI_SHAPES[registration["phase"]]
    return dict(observation, host=shape["unit"], phase=shape["delta"])


def recovery_charge(last_elapsed: int, gap_seconds: int) -> int:
    """C = L + max(240, G): confirmed work plus the verified stop upper bound."""
    if any(type(t) is not int or not 0 <= t <= INT_LIMIT for t in (last_elapsed, gap_seconds)):
        raise ValueError("unknown time")
    return last_elapsed + max(240, gap_seconds)


def budget_allows(last_elapsed: int, gap_seconds: int, remaining: int, ceiling: int) -> bool:
    """C + ceil(5R/4) <= ceiling; the reserve covers verification and seal."""
    return recovery_decision(last_elapsed, gap_seconds, remaining, ceiling)["allowed"]


def recovery_decision(last_elapsed: int, gap_seconds: int, remaining: int, ceiling: int) -> dict[str, Any]:
    if any(type(t) is not int or not 0 < t <= INT_LIMIT for t in (remaining, ceiling)):
        raise ValueError("unknown remaining work or budget")
    charge, reserve = recovery_charge(last_elapsed, gap_seconds), (5 * remaining + 3) // 4
    return {
        "charge": charge,
        "reserve": reserve,
        "allowed": charge + reserve <= ceiling,
        "left": ceiling - charge - reserve,
    }


class RecoveryLedger:
    """Restart-persistent decisions: charges, refusals, grants, claim burn.

    Signature verification is always delegated to the supplied callback; the
    ledger stores grant references, never validates cryptography, and never
    treats a passing time check or a preserved alias as authority.
    """

    def __init__(self, path: str, *, create=False):
        self._path = Path(path)
        if self._path.is_symlink():
            raise ValueError("linked ledger")
        if create:
            self.state = {"charges": {}, "decisions": {}, "refusals": [], "claims": {}, "grants": {}}
            with self._path.open("x") as stream:
                json.dump(self.state, stream)
                stream.flush()
                os.fsync(stream.fileno())
        self.state = json.loads(self._path.read_bytes())

    def charge(self, alias):
        return self.state["charges"].get(alias, 0)

    def _record(self, apply):
        # Lock a stable sidecar. Replacing the ledger changes its inode so
        # a lock on the ledger itself would let a second writer slip through.
        with self._path.with_suffix(".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.state = json.loads(self._path.read_bytes())
            decision = apply()
            with tempfile.NamedTemporaryFile(dir=self._path.parent, delete=False) as f:
                f.write(json.dumps(self.state, sort_keys=True).encode())
                f.flush()
                os.fsync(f.fileno())
            os.replace(f.name, self._path)
            fd = os.open(self._path.parent, os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
            return decision

    def decide(self, alias, incident, last_elapsed, gap_seconds, remaining, ceiling, now, grant=None, verify=None):
        """A fixture offer only. The original writer and reader must also agree.

        A verified grant represents an already authorized, single-use claim.
        Refusal consumes the alias too. A retry needs a new attempt, a new
        alias and a new proof linked to the original evidence by the verifier.
        """
        if not RUN_PATTERN.fullmatch(alias) or not incident or type(now) is not int:
            raise ValueError("invalid incident")
        plan = recovery_decision(last_elapsed, gap_seconds, remaining, ceiling)
        inputs = [alias, last_elapsed, gap_seconds, remaining, ceiling]

        def apply():
            stored = self.state["decisions"].get(incident)
            if stored is not None:
                if stored["inputs"] != inputs:
                    raise ValueError("conflicting replay")
                return dict(stored)
            result = dict(
                alias=alias, incident=incident, inputs=inputs, at=now, charge=plan["charge"], allowed=False, reason=None
            )
            # A valid signature without its attempt binding cannot free a
            # held claim. Only the independent verifier can certify the grant.
            if alias in self.state["claims"]:
                result["reason"] = "no_claim"
            elif not self._valid(grant, verify, alias, incident, now):
                result["reason"] = "held_without_verified_grant"
                return result
            else:
                self.state["claims"][alias] = 0
                self.state["grants"][alias] = grant["id"]
                result["proof"] = grant["id"]
                if plan["allowed"]:
                    result["allowed"] = True
                    self.state["charges"][alias] = plan["charge"]
                else:
                    result["reason"] = "budget_exceeded"
            if not result["allowed"]:
                self.state["refusals"].append(result)
            self.state["decisions"][incident] = result
            return dict(result)

        return self._record(apply)

    def _valid(self, grant, verify, alias, incident, now):
        if not isinstance(grant, Mapping) or grant.get("alias") != alias or grant.get("incident") != incident:
            return False
        if type(grant.get("not_after")) is not int or grant["not_after"] < now:
            return False
        if type(grant.get("id")) is not str or not grant["id"] or grant["id"] in self.state["grants"].values():
            return False
        try:
            return callable(verify) and verify(grant) is True
        except Exception:
            return False
