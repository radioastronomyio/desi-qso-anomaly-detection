#!/usr/bin/env python3
# Script Name  : verify.py
# Description  : Read the committed summaries or the four synthetic roots and the matched-copy witness
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : python -I -B verify.py [synthetic-evidence-parent]
"""Verify a copy of the 07 delivery without creating a new trial."""

import hashlib
import json
import sys
from pathlib import Path

DOC = Path(__file__).resolve().parent
REPO = DOC.parents[2]
PKG = REPO / "src/dqad_qualification"


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def report():
    summary = read(DOC / "evidence.json")
    check(sha(PKG / "sources.json") == summary["sources"], "unreviewed inventory")
    pins = read(PKG / "sources.json")
    for name, pin in pins.items():
        check(sha(PKG / name) == pin, name)
    check(sha(REPO / "scripts/08_qualify.py") == (PKG / "wrapper.sha256").read_text().strip(), "wrapper")
    ref = read(PKG / "reference.json")
    check(len(summary["reference"]) == 4, "two pairs required")
    for i in (1, 2):
        for label, suite in [("legacy", "06"), ("population", "07")]:
            item = summary["reference"][f"{label}-{i}"]
            check(item["science"] == ref[suite]["science"], "wrong reference")
            a, b = item["measurements"]
            check(
                a["mode"] == "create" and b["mode"] == "verify" and a["sha256"] == b["sha256"] == item["science"],
                "readback",
            )
    d = summary["legacy_differences"]
    check(sum(d["counts"].values()) == 111271 and len(d["derived_hash_paths"]) == 12, "archive comparison")
    for name in ("n1_audit", "n2_audit"):
        audit = summary["invented"][name]
        check(audit["valid"] + sum(audit["invalid"].values()) == audit["attempted"], "attempt accounting")
        check(audit["full_resorts"] == 3 * audit["valid"], "sort accounting")
    m = summary["matched"]
    check(m["reader_calls"] == 0 and m["real_route_available"] is False, "live boundary")
    check(len(m["cells"]) == 6 and sum(c["enabled"] for c in m["cells"]) == 5, "six decisions")
    for c in m["cells"]:
        n = c["unprotected"]
        check(n + c["unsupported"] + c["protected"] == c["attempted"] == 1000, "denominator")
        check(c["bypasses"] == 0 and c["false_retirement"]["hits"] == 0 and n > 200, "veto")
        check(c["enabled"] == (2 * c["artifact_recovery"]["hits"] >= n), "recovery decision")
    print("Committed checks passed. This alone does not establish root parity.")
    return summary


def roots(parent, s):
    sys.path.insert(0, str(REPO / "src"))
    from dqad_qualification.compare import compare
    from dqad_qualification.custody import parse, verify
    from dqad_qualification.matched import attest
    from dqad_qualification.streams import raw

    for name, item in s["reference"].items():
        check(sha(parent / name / "receipt.json") == item["receipt"], "issued root identity")
    for name, suite in [("legacy", "06"), ("population", "07")]:
        print(suite, compare(suite, [parent / f"{name}-{i}" for i in (1, 2)]))

    # A test-only correction followed the matched run. Prove that its exact issuing
    # inventory differs only in that test. Never rewrite the old signed witness.
    matched = parent / "matched-1"
    check(set(raw(matched)) == {"matched.json", "witness.json"}, "matched envelope")
    check(sha(matched / "witness.json") == s["matched"]["witness"], "issued witness")
    witness = verify(parse((matched / "witness.json").read_bytes()), "verifier")
    check(witness["scope"] == "offline synthetic" and sha(matched / "matched.json") == witness["raw"], "raw evidence")
    pins = read(PKG / "sources.json")
    pins["test_local.py"] = "c7ab8b87c16e1d064c68f40f9d005ee935787e10f80414f89f2a583486dfd492"
    before = (json.dumps(pins, indent=2, sort_keys=True) + "\n").encode()
    check(hashlib.sha256(before).hexdigest() == witness["lock"], "issuing inventory")
    data = verify(parse((matched / "matched.json").read_bytes()), "scorer")
    check(attest(data) == witness["digest"] == s["matched"]["sha256"], "held calibration")
    for actual, expected in zip(data["cells"], s["matched"]["cells"], strict=True):
        check(all(actual[k] == v for k, v in expected.items()), "cell mismatch")
    print("Two complete synthetic pairs and the original six matched-copy decisions verified.")


if __name__ == "__main__":
    check(len(sys.argv) in (1, 2), "one optional synthetic root parent")
    summary = report()
    if len(sys.argv) == 2:
        roots(Path(sys.argv[1]).absolute(), summary)
