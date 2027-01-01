# Script Name  : adapter.py
# Description  : DESI QSO synthetic readiness
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT (integration) for radioastronomyio
# Created      : 2027-01-01
# Usage        : See the adjacent README.
"""Bridge disposable DESI jobs to a separately supplied local CAB reader.

The independent verifier supplies identity, release and checkpoint evidence.
No live service, study key, or installation is reachable through this module.
"""

import json
from dataclasses import asdict, dataclass
from typing import Any, Callable

try:
    from . import recovery
except ImportError:  # pragma: no cover - flat layout
    import recovery

BASE_TS = "2027-01-01T00:00:00Z"  # synthetic anchor, never a real host clock
Clock = Callable[[], int]


@dataclass(frozen=True)
class Registration:
    run: str = "run-0123456789ab"
    phase: str = "desi-preflight"
    planned: int = 3
    ceiling: int = 3600
    predecessor: str | None = None
    target: str = "desi-preflight"

    host: str = "ml01"

    def as_map(self) -> dict[str, Any]:
        return asdict(self)


def make_observation_bytes(
    registration: Registration,
    *,
    state: str = "running",
    completed: int = 0,
    elapsed: int = 0,
    observed: str = BASE_TS,
    heartbeat: str = BASE_TS,
) -> bytes:
    payload = {
        "schema": 1,
        "host": "ml01",
        "run": registration.run,
        "phase": registration.phase,
        "state": state,
        "observed": observed,
        "heartbeat": heartbeat,
        "planned": registration.planned,
        "completed": completed,
        "produced": 0,
        "verified": 0,
        "elapsed": elapsed,
        "ceiling": registration.ceiling,
    }
    text = json.dumps(payload, separators=(",", ":"))
    if len(text.encode("utf-8")) > recovery.MAX_OBSERVATION_BYTES:
        raise ValueError("oversize_observation")  # the builder refuses its own overflow
    return text.encode("utf-8")


@dataclass(frozen=True)
class Witness:
    """Only the custodian can supply the verified registration and public path."""

    registered: Registration
    binding: str
    commitment: str | None
    destination: str
    anchor: str | None
    check: Callable
    read: Callable


class Gate83Adapter:
    """Use real snapshots and a real reader for integration, doubles for unit tests.

    The return value is evidence from a single replay. A caller may never
    promote an exercise to installed status by passing a boolean flag.
    """

    def __init__(self, jobstate_factory, reader_assess):
        self.reopen = jobstate_factory
        self.reader_assess = reader_assess

    def check(self, job, proof: Witness, now: int):
        """Verify the source bytes before translating even one public field."""
        reg = proof.registered
        if str(job.destination) != proof.destination or job.binding() != proof.binding:
            raise ValueError("wrong writer destination or binding")
        signed = job.registration()
        if signed["claim"] != proof.commitment or signed["predecessor"] != reg.predecessor:
            raise ValueError("different scientific claim or predecessor")
        if (signed["run"], signed["phase"], signed["ceiling"]) != (reg.run, reg.phase, reg.ceiling):
            raise ValueError("changed registration")
        if reg.phase == "desi-calibration" and (not reg.predecessor or not proof.commitment):
            raise ValueError("missing preflight or claim")
        if not callable(proof.check) or proof.check(job, proof) is not True:
            raise ValueError("unverified private proof")
        raw = proof.read(job.destination, 4096)
        validated = recovery.validate_observation(recovery.decode_observation(raw), reg.as_map(), now)
        state, last, issue = job.inspect(raw, now)
        if last != validated or issue not in (None, "heartbeat expired", "ceiling reached"):
            raise ValueError("unwitnessed state")
        translated = recovery.translate(validated, reg.as_map())
        cab = {k: translated[k] for k in ("host", "run", "phase", "planned", "ceiling")}
        cab.update(binding=proof.binding, prior_ok=True, commitment=proof.commitment)
        return cab, json.dumps(translated, sort_keys=True, separators=(",", ":")).encode()

    def assess(self, job, proof, folder, now, stamp, *, request=None, receipts=(), validate=None):
        """Preserve the original times even if the coordinator missed a heartbeat."""
        registration, raw = self.check(job, proof, now)
        if (receipts or request is not None) and (
            not callable(validate) or validate(job, request, receipts) is not True
        ):
            raise ValueError("unverified request or receipt")
        return self.reader_assess(
            folder, proof.anchor, registration, raw, stamp(now), receipts=receipts, request=request
        )

    def recover(self, job, order, now, gap, remaining, reader, expected):
        """Keep three decisions separate. A generic resume alone is insufficient."""
        before = job.checkpoint()
        source = before[0]
        plan = recovery.recovery_decision(source["elapsed"], gap, remaining, source["ceiling"])
        shape = recovery.DESI_SHAPES[source["phase"]]
        expected_target = dict(
            run=source["run"],
            phase=shape["delta"],
            completed=source["completed"],
            next_unit=source["completed"] + 1,
            elapsed=source["elapsed"],
            budget=remaining,
        )
        if reader.get("decision") != "same-alias" or reader.get("target") != expected_target:
            raise ValueError("missing reader proof")
        # Only the signed writer order can change a checkpoint. Compute the
        # independent estimate even on refusal, then check the durable result.
        try:
            actual = job.recover(order, now)
        except ValueError as exc:
            if "recovery would exceed ceiling" not in str(exc):
                raise
            actual = None
        after = job.checkpoint()
        reopened = self.reopen()
        allowed = actual is not None
        if allowed is not expected or plan["allowed"] is not expected:
            raise ValueError("oracle and writer disagree")
        if after != reopened.checkpoint() or job.binding() != reopened.binding():
            raise ValueError("restart mismatch")
        if allowed:
            if (
                actual != (plan["charge"], source["completed"] + 1)
                or reopened.recover(order, now + 1) != actual
                or reopened.checkpoint() != after
            ):
                raise ValueError("wrong or repeated charge")
        elif before != after:
            raise ValueError("refusal changed checkpoint")
        return {
            "writer": allowed,
            "reader": reader["decision"],
            "charge": actual[0] if allowed else None,
            "proof": job.binding(),
            "proposed_charge": plan["charge"],
            "reader_would_resume": not allowed,
            "admission": allowed,
            "target": dict(expected_target, elapsed=plan["charge"], budget=plan["reserve"]) if allowed else None,
        }
