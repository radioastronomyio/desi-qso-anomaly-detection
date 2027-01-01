#!/usr/bin/env python3
"""
Script Name  : test_identity.py
Description  : Unit tests for the D2 identity and duplication analysis helpers.
Repository   : desi-qso-anomaly-detection
Author       : VintageDon (https://github.com/vintagedon/)
Created      : 2026-08-15
Link         : https://github.com/radioastronomyio/desi-qso-anomaly-detection

Description
-----------
Covers the archive-wide identity helpers against hand-built tables and
synthetic converter sources in tmp_path: repeat-count distribution
correctness, within-tile versus cross-tile duplication split with the
tiles-spanned distribution, the naive-split leakage formula on hand-computed
cases, DR1 population gap arithmetic, verbatim converter filter extraction
with line numbers, and summary JSON schema/int-ness (counts serialize as
JSON ints, never floats) plus accounting-invariant rejection.

Usage
-----
    pytest tests/test_identity.py

Examples
--------
    pytest tests/test_identity.py -k leakage
"""

# =============================================================================
# Imports
# =============================================================================

from __future__ import annotations

import importlib.util
import json
import math
import re
import shlex
import sys
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from dqad_audit import (
    build_identity_summary,
    converter_filter_block,
    gap_accounting,
    leakage_expectation,
    repeat_distribution,
    tile_duplication_split,
)

# =============================================================================
# Configuration
# =============================================================================

# Hand-built archive: tile 10000 holds tids 1,1,2; tile 10001 holds 2,3;
# tile 10002 holds 3,4. tid 1 is duplicated within one tile; tids 2 and 3
# are duplicated across two tiles each; tid 4 is a singleton.
TILES = ["10000", "10000", "10000", "10001", "10001", "10002", "10002"]
TIDS = [1, 1, 2, 2, 3, 3, 4]

CONVERTER_FIXTURE_LINES = [
    "import numpy as np",
    "",
    "MIN_WAVE = 3600",
    "MAX_WAVE = 9800",
    "",
    "        full_wave = np.concatenate(wave_data)",
    "        flux_brz = np.concatenate([f[idx, :] for f in flux_data]).astype(np.float32)",
    "        mask = (full_wave >= MIN_WAVE) & (full_wave <= MAX_WAVE)",
    "",
    '            if row["SPECTYPE"] == "QSO" and row["ZWARN"] == 0',
]

COUNT_PATHS = [
    ("totals", "total_rows"),
    ("totals", "unique_target_ids"),
    ("totals", "duplicate_target_id_count"),
    ("totals", "total_excess_rows"),
    ("repeat_distribution", "max_k"),
    ("repeat_distribution", "duplicated_ids_total"),
    ("tile_split", "within_tile", "duplicate_target_id_count"),
    ("tile_split", "within_tile", "duplicate_tile_id_pairs"),
    ("tile_split", "within_tile", "excess_rows"),
    ("tile_split", "cross_tile", "duplicate_target_id_count"),
    ("tile_split", "cross_tile", "max_tiles_spanned"),
    ("tile_split", "within_tile_only_duplicate_ids"),
    ("gap_accounting", "population_reference"),
    ("gap_accounting", "unique_target_ids"),
    ("gap_accounting", "gap"),
    ("provenance", "inputs", "target_ids_parquet", "rows"),
]

FLOAT_PATHS = [
    ("rates", "duplication_rate"),
    ("rates", "excess_row_fraction"),
    ("gap_accounting", "gap_fraction"),
    ("holdout", "expected_leakage_naive_90_10"),
    ("holdout", "holdout_fraction"),
]


# =============================================================================
# Functions
# =============================================================================


@pytest.fixture
def converter_source(tmp_path):
    """Write a synthetic converter source mirroring the frozen original's quotable lines."""
    path = tmp_path / "02-extract-qso-tile-to-parquet.py"
    path.write_text("\n".join(CONVERTER_FIXTURE_LINES) + "\n", encoding="utf-8")
    return path


def dig(payload: dict[str, Any], path: tuple[str, ...]) -> Any:
    """Fetch a nested value from a parsed summary payload."""
    node: Any = payload
    for key in path:
        node = node[key]
    return node


# =============================================================================
# Repeat-count distribution
# =============================================================================


def test_repeat_distribution_hand_built() -> None:
    assert repeat_distribution(TIDS) == {1: 1, 2: 3}


def test_repeat_distribution_mixed_multiplicities() -> None:
    assert repeat_distribution([5, 5, 7, 7, 9, 9, 9, 11]) == {1: 1, 2: 2, 3: 1}


