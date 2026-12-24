#!/usr/bin/env python3
"""Script Name  : 07_w2_scoring.py
Description  : Run one frozen stage of the DESI W2 comparison.
Repository   : desi-qso-anomaly-detection
Author       : GPT
Created      : 2026-12-24
Link         : https://github.com/radioastronomyio/desi-qso-anomaly-detection
Usage        : PYTHONPATH=src python scripts/07_w2_scoring.py --help
"""

import argparse
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="stage", required=True)
    for name in ("before", "replay", "after"):
        parser = sub.add_parser(name)
        for key in ("run", "manifests", "corpus", "out"):
            parser.add_argument("--" + key, type=Path, required=True)
    for name in ["plan", "score", "recover"]:
        parser = sub.add_parser(name)
        parser.add_argument("--study", type=Path, required=True)
    args = vars(p.parse_args())
    stage = args.pop("stage")
    if stage == "plan":
        from dqad_audit.w2_design import plan

        return plan(**args)
    if stage == "score":
        from dqad_audit.w2_scores import score

        return score(**args)
    if stage == "recover":
        from dqad_audit.w2_recovery import recover

        return recover(**args)
    if stage == "replay":
        from dqad_audit.w2_replay import replay

        replay(**args)
    else:
        from dqad_audit.w2_integrity import inventory

        inventory(**args, phase=stage)


if __name__ == "__main__":
    main()
