#!/usr/bin/env python3
# Script Name  : population.py
# Description  : DESI QSO 07 manufactured N1 and adversarial N2 qualification
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-27
# Usage        : Imported by the offline qualification runner.
"""Produce and independently read back the second invented score population."""

import hmac
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd

from dqad_audit import full_keys
from dqad_audit.vetting import paired
from dqad_audit.vetting.insertion import Replacement
from dqad_audit.vetting.literal_audit import LiteralResort
from dqad_audit.vetting.preparation import trial_run
from dqad_audit.vetting.preparation.custody import checked_write, parse, safe
from dqad_audit.vetting.preparation.fixtures import check, encode, pack, unpack

from . import case_oracles as oracle
from .case_population import (
    CUTS,
    EXPECTED_BANDS,
    EXTRA_FOOTPRINTS,
    FAMILIES,
    FILES,
    KEY_FIELDS,
    METHODS,
    N2_INDEX_DIGEST,
    N_BACKGROUND,
    N_HOST,
    limits,
    score,
    source,
    spectra,
)

PAYLOADS = ("fixture.npz", "scores.npz", "ledger.parquet", "invalid.parquet", "outcomes.json")
SEAL_FILES = ("manifest.json", "signature")
SCHEMA = "invented-07-population-v1"
INVENTED_KEY = b"DESI 07 manufactured population receipt only"
EXPECTED_N1 = dict(attempted=378, valid=377, invalid={"absent support": 1}, full_resorts=1131)
EXPECTED_N2 = dict(
    attempted=2592, valid=2590, invalid={"absent support": 1, "invalid projection": 1}, full_resorts=7770
)


def compare_arrays(actual, expected, error):
    check(tuple(actual) == tuple(expected), error + " schema")
    for name, raw in actual.items():
        want = expected[name]
        check(
            raw.dtype == want.dtype and raw.shape == want.shape and raw.tobytes() == want.tobytes(), error + " " + name
        )


def row_mapping(frame, columns):
    return list(frame.loc[:, columns].itertuples(index=False, name=None))


def scoring(arrays, suite, verify):
    original_recipe = arrays[suite + "_original"]
    ns = len(original_recipe) - N_BACKGROUND
    uid = arrays[suite + "_uid"]
    plants = arrays[suite + "_plant"].reshape(-1, 3)
    masks = arrays[suite + "_mask_index"].ravel()
    hosts = np.tile(np.arange(ns), 18) if suite == "n1" else arrays["n2_host"]
    seed_masks = np.zeros(len(uid), dtype=int)
    original, initial_reasons, original_scores = score(original_recipe, seed_masks, uid, arrays)
    check((initial_reasons == "ok").all(), "invalid sham")
    modified, reasons, plant_scores = score(plants, masks, uid[N_BACKGROUND + hosts], arrays)
    if verify:
        for recipes, support, identities, scores, expected in (
            (original_recipe, seed_masks, uid, original_scores, initial_reasons),
            (plants, masks, uid[N_BACKGROUND + hosts], plant_scores, reasons),
        ):
            # The source-order permutation is fixed, acts on entire rows, and
            # is inverted before comparison with the ordered science outputs.
            weights = arrays["ivar"][support]
            enough = (weights > 0).sum(axis=1) >= 424
            complete_design = (weights[:, np.any(arrays["model_components"] != 0, axis=0)] > 0).all(axis=1)
            reconstructed_reasons = np.where(
                ~enough, "absent support", np.where(complete_design, "ok", "invalid projection")
            )
            check(np.array_equal(reconstructed_reasons, expected), "prespecified projection reasons")
            valid = reconstructed_reasons == "ok"
            expected_v0 = recipes[valid, 0] ** 2 / len(arrays["wave"])
            check(scores["V0"][valid].tobytes() == expected_v0.tobytes(), "prespecified V0 bits")
            _, reversed_reasons, reversed_scores = score(recipes[::-1], support[::-1], identities[::-1], arrays)
            check(np.array_equal(expected, reversed_reasons[::-1]), "permuted reasons")
            compare_arrays({key: val[::-1] for key, val in reversed_scores.items()}, scores, "permuted scores")
    original = original.reset_index(drop=True).assign(target_id=np.arange(len(original)))
    orders = full_keys.orders(original)
    if verify:
        reversed_orders = full_keys.orders(original.iloc[::-1])
        for method in METHODS:
            check(np.array_equal(orders[method], len(uid) - 1 - reversed_orders[method]), "permuted ranking")
    scores = {}
    for name, scored, measured, reason in (
        ("original", original, original_scores, initial_reasons),
        ("plant", modified, plant_scores, reasons),
    ):
        for col in KEY_FIELDS:
            scores[f"{suite}_{name}_key_{col}"] = scored[col].to_numpy()
        for col, value in measured.items():
            scores[f"{suite}_{name}_raw_{col}"] = value
        scores[f"{suite}_{name}_reason"] = reason
    for name in METHODS:
        scores[f"{suite}_order_{name}"] = uid[orders[name]]
    return original, modified, reasons, hosts, orders, scores