def test_repeat_distribution_all_singletons() -> None:
    assert repeat_distribution([4, 5, 6]) == {1: 3}


def test_repeat_distribution_empty() -> None:
    assert repeat_distribution([]) == {}


# =============================================================================
# Within-tile versus cross-tile split
# =============================================================================


def test_tile_split_within_and_across() -> None:
    split = tile_duplication_split(TILES, TIDS)
    assert split["within_tile"] == {"duplicate_target_id_count": 1, "duplicate_tile_id_pairs": 1, "excess_rows": 1}
    assert split["cross_tile"]["duplicate_target_id_count"] == 2
    assert split["cross_tile"]["tiles_spanned_distribution"] == {1: 1, 2: 2}
    assert split["cross_tile"]["max_tiles_spanned"] == 2
    assert split["within_tile_only_duplicate_ids"] == 1


def test_tile_split_no_duplication() -> None:
    split = tile_duplication_split(["10000", "10001", "10002"], [1, 2, 3])
    assert split["within_tile"]["duplicate_target_id_count"] == 0
    assert split["within_tile"]["duplicate_tile_id_pairs"] == 0
    assert split["within_tile"]["excess_rows"] == 0
    assert split["cross_tile"]["duplicate_target_id_count"] == 0
    assert split["cross_tile"]["tiles_spanned_distribution"] == {}
    assert split["cross_tile"]["max_tiles_spanned"] == 0
    assert split["within_tile_only_duplicate_ids"] == 0


def test_tile_split_three_tiles_one_id() -> None:
    split = tile_duplication_split(["A", "A", "B", "C"], [1, 1, 1, 1])
    assert split["within_tile"]["duplicate_target_id_count"] == 1
    assert split["within_tile"]["excess_rows"] == 1
    assert split["cross_tile"]["duplicate_target_id_count"] == 1
    assert split["cross_tile"]["tiles_spanned_distribution"] == {3: 1}
    assert split["cross_tile"]["max_tiles_spanned"] == 3
    assert split["within_tile_only_duplicate_ids"] == 0


def test_tile_split_rejects_misaligned_columns() -> None:
    with pytest.raises(ValueError, match="aligned"):
        tile_duplication_split(["A", "B"], [1, 2, 3])


# =============================================================================
# Leakage formula (hand-computed)
# =============================================================================


def test_leakage_formula_hand_computed_cases() -> None:
    assert leakage_expectation({2: 1}) == pytest.approx(1 - 0.9**2 - 0.1**2)
    assert leakage_expectation({3: 1}) == pytest.approx(1 - 0.9**3 - 0.1**3)
    assert leakage_expectation({4: 1}) == pytest.approx(1 - 0.9**4 - 0.1**4)


def test_leakage_formula_aggregate_case() -> None:
    # k=2 id contributes 0.18, k=3 id contributes 0.27; singletons contribute 0.
    assert leakage_expectation({1: 2, 2: 1, 3: 1}) == pytest.approx(0.18 + 0.27)


def test_leakage_formula_singletons_only() -> None:
    assert leakage_expectation({1: 10_000}) == 0.0


def test_leakage_formula_alternate_fraction() -> None:
    assert leakage_expectation({2: 1}, holdout_fraction=0.2) == pytest.approx(1 - 0.8**2 - 0.2**2)


# =============================================================================
# Gap accounting
# =============================================================================


def test_gap_accounting_reference_math() -> None:
    gap = gap_accounting(1_000_000)
    assert gap["population_reference"] == 1_550_000
    assert gap["unique_target_ids"] == 1_000_000
    assert gap["gap"] == 550_000
    assert gap["gap_fraction"] == pytest.approx(550_000 / 1_550_000)


def test_gap_accounting_custom_reference() -> None:
    assert gap_accounting(100, population_reference=200)["gap"] == 100


def test_gap_accounting_rejects_nonpositive_reference() -> None:
    with pytest.raises(ValueError, match="positive"):
        gap_accounting(100, population_reference=0)


# =============================================================================
# Converter filter extraction
# =============================================================================


