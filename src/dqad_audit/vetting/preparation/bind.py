#!/usr/bin/env python3
# Script Name  : bind.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Check the trust graph before use. Keep unlabelled references outside selection."""

import io
import json
from bisect import bisect_right
from dataclasses import dataclass

import numpy as np
import pandas as pd

from ... import full_keys, full_manifest
from ...experiment import Baseline
from .fixtures import check, digest, generate, lists, unpack


def frame(files, name):
    return pd.read_parquet(io.BytesIO(files[name + ".parquet"]))


def verify(source):
    files = source.files
    check(digest(files["SHA256SUMS"]) == source.anchor, "anchor")
    for n, h in json.loads(files["SHA256SUMS"]).items():
        check(digest(files[n]) == h, "anchor child")
    for n, h in json.loads(files["close.json"])["files"].items():
        check(digest(files[n]) == h, "closed file")
    original = json.loads(files["inventory.json"])
    check(len(original) == 46, "original inventory")
    for j, (name, item) in enumerate(original.items()):
        check(len(files[name]) == item["bytes"] and digest(files[name]) == item["sha256"], "inventory")
    panel = json.loads(files["panel.json"])
    check(panel["host_sha"] == digest(files["panel/hosts.parquet"]), "prior hosts")
    shards = json.loads(files["cache.json"])["shards"]
    check(len(shards) == 72, "shard count")
    for j, s in enumerate(shards):
        check(s["file"] == f"shard{j:03}.npz" and s["digest"] == digest(files["cache/" + s["file"]]), "shard")
    return shards


def admission(x, manifest, held):
    full_keys.identity(manifest)
    full_manifest.admit(x, manifest, held)
    check(
        ((x.offset >= 0) & (x.offset < x.n_rows_actual)).all()
        and (x.tile_id + ":" + x.offset.astype(str) == x.row_uid).all()
        and not x.duplicated(["tile_id", "offset"]).any(),
        "bad offset",
    )


def inventory(files):
    x = frame(files, "eligible")
    manifest = frame(files, "objects")
    chosen = [pd.read_csv(io.BytesIO(files[f"W{k}-selection.csv"])) for k in (1, 2, 3)]
    held = chosen[1].loc[chosen[1].split == "holdout"]
    admission(x, manifest, held)
    prior = pd.concat(chosen)
    present = prior.loc[prior.target_id.isin(manifest.target_id)]
    check(len(present.merge(manifest, on=["tile_id", "row_uid", "target_id"])) == len(present), "selection")
    check(
        len(held) == 192
        and len(x) == 144331
        and len(manifest) == 144523
        and set(x.row_uid) | set(held.row_uid) == set(manifest.row_uid),
        "inventory",
    )
    check(
        x.prior.equals(x.row_uid.isin(prior.row_uid)) and x.history.equals(x.tile_id.isin(prior.tile_id)),
        "prior selection",
    )
    sizes = frame(files, "files")
    check(
        sizes.to_csv(index=False, sep="\t").encode() == files["corpus.tsv"]
        and x.n_rows_actual.equals(x.tile_id.map(sizes.set_index("tile_id").n_rows_actual)),
        "corpus metadata",
    )
    return x


@dataclass(frozen=True)
class Rotation:
    model: Baseline
    payload: dict
    calibration: pd.DataFrame
    lower: tuple
    pin: str

    def bins(self, x):
        return np.array(
            [max(0, bisect_right(self.lower, pair) - 1) for pair in zip(x.snr, x.row_uid, strict=True)], int
        )