def ranks(original, modified, hosts, checked, reasons, orders, verify):
    columns = ["row_uid", *KEY_FIELDS]
    if verify:
        engine = oracle.Oracle(original, orders)
        before = [engine.sham(N_BACKGROUND + i) for i in hosts]
    else:

        def record(value):
            uid, v0, z, *counts = value
            v, b = full_keys.fraction_key(counts)
            return dict(uid=uid, V0=v0, Z=z, V3=v, B=b)

        originals = [record(v) for v in row_mapping(original, columns)]
        methods = [Replacement(originals, method) for method in METHODS]
        literal = [LiteralResort(method) for method in methods]
        for name, method in zip(METHODS, methods, strict=True):
            check(
                [k[-1] for k in method.keys] == original.row_uid.to_numpy()[orders[name]].tolist(),
                "fast original order",
            )
        before = [tuple(m.rank(originals[N_BACKGROUND + i]) for m in methods) for i in hosts]
    result = []
    changes = iter(row_mapping(modified, columns))
    for host, audited, reason in zip(hosts, checked, reasons, strict=True):
        if reason != "ok":
            result.append((0, 0, 0))
            continue
        inputs = next(changes)
        if verify:
            result.append(engine.trial(N_BACKGROUND + host, inputs, audited))
        else:
            planted = record(inputs)
            values = [m.rank(planted) for m in methods]
            if audited:
                for m, independent, value in zip(methods, literal, values, strict=True):
                    independent.check(planted, value, *(m.enters(planted, k) for k in CUTS))
            result.append(tuple(values))
    check(next(changes, None) is None, "unconsumed score output")
    return np.asarray(before, dtype="<i8"), np.asarray(result, dtype="<i8")


def ledger(arrays, suite, verify):
    original, modified, reasons, hosts, orders, scores = scoring(arrays, suite, verify)
    indices = np.arange(len(hosts), dtype="<i4") if suite == "n1" else arrays["n2_audit_indices"]
    checked = hosts <= 20 if suite == "n1" else np.ones(len(hosts), dtype=bool)
    base, after = ranks(original, modified, hosts, checked, reasons, orders, verify)
    valid = reasons == "ok"
    data = {
        "attempt": indices,
        "host": hosts,
        "host_uid": original.row_uid.to_numpy()[N_BACKGROUND + hosts],
        "audited": checked,
        "reason": reasons,
    }
    if suite == "n1":
        active = arrays["n1_plant"].reshape(-1, 3)
        current = arrays["n1_original"][N_BACKGROUND + hosts]
        flux, _, _ = spectra(active, np.zeros(len(hosts), dtype=int), arrays)
        sham_flux, _, _ = spectra(current, np.zeros(len(hosts), dtype=int), arrays)
        touched = flux != sham_flux
        check(not touched[:, limits(EXPECTED_BANDS)].any(), "N1 eleven protected bands")
        outside = touched.any(axis=1) & ~touched[:, limits(EXTRA_FOOTPRINTS)].any(axis=1)
        tail = np.zeros(len(hosts), dtype=bool)
        tail[valid] = modified.V3.to_numpy() >= 0.99
        data |= dict(
            family=np.repeat(FAMILIES, 3 * N_HOST),
            level=np.tile(np.repeat(np.arange(3), N_HOST), len(FAMILIES)),
            primary=np.ones(len(hosts), dtype=bool),
            file=np.asarray(FILES)[hosts % len(FILES)],
            fold=hosts % 5,
            third=hosts % 3,
            outside=outside,
            s_tail=tail,
        )
    for j, method in enumerate(METHODS):
        data["sham_" + method] = base[:, j]
        data[method] = after[:, j]
    check(
        (base > 0).all() and np.array_equal((after > 0).all(axis=1), valid) and (after[~valid] == 0).all(),
        "rank zero sentinel",
    )
    frame = pd.DataFrame(data)
    misses = dict(Counter(reasons[checked & ~valid].tolist()))
    checked_valid = int((checked & valid).sum())
    receipt = dict(attempted=int(checked.sum()), valid=checked_valid, invalid=misses, full_resorts=3 * checked_valid)
    check(receipt == (EXPECTED_N1 if suite == "n1" else EXPECTED_N2), "exact audit accounting")
    if suite == "n2":
        check(indices[~valid].tolist() == [0, 100] and hosts[~valid].tolist() == [0, 1], "N2 invalid attempt identity")
        check(reasons[~valid].tolist() == ["absent support", "invalid projection"], "N2 exact invalid reasons")
        check(base[~valid].tolist() == [[1611] * 3, [1610] * 3], "N2 unchanged sham ranks")
    return frame, scores, receipt