def test_converter_filter_block_verbatim_quotes_and_lines(converter_source) -> None:
    block = converter_filter_block(converter_source)
    assert block["source_path"] == str(converter_source)
    assert block["selection_filter"] == {
        "line": 10,
        "code": 'if row["SPECTYPE"] == "QSO" and row["ZWARN"] == 0',
    }
    assert block["wavelength_clip"]["min"] == {"line": 3, "code": "MIN_WAVE = 3600"}
    assert block["wavelength_clip"]["max"] == {"line": 4, "code": "MAX_WAVE = 9800"}
    assert block["wavelength_clip"]["range_angstrom"] == [3600, 9800]
    assert block["wavelength_clip"]["mask_line"]["line"] == 8
    assert block["arm_handling"]["wavelength_concatenation"] == {
        "line": 6,
        "code": "full_wave = np.concatenate(wave_data)",
    }
    assert block["arm_handling"]["flux_concatenation"]["line"] == 7


def test_converter_filter_block_missing_pattern_raises(tmp_path) -> None:
    bare = tmp_path / "bare.py"
    bare.write_text("print('no filter here')\n", encoding="utf-8")
    with pytest.raises(ValueError, match="selection filter"):
        converter_filter_block(bare)


def test_converter_filter_block_missing_file_raises(tmp_path) -> None:
    with pytest.raises(ValueError, match="cannot read"):
        converter_filter_block(tmp_path / "absent.py")


# =============================================================================
# Summary assembly: schema, int-ness, holdout verdict
# =============================================================================


def build_fixture_summary(converter_source):
    """Assemble a summary over the hand-built archive table."""
    distribution = repeat_distribution(TIDS)
    split = tile_duplication_split(TILES, TIDS)
    return build_identity_summary(
        total_rows=len(TIDS),
        unique_target_ids=len(set(TIDS)),
        distribution=distribution,
        tile_split=split,
        converter_filter=converter_filter_block(converter_source),
        provenance={
            "generated_at": "2026-08-15T00:00:00-04:00",
            "command": "python scripts/02_identity_duplication.py",
            "inputs": {"target_ids_parquet": {"path": "/synthetic/target_ids.parquet", "rows": len(TIDS)}},
        },
    )


def test_summary_totals_and_distribution(converter_source) -> None:
    summary = build_fixture_summary(converter_source)
    assert summary["totals"] == {
        "total_rows": 7,
        "unique_target_ids": 4,
        "duplicate_target_id_count": 3,
        "total_excess_rows": 3,
    }
    assert summary["repeat_distribution"]["counts_by_k"] == {"1": 1, "2": 3}
    assert summary["repeat_distribution"]["max_k"] == 2
    assert summary["tile_split"]["cross_tile"]["tiles_spanned_distribution"] == {"1": 1, "2": 2}
    assert summary["consistency_checks"] == {
        "rows_match_repeat_sum": True,
        "unique_matches_distribution_total": True,
        "excess_matches_row_difference": True,
        "tile_split_accounts_for_duplicated_ids": True,
    }


def test_summary_rates_gap_and_holdout_derived_from_data(converter_source) -> None:
    summary = build_fixture_summary(converter_source)
    assert summary["rates"]["duplication_rate"] == pytest.approx(3 / 4)
    assert summary["rates"]["excess_row_fraction"] == pytest.approx(3 / 7)
    assert summary["gap_accounting"]["gap"] == 1_550_000 - 4
    assert summary["gap_accounting"]["gap_fraction"] == pytest.approx((1_550_000 - 4) / 1_550_000)
    assert summary["gap_accounting"]["converter_filter"]["selection_filter"]["code"] == (
        'if row["SPECTYPE"] == "QSO" and row["ZWARN"] == 0'
    )
    assert summary["gap_accounting"]["accounting"] == (
        "consistent with the converter's SPECTYPE==QSO and ZWARN==0 filter; " "the excluded count was not measured"
    )
    assert summary["holdout"]["required"] is True
    assert summary["holdout"]["expected_leakage_naive_90_10"] == pytest.approx(3 * 0.18)
    assert "reobservations" in summary["repeat_distribution"]["interpretation"]


def test_summary_counts_serialize_as_json_ints(converter_source) -> None:
    payload = json.loads(json.dumps(build_fixture_summary(converter_source)))
    for path in COUNT_PATHS:
        value = dig(payload, path)
        assert isinstance(value, int) and not isinstance(value, bool), f"{path} serialized as {type(value)}"
    for value in payload["repeat_distribution"]["counts_by_k"].values():
        assert isinstance(value, int) and not isinstance(value, bool)
    for value in payload["tile_split"]["cross_tile"]["tiles_spanned_distribution"].values():
        assert isinstance(value, int) and not isinstance(value, bool)
    for path in FLOAT_PATHS:
        assert isinstance(dig(payload, path), float), f"{path} did not serialize as float"
    assert 'total_rows": 7' in json.dumps(payload)
    assert "expected_leakage_naive_90_10" in payload["holdout"]
    assert payload["holdout"]["rationale"]


