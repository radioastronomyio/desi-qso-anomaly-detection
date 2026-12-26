#!/usr/bin/env python3
# Script Name  : run_toy.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Rebuild the sealed synthetic Order A exercise from code alone."""

import argparse
import hashlib
import json
from pathlib import Path

from .boot import summarize
from .explanation_control import explanation_controls
from .export import write_packet
from .paired import RankAudit, ledger
from .receipt import reader
from .thresholds import threshold_audit
from .toy_corpus import build_corpus, check_boundaries, check_mixed_page, rebind, validate_corpus
from .toy_score import model_pins, scored_rows, toy_spectra
from .trial import exercise, physical_checks


def digest(obj):
    data = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(data).hexdigest()


def execute(path):
    """Use only disposable, labelled toy streams. The audit schedule precedes scoring."""
    c = build_corpus()
    validation = validate_corpus(c)
    mixed = check_mixed_page(c)
    hosts, x, w, models = toy_spectra(c)
    raw, _ = scored_rows(c, hosts, x, w, models)
    c = rebind(c, raw)
    binding = validate_corpus(c)
    if validation["selection_digests"] != binding["selection_digests"]:
        raise ValueError("rank binding changed selections")
    from .control_bank import controls as metrics

    controls = threshold_audit(c, metrics)
    if controls["promotion_possible"]:
        raise ValueError("unvalidated Z")
    explanations = explanation_controls(models)
    checks = RankAudit(c.rows, 259200, 51363)
    original = check_boundaries(c, checks.replacements, checks.oracles)
    freeze = dict(
        controls=digest(controls), ranking=binding["ranking_digest"], audit=checks.commitment, models=model_pins(models)
    )
    frame, record = exercise(c, hosts, x, w, models, checks)
    if digest(controls) != freeze["controls"] or model_pins(models) != freeze["models"]:
        raise ValueError("frozen controls or models changed")
    if record["audit"]["attempted"] != 2592:
        raise ValueError("audit schedule drift")
    if validate_corpus(c) != binding:
        raise ValueError("selection or key binding changed")
    internal = dict(
        kind="toy",
        explanations=explanations,
        freeze=freeze,
        commitment=digest(freeze),
        manifest=binding,
        selector=mixed,
        controls=controls,
        boundaries=original,
        trial=record,
        counts=ledger(frame),
        estimates=summarize(frame, 518489),
        colour=physical_checks(),
        separate_footprints=outside_subset(frame),
    )
    return write_packet(path, internal, reader(True))


def outside_subset(frame):
    # Geometric sensitivity. No all-family estimate if even one cell disappears.
    entire = frame.loc[frame.primary]
    sub = entire.loc[entire.outside & entire.reason.eq("ok")]
    count = sub.groupby(["family", "level"]).size()
    labels = entire[["family", "level"]].drop_duplicates()
    groups = [
        dict(family=f, level=int(level), count=int(count.get((f, level), 0)))
        for f, level in labels.itertuples(index=False, name=None)
    ]
    return dict(
        groups=groups, estimates=summarize(sub, 518489) if len(count) == 18 else None, complete=len(count) == 18
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path, help="Fresh directory for invented data only")
    a = ap.parse_args()
    print(json.dumps(execute(a.output), sort_keys=True))


if __name__ == "__main__":
    main()