def writer_statistics(frame, arrays):
    cells = frame.groupby(["family", "level"])
    outside = {f"{name}/{level}/{cut}": trial_run.secondary(cell, cut) for (name, level), cell in cells for cut in CUTS}
    return dict(
        ledger=paired.ledger(frame),
        outside=outside,
        outside_pool=None,
        bootstrap=trial_run.bootstrap(frame, FILES, arrays["bootstrap"]),
    )


def outcome(frame, arrays, n1, n2, verify):
    independent, draws = oracle.statistics(frame, arrays)
    statistics = independent if verify else writer_statistics(frame, arrays)
    check(encode(independent) == encode(statistics), "N1 independent paired summaries")
    check(statistics["outside"]["broad/0/1435"]["estimate"] == "insufficient support", "N1 outside floor")
    check(statistics["outside"]["broad/1/1435"]["hosts"] >= 200, "N1 outside support")
    return dict(schema=SCHEMA, n1_audit=n1, n2_audit=n2, cases=oracle.cases(frame), **statistics), draws


def _manifest(root):
    return dict(
        schema=SCHEMA,
        n2_indices=N2_INDEX_DIGEST,
        files={name: sha256(safe(root / name).read_bytes()).hexdigest() for name in PAYLOADS},
    )


def produce(root: Path):
    """Write the ordered native output files and a signed synthetic digest manifest."""
    root = safe(Path(root))
    root.mkdir()
    arrays = source()
    frame, scores, n1 = ledger(arrays, "n1", False)
    invalid, adversarial, n2 = ledger(arrays, "n2", False)
    stats, draws = outcome(frame, arrays, n1, n2, False)
    checked_write(root / "fixture.npz", pack(**arrays))
    checked_write(
        root / "scores.npz", pack(**scores, **adversarial, **{"draw_" + key: values for key, values in draws.items()})
    )
    checked_write(root / "ledger.parquet", frame.to_parquet(index=False))
    checked_write(root / "invalid.parquet", invalid.to_parquet(index=False))
    checked_write(root / "outcomes.json", encode(stats))
    manifest = encode(_manifest(root))
    checked_write(root / "manifest.json", manifest)
    checked_write(root / "signature", hmac.digest(INVENTED_KEY, manifest, "sha256"))
    verify_packet(root)


def verify_packet(root: Path):
    """Check native digests and the invented signature without replaying trials."""
    root = safe(Path(root))
    check({p.name for p in root.iterdir()} == set(PAYLOADS) | set(SEAL_FILES), "population root contents")
    manifest = safe(root / "manifest.json").read_bytes()
    signed = safe(root / "signature").read_bytes()
    check(manifest == encode(_manifest(root)), "population native digests")
    check(hmac.compare_digest(hmac.digest(INVENTED_KEY, manifest, "sha256"), signed), "population signature")
    return parse(manifest)


def verify(root: Path):
    """Reconstruct scores, all shams, literal ranks, paired contrasts and file draws."""
    root = safe(Path(root))
    manifest = verify_packet(root)
    arrays = unpack((root / "fixture.npz").read_bytes())
    compare_arrays(arrays, source(), "population committed source")
    frame, scores, n1 = ledger(arrays, "n1", True)
    invalid, adversarial, n2 = ledger(arrays, "n2", True)
    stats, draws = outcome(frame, arrays, n1, n2, True)
    for path, expected in (("ledger.parquet", frame), ("invalid.parquet", invalid)):
        actual = pd.read_parquet(BytesIO((root / path).read_bytes()))
        pd.testing.assert_frame_equal(actual, expected, check_exact=True)
    compare_arrays(
        unpack((root / "scores.npz").read_bytes()),
        scores | adversarial | {"draw_" + key: values for key, values in draws.items()},
        "population independent scores",
    )
    check((root / "outcomes.json").read_bytes() == encode(stats), "population independent outcomes")
    return manifest