def test_summary_holdout_not_required_without_duplication(converter_source) -> None:
    tiles = ["10000", "10001", "10002"]
    tids = [1, 2, 3]
    summary = build_identity_summary(
        total_rows=3,
        unique_target_ids=3,
        distribution=repeat_distribution(tids),
        tile_split=tile_duplication_split(tiles, tids),
        converter_filter=converter_filter_block(converter_source),
        provenance={"command": "synthetic"},
    )
    assert summary["holdout"]["required"] is False
    assert summary["holdout"]["expected_leakage_naive_90_10"] == 0.0
    assert "all k = 1" in summary["repeat_distribution"]["interpretation"]


def test_summary_rejects_inconsistent_totals(converter_source) -> None:
    with pytest.raises(ValueError, match="inconsistency"):
        build_identity_summary(
            total_rows=9,
            unique_target_ids=2,
            distribution={1: 2},
            tile_split=tile_duplication_split(["A", "B"], [1, 2]),
            converter_filter=converter_filter_block(converter_source),
            provenance={"command": "synthetic"},
        )


@pytest.fixture
def identity_cli(monkeypatch):
    """Use the real script with temporary files and restore its import path."""
    monkeypatch.setattr(sys, "path", list(sys.path))
    path = Path(__file__).resolve().parents[1] / "scripts" / "02_identity_duplication.py"
    spec = importlib.util.spec_from_file_location("identity_script", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("fraction", ["-0.1", "1.1", "nan", "inf", "-inf"])
def test_identity_cli_rejects_bad_split_before_input_or_output(identity_cli, fraction, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(identity_cli, "load_target_ids", lambda *_: pytest.fail("read data before validation"))
    with pytest.raises(SystemExit) as error:
        identity_cli.main(["--work-dir", str(tmp_path), f"--holdout-fraction={fraction}"])
    assert error.value.code == 2
    assert "--holdout-fraction" in capsys.readouterr().err
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(
    ("requested", "expected"),
    [(None, 0.54), ("0.1", 0.54), ("0.2", 0.96), ("0", 0.0), ("1", 0.0), ("0.100000000001", 0.5400000000048)],
)
def test_identity_main_reports_the_requested_split(
    identity_cli, tmp_path, converter_source, monkeypatch, caplog, requested, expected
):
    # Three repeated pairs each leak with probability 2f(1-f). Check the
    # serialized record and operator log together so they cannot disagree.
    work_dir = tmp_path / "requested-work"
    work_dir.mkdir()
    pq.write_table(
        pa.table({"tile_id": TILES, "row_idx": [0, 1, 2, 0, 1, 0, 1], "target_id": TIDS}),
        work_dir / "target_ids.parquet",
    )
    monkeypatch.setattr(sys, "argv", ["hosting-process", "--unrelated-host-option"])
    supplied = [
        "--work-dir",
        str(work_dir),
        "--converter-source",
        str(converter_source),
        "--population-reference",
        "10",
    ]
    if requested is not None:
        supplied.extend(["--holdout-fraction", requested])
    fraction = float(requested) if requested is not None else 0.1
    caplog.set_level("INFO", logger=identity_cli.logger.name)
    identity_cli.main(supplied)
    summary = json.loads((work_dir / "identity_summary.json").read_text())
    assert summary["totals"]["total_rows"] == 7
    assert summary["gap_accounting"]["population_reference"] == 10
    assert summary["gap_accounting"]["gap"] == 6
    assert summary["gap_accounting"]["converter_filter"]["source_path"] == str(converter_source)
    holdout = summary["holdout"]
    assert holdout["holdout_fraction"] == fraction
    assert holdout["expected_leakage_naive"] == pytest.approx(expected, abs=1e-14)
    assert f"- {fraction}^k" in holdout["naive_split_formula"]
    if fraction == 0.1:
        assert holdout["expected_leakage_naive_90_10"] == holdout["expected_leakage_naive"]
    else:
        assert "expected_leakage_naive_90_10" not in holdout
    assert f"holdout fraction {fraction}" in caplog.text
    assert "90/10" not in caplog.text


def test_identity_main_records_supplied_arguments_in_provenance(identity_cli, tmp_path, converter_source, monkeypatch):
    work_dir = tmp_path / "requested-work"
    work_dir.mkdir()
    pq.write_table(
        pa.table({"tile_id": TILES, "row_idx": [0, 1, 2, 0, 1, 0, 1], "target_id": TIDS}),
        work_dir / "target_ids.parquet",
    )
    supplied = [
        "--work-dir",
        str(work_dir),
        "--converter-source",
        str(converter_source),
        "--population-reference",
        "10",
        "--holdout-fraction",
        "0.2",
    ]
    monkeypatch.setattr(sys, "argv", ["hosting-process", "--unrelated-host-option"])
    identity_cli.main(supplied)
    summary = json.loads((work_dir / "identity_summary.json").read_text())
    assert summary["provenance"]["command"] == shlex.join([identity_cli.__file__, *supplied])


@pytest.mark.parametrize(
    ("open_failures", "inventory_rows", "expected_error"),
    [
        (1, 7, "open failures"),
        (0, 8, "row count"),
    ],
)
def test_identity_main_rejects_incomplete_inventory_before_publication(
    identity_cli, tmp_path, converter_source, open_failures, inventory_rows, expected_error
):
    work_dir = tmp_path / "work"
    work_dir.mkdir()
    pq.write_table(
        pa.table({"tile_id": TILES, "row_idx": [0, 1, 2, 0, 1, 0, 1], "target_id": TIDS}),
        work_dir / "target_ids.parquet",
    )
    (work_dir / "inventory_summary.json").write_text(
        json.dumps(
            {
                "total_files_scanned": 1,
                "open_failures": {"count": open_failures},
                "total_actual_rows": inventory_rows,
            }
        )
    )

    with pytest.raises(SystemExit, match=expected_error):
        identity_cli.main(["--work-dir", str(work_dir), "--converter-source", str(converter_source)])

    assert not (work_dir / "identity_summary.json").exists()


# Invented repeat-count histogram (3 identities seen twice, 2 seen three
# times, 1 seen five times).
_INVENTED_HISTOGRAM = {2: 3, 3: 2, 5: 1}
_LEGACY_SENTINEL = "legacy 90/10 closed-form display"
# Numeric token before each exponent. Allow spacing and scientific notation.
_BASE_TOKEN = re.compile(r"(-?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?)\s*\^\s*k")


def _published_fields(identity_cli, fraction):
    """Build a synthetic holdout payload and adapt it, keeping the exact estimate."""
    estimate = leakage_expectation(_INVENTED_HISTOGRAM, holdout_fraction=fraction)
    fields = identity_cli.published_holdout(
        {
            "holdout_fraction": fraction,
            "expected_leakage_naive_90_10": estimate,
            "naive_split_formula": _LEGACY_SENTINEL,
        }
    )
    return fields, estimate


def _independent_leakage(fraction):
    # Per identity with k observations the leak probability is
    # 1 - (1-f)^k - f^k: the chance the copies do NOT all land on one side
    # of the split. Weighting each count by its multiplicity yields the
    # expected number of duplicated identities straddling the split,
    # computed without relying on the sealed library's internal ordering.
    total = 0.0
    for count in sorted(_INVENTED_HISTOGRAM):
        total += _INVENTED_HISTOGRAM[count] * (1.0 - (1.0 - fraction) ** count - fraction**count)
    return total


def _refuse_before_read(identity_cli, tmp_path, monkeypatch, spelling):
    def _trap(*_args, **_kwargs):
        raise AssertionError("data read attempted before holdout-fraction validation")

    monkeypatch.setattr(identity_cli, "load_target_ids", _trap)
    with pytest.raises(SystemExit) as excinfo:
        identity_cli.main(["--work-dir", str(tmp_path), "--holdout-fraction=" + spelling])
    assert excinfo.value.code == 2
    assert not list(tmp_path.iterdir())


def test_holdout_fraction_default_and_tenth_spellings_parse_exactly(identity_cli):
    # The 90/10 label gate compares the exact binary64 0.1, so parsing must
    # round-trip: one ulp off must stay one ulp off and never silently fold
    # into (or out of) the default.
    for args in ([], ["--holdout-fraction=0.1"], ["--holdout-fraction=1e-1"]):
        fraction = identity_cli.parse_args(args).holdout_fraction
        assert fraction == 0.1
        fields, estimate = _published_fields(identity_cli, fraction)
        assert fields["expected_leakage_naive_90_10"] == fields["expected_leakage_naive"] == estimate
    below = math.nextafter(0.1, 0.0)
    above = math.nextafter(0.1, math.inf)
    assert identity_cli.parse_args(["--holdout-fraction=" + repr(below)]).holdout_fraction == below
    assert identity_cli.parse_args(["--holdout-fraction=" + repr(above)]).holdout_fraction == above


def test_holdout_fraction_accepts_closed_endpoint_values(identity_cli):
    # Both signed zeros are legal, as are the nearest floats inside [0, 1].
    accepted = {
        "0.0": 0.0,
        "-0.0": -0.0,
        "5e-324": math.nextafter(0.0, math.inf),
        "1.0": 1.0,
        repr(math.nextafter(1.0, 0.0)): math.nextafter(1.0, 0.0),
    }
    for spelling, expected in accepted.items():
        assert identity_cli.parse_args(["--holdout-fraction=" + spelling]).holdout_fraction == expected


def test_holdout_fraction_refuses_out_of_domain_before_any_read(identity_cli, tmp_path, monkeypatch):
    # One ulp outside either endpoint and every nonfinite value must be
    # refused by the parser, and the refusal must precede the first data
    # read: a mid-run refusal would leave a half-processed split behind.
    out_of_domain = [
        "-5e-324",  # one ulp below 0.0, signed CLI notation
        repr(math.nextafter(1.0, math.inf)),  # one ulp above 1.0
        "inf",
        "-inf",
        "nan",
        "1e999",  # float() overflows to +inf
    ]
    for spelling in out_of_domain:
        _refuse_before_read(identity_cli, tmp_path, monkeypatch, spelling)


@pytest.mark.parametrize("fraction", [0.9, 0.2])
def test_leakage_expectation_matches_independent_multiplicity_sum(fraction):
    # Positive control: the sealed estimate must equal the independently
    # computed multiplicity-weighted sum of 1 - (1-f)^k - f^k. f=0.2 is
    # deliberately noncomplementary so a one-sided-term defect cannot hide
    # behind the near-symmetry of a 90/10-style split.
    estimate = leakage_expectation(_INVENTED_HISTOGRAM, holdout_fraction=fraction)
    assert estimate == pytest.approx(_independent_leakage(fraction), rel=1e-12)


@pytest.mark.parametrize("fraction", [0.2, 0.9, 1e-05])
def test_published_formula_displays_bases_in_order(identity_cli, fraction):
    # AI NOTE: 1 - (1-f)^k - f^k is symmetric in its two bases, so the leakage value
    # cannot reveal exchanged bases. Check 1-f then f before each ^k,
    # parsed without eval and without template matching. 1e-05 exercises
    # the scientific-notation token path.
    fields, _ = _published_fields(identity_cli, fraction)
    tokens = _BASE_TOKEN.findall(fields["naive_split_formula"])
    assert len(tokens) == 2
    assert float(tokens[0]) == 1.0 - fraction
    assert float(tokens[1]) == fraction


def test_published_report_preserves_legacy_display_at_default(identity_cli):
    # At the exact default the historical 90/10 display must survive
    # untouched so downstream consumers of the legacy label keep working.
    fields, estimate = _published_fields(identity_cli, 0.1)
    assert fields["expected_leakage_naive_90_10"] == estimate
    assert fields["expected_leakage_naive"] == estimate
    assert fields["naive_split_formula"] == _LEGACY_SENTINEL


@pytest.mark.parametrize(
    "fraction",
    [
        0.1,
        math.nextafter(0.1, 0.0),
        math.nextafter(0.1, math.inf),
        0.2,
        0.9,
        0.0,
        -0.0,
        math.nextafter(0.0, 1.0),
        math.nextafter(1.0, 0.0),
        1.0,
    ],
)
def test_published_report_gate_for_legacy_key_tracks_exact_fraction(identity_cli, fraction):
    # The legacy key must appear exactly when the parsed fraction equals
    # 0.1. Adjacent fractions can yield identical rounded estimates, so a
    # rounded leakage value cannot decide which label to publish.
    spelling = repr(fraction)
    parsed = identity_cli.parse_args(["--holdout-fraction=" + spelling]).holdout_fraction
    assert parsed == fraction
    fields, estimate = _published_fields(identity_cli, parsed)
    assert fields["expected_leakage_naive"] == estimate  # exact value retained
    assert ("expected_leakage_naive_90_10" in fields) == (parsed == 0.1)
    if abs(parsed - 0.1) == math.ulp(0.1):
        _, tenth_estimate = _published_fields(identity_cli, 0.1)
        # At two decimal places both neighbors look like a 90/10 split.
        assert round(estimate, 2) == round(tenth_estimate, 2)
