#!/usr/bin/env python3
# Script Name  : test_traceability.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Check the traceability matrix against its exact identifiers and local file names."""

from pathlib import Path

import pytest

RULES = frozenset(f"G{i}.{j}" for i in range(3) for j in range(1, 7))
COLS = ("Rule", "Module", "Test", "Mutation")
HERE = Path(__file__).resolve().parent
SELF = Path(__file__).name


def _rows(text):
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if tuple(s.strip() for s in line.strip("|").split("|")) == COLS]
    if len(starts) != 1:
        raise ValueError("missing or repeated matrix header")
    for line in lines[starts[0] + 2 :]:
        if not line.strip():
            break
        if not line.startswith("|") or not line.endswith("|"):
            raise ValueError("malformed matrix line")
        yield [c.strip() for c in line.split("|")[1:-1]]


def check_table(text):
    """Validate Rule table rows of text, raising ValueError on any defect."""
    seen = set()
    for cells in _rows(text):
        if len(cells) != len(COLS) or not all(cells):
            raise ValueError(f"empty or malformed field in row {cells}")
        rule, module, test, mutation = cells
        if rule in seen:
            raise ValueError(f"duplicate rule {rule}")
        seen.add(rule)
        for name, prefix in ((module, ""), (test, "test_")):
            if (
                Path(name).name != name
                or Path(name).suffix != ".py"
                or not Path(name).stem.startswith(prefix)
                or (HERE / name).is_symlink()
                or not (HERE / name).is_file()
            ):
                raise ValueError(f"bad file reference {name}")
    if RULES != seen:
        raise ValueError(f"rule mismatch missing={sorted(RULES - seen)} extra={sorted(seen - RULES)}")


def _toy(rows):
    head = "| Rule | Module | Test | Mutation |\n| --- | --- | --- | --- |"
    body = "\n".join("| " + " | ".join(r) + " |" for r in rows)
    return head + "\n" + body + "\n\n## Findings\n\n| note |\n| --- |\n| ignored |"


def test_missing():
    with pytest.raises(ValueError, match="missing"):
        check_table(_toy([["G0.1", SELF, SELF, "m"]]))


def test_duplicate():
    rows = [[r, SELF, SELF, f"m{i}"] for i, r in enumerate(sorted(RULES))]
    rows.append([sorted(RULES)[0], SELF, SELF, "m0"])
    with pytest.raises(ValueError, match="duplicate"):
        check_table(_toy(rows))


def test_wrong_path():
    with pytest.raises(ValueError, match="bad file reference"):
        check_table(_toy([["G0.1", "ghost.py", SELF, "m"]]))


def test_empty_mutation():
    with pytest.raises(ValueError, match="empty"):
        check_table(_toy([["G0.1", SELF, SELF, ""]]))


def test_matrix():
    doc = Path(__file__).resolve().parents[3] / "docs/experiments/2026-12-25-order-a-instruments/README.md"
    text = doc.read_text(encoding="utf-8")
    check_table(text)
    first = next(line for line in text.splitlines() if line.startswith("| G0.1 "))
    with pytest.raises(ValueError, match="duplicate"):
        check_table(text.replace(first, first + "\n" + first, 1))
    with pytest.raises(ValueError, match="missing"):
        check_table(text.replace(first + "\n", "", 1))