def rotation(x, full, k, roles, model, cal, pin):
    parts = tuple(roles[n] for n in ("fit", "cal", "test"))
    full_manifest.disjoint(x, parts)
    for actual, expected in zip(parts, full_manifest.roles(x, k), strict=True):
        check(np.array_equal(actual, expected), "wrong rotation")
    fit, raw, test = parts
    base = model["training"]
    use = model["cal"]
    check(
        np.array_equal(test, model["eval"])
        and np.isin(base, fit).all()
        and len(base) == len(set(base)) == int(model["n_train"])
        and np.array_equal(model["training_ids"], x.target_id.to_numpy()[base]),
        "training or evaluation",
    )
    check(np.array_equal(use, cal.index) and np.isin(use, raw).all() and cal.index.is_unique, "calibration index")
    check(full.loc[test].model_digest.dropna().eq(pin).all(), "evaluation model")
    check((np.searchsorted(model["edges"], full.loc[use].snr, side="right") == cal.group).all(), "calibration group")
    for g in range(3):
        for c in full_keys.CHANNELS:
            check(
                np.array_equal(np.sort(cal.loc[cal.group == g, "V0" if c == "V" else c].dropna()), model[c + str(g)]),
                "calibration scores",
            )
    # Keep the original evaluation third separately from this calibration's group.
    reference = cal.join(
        full[["row_uid", "target_id", "fold", "tile_id", "snr", "group"]].rename(columns={"group": "third"})
    )
    full_keys.identity(reference)
    check(np.isfinite(reference.snr).all() and np.isfinite(reference.V0).all(), "reference")
    reference = reference.sort_values(["snr", "row_uid"])
    reference["bin"] = 12 * np.arange(len(reference)) // len(reference)
    bounds = reference.drop_duplicates("bin")
    return Rotation(
        Baseline(**{n: model[n] for n in Baseline.__annotations__}),
        model,
        reference,
        tuple(zip(bounds.snr, bounds.row_uid, strict=True)),
        pin,
    )


@dataclass(frozen=True)
class Population:
    source: object
    full: pd.DataFrame
    disc: pd.DataFrame
    rotations: tuple
    excluded: frozenset
    old: frozenset
    arrays: dict


def ledger(x, full):
    check(x.equals(full[x.columns]), "identity or fold")
    full_keys.identity(full)
    check(((full.reason == "ok") == full.model_digest.notna()).all() and full.V0.isna().sum() == 38, "quality")


def build():
    source = generate()
    shards = verify(source)
    files = source.files
    x = inventory(files)
    full = frame(files, "scored")
    ledger(x, full)
    arrays = {}
    count = 0
    for shard in shards:
        data = unpack(files["cache/" + shard["file"]])
        ix = np.arange(count, count + shard["rows"])
        check(
            np.array_equal(ix, data["index"]) and full_keys.digest("\n".join(x.row_uid.iloc[ix])) == shard["ids"],
            "shard order",
        )
        check(np.array_equal(data["diag"][:, 0], full.snr.to_numpy()[ix]), "SNR")
        for n in ("flux", "ivar", "overlap"):
            if n not in arrays:
                arrays[n] = np.empty((len(x), 530), data[n].dtype)
            arrays[n][ix] = data[n]
        count += len(ix)
    check(count == len(x), "cache coverage")
    rotations = []
    for k in range(5):
        raw = files[f"model{k}.npz"]
        rotations.append(
            rotation(x, full, k, unpack(files[f"roles{k}.npz"]), unpack(raw), frame(files, f"cal{k}"), digest(raw))
        )
    disc = frame(files, "discovery")
    valid = full.loc[full.reason == "ok"]
    check(valid.prior.sum() == 745 and len(disc) == 143548, "discovery")
    pd.testing.assert_frame_equal(disc[full.columns], valid.loc[~valid.prior], check_dtype=False)
    order = full_keys.orders(disc)
    for name, ix in order.items():
        check(np.array_equal(disc.index[ix], disc.sort_values("rank_" + name).index), "rank order")
    check(lists(disc, order) == json.loads(files["lists.json"]), "lists")
    for cut in (100, 1000):
        union = frame(files, f"union{cut}")
        expected = disc.loc[(disc.rank_V3 <= cut) | (disc.rank_B <= cut)]
        pd.testing.assert_frame_equal(union[disc.columns], expected)
        if cut == 100:
            shared = (union.rank_V3 <= 100) & (union.rank_B <= 100)
            check(shared.sum() == 3 and len(union) == 197, "small union")
            # Isolated private membership count. No list membership enters rotation().
            check(sum(r.calibration.index.isin(union.index).sum() for r in rotations) == 131, "other rotation")
        else:
            check(len(union) == 1846, "large union")
    panel = frame(files, "panel/hosts")
    check(len(panel) == panel.tile_id.nunique() == panel.index.nunique() == 5760, "panel count")
    pd.testing.assert_frame_equal(panel, disc.loc[panel.index, panel.columns])
    return Population(source, full, disc, tuple(rotations), frozenset(union.index), frozenset(panel.index), arrays)
