"""Immutable W2 inventory and whole-tile rotation plan. No spectra are materialized here."""

import json
import os
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

from .full_keys import DOC, contract, emit, identity, root
from .full_keys import digest as h
from .w2_integrity import inventory, require, sha


def inventory_check(phase):
    cfg = contract()
    run, manifest, corpus = map(lambda k: Path(os.environ[k]), ["D0", "O", "C"])
    ref = run.parent / "review-fixes/run-01-before.json"
    require(sha(ref) == cfg["prior_sha256"], "untrusted inventory")
    old = json.loads(ref.read_text())
    require(len(old) == 46, "reference count")
    for key, stat in old.items():
        p = run.parent / key
        require(
            p.parent == run
            and not p.is_symlink()
            and p.stat().st_size == stat["bytes"]
            and p.stat().st_mtime_ns == stat["mtime_ns"]
            and sha(p) == stat["sha256"],
            "baseline changed",
        )
    inventory(run, manifest, corpus, root(), phase)
    require(
        json.loads((root() / (phase + ".json")).read_text()) == json.loads((DOC / "inventory.json").read_text()),
        "source changed",
    )
    print(phase, "46 baseline files preserved, all 10793 file checks passed")
    return old


def admit(rows, keys, held):
    identity(rows)
    for k in ["row_uid", "target_id"]:
        require(not rows[k].isin(held[k]).any(), "denied identity")
    canonical = keys.set_index("row_uid").loc[rows.row_uid]
    for k in ["target_id", "tile_id", "z", "array_length"]:
        require(np.array_equal(rows[k], canonical[k]), "identity mismatch " + k)


def roles(rows, k):
    fresh = ~rows.history
    return tuple(
        np.flatnonzero(x)
        for x in [fresh & ~rows.fold.isin([k, (k + 1) % 5]), fresh & (rows.fold == (k + 1) % 5), rows.fold == k]
    )


def disjoint(rows, parts):
    for name in ["row_uid", "target_id", "tile_id"]:
        sets = [set(rows[name].iloc[idx]) for idx in parts]
        require(sum(map(len, sets)) == len(set.union(*sets)), "leakage " + name)
    require(not rows.history.iloc[np.concatenate(parts[:2])].any(), "prior tiles in fit or calibration")


def distribute(df):
    totals = [0] * 5
    counts = [0] * 5
    members = {}
    sizes = df.groupby("tile_id").size().to_dict()
    for tile in sorted(sizes, key=lambda t: (-sizes[t], h("dqad02-fold-v1|" + t), t)):
        k = min(range(5), key=lambda i: (totals[i], counts[i], i))
        counts[k] += 1
        totals[k] += int(sizes[tile])
        members[tile] = k
    return totals, counts, members


def census(prior):
    run = Path(os.environ["D0"])
    mf = Path(os.environ["O"])
    ids = ["tile_id", "row_uid", "target_id"]
    keys = pd.read_parquet(
        mf / "qso_object_manifest_v1.parquet",
        columns=ids + ["z", "array_length", "snr_proxy", "masked_fraction", "ivar_zero_frac"],
    )
    sizes = pd.read_parquet(
        mf / "qso_file_manifest_v1.parquet", columns=["tile_id", "path", "size_bytes", "n_rows_actual"]
    )
    identity(keys)
    require(len(keys) == 1030934 and not keys[ids].isna().any().any() and sizes.tile_id.is_unique, "manifest")
    require(
        keys.target_id.dtype == np.dtype("int64") and all(isinstance(v, str) for v in keys.tile_id.unique()),
        "key types",
    )
    selection = {}
    digests = {}
    for window in ("W1", "W2", "W3"):
        path = run / f"{window}-selection.csv"
        digests[path.name] = sha(path)
        assert digests[path.name] == prior["run-01/" + path.name]["sha256"]
        sel = pd.read_csv(
            path,
            usecols=ids + ["split"],
            dtype={"row_uid": str, "tile_id": str, "target_id": "int64"},
        )
        assert sel.split.value_counts().to_dict() == {"train": 576, "holdout": 192}
        assert len(keys.merge(sel, on=ids, validate="1:1")) == len(sel) == 768
        selection[window] = sel
    w = keys.loc[(keys.z >= 1.5) & (keys.z < 1.75)]
    p = selection["W2"]
    assert w.row_uid.isin(p.row_uid).sum() == 768
    held = p.loc[p.split == "holdout"]
    dev = p.loc[p.split == "train"]
    assert not set(dev.tile_id) & set(held.tile_id)
    x = w.loc[~w.row_uid.isin(held.row_uid)]
    assert len(w) == 144523 and len(x) == 144331
    w3 = selection["W3"]
    seen = x.row_uid.isin(pd.concat(selection.values()).row_uid)
    known_tiles = set(pd.concat(selection.values()).tile_id)
    output = dict(
        selection_sha256=digests,
        archive_rows=len(keys),
        w2=len(w),
        eligible_before_quality=len(x),
        training_rows=len(dev),
        protected_rows=len(held),
        protected_tiles=held.tile_id.nunique(),
        development_tiles=dev.tile_id.nunique(),
        overlap_W3_rows=int(w.row_uid.isin(w3.row_uid).sum()),
        overlap_W3_held=int(held.row_uid.isin(w3.row_uid).sum()),
        admitted_prior_rows=int(seen.sum()),
        previously_unselected_rows=int((~seen).sum()),
        tiles_with_eligible_rows=x.tile_id.nunique(),
        raw_tiles=w.tile_id.nunique(),
        max_per_tile=int(x.groupby("tile_id").size().max()),
        touched_tile_file_bytes=int(sizes.loc[sizes.tile_id.isin(x.tile_id), "size_bytes"].sum()),
        input_grid_values=len(x) * 530,
        grid_bytes_2xf64_bool=len(x) * 530 * 17,
    )
    for name, mask in [
        ("protected_siblings", x.tile_id.isin(held.tile_id)),
        ("other_seen_tiles", x.tile_id.isin(known_tiles - set(held.tile_id))),
        ("previously_unsampled_tiles", ~x.tile_id.isin(known_tiles)),
    ]:
        y = x.loc[mask]
        output[name] = dict(rows=len(y), tiles=y.tile_id.nunique(), prior_rows=int(seen[mask].sum()))

    admit(x, keys, held)
    require(output == json.loads((DOC / "census.json").read_text()), "census changed")
    x = x.assign(prior=seen, history=x.tile_id.isin(known_tiles))
    x = x.merge(sizes, on="tile_id", validate="m:1")
    x["offset"] = [int(v.rsplit(":", 1)[1]) for v in x.row_uid]
    require(
        all(u.rsplit(":", 1)[0] == t for u, t in zip(x.row_uid, x.tile_id, strict=True))
        and not x.duplicated(["tile_id", "offset"]).any()
        and ((x.offset >= 0) & (x.offset < x.n_rows_actual)).all(),
        "offset",
    )
    return x, held, keys, output


def plan():
    require(__debug__, "run without optimization")
    require(shutil.disk_usage(root()).free >= 64 * 2**30, "capacity")
    x, held, keys, counts = census(inventory_check("before"))
    history = x.history
    core = x[~history]
    extra = x[history]
    nr, nt, main_map = distribute(core)
    ex, et, extra_map = distribute(extra)
    assert not set(main_map) & set(extra_map)
    assert distribute(core.iloc[::-1])[2] == main_map and distribute(extra.iloc[::-1])[2] == extra_map
    mapping = {**main_map, **extra_map}
    text = "".join(f"{tile}\t{mapping[tile]}\n" for tile in sorted(mapping))
    rows = []
    for j in range(5):
        training = [i for i in range(5) if i not in (j, (j + 1) % 5)]
        rows.append(
            dict(
                fold=j,
                eval_core=nr[j],
                eval_tiles=nt[j],
                cal=nr[(j + 1) % 5],
                fit=sum(nr[i] for i in training),
                score_only=ex[j],
                score_only_tiles=et[j],
                eval_total=nr[j] + ex[j],
            )
        )
    assert sum(v["eval_total"] for v in rows) == len(x)
    assert all(v["fit"] + v["cal"] + v["eval_core"] == len(core) and v["eval_tiles"] >= 1152 for v in rows)

    schedule = dict(
        tiles=len(mapping),
        tile_schedule_sha256=h(text),
        folds=rows,
        panel_rows=5760,
        paired_copies=149760,
        per_mode_slots=280,
        before_quality_rows=len(x),
        score_only=len(extra),
        rankable_before_quality=int((~x.prior).sum()),
        core=len(core),
        largest_centered_matrix_bytes=max(r["fit"] for r in rows) * 530 * 8,
    )
    require(schedule == json.loads((DOC / "schedule.json").read_text()), "schedule")
    x["fold"] = x.tile_id.map(mapping)
    x["tile_hash"] = x.tile_id.map({t: h(t) for t in mapping})
    x = x.sort_values(["tile_hash", "tile_id", "offset"]).reset_index(drop=True)
    path = root() / "eligible.parquet"
    x.to_parquet(path, index=False)
    y = pd.read_parquet(path)
    pd.testing.assert_frame_equal(x, y)
    admit(y, keys, held)
    done = []
    for j in range(5):
        fit, cal, test = roles(y, j)
        shard = root() / f"roles{j}.npz"
        np.savez(shard, fit=fit, cal=cal, test=test)
        with np.load(shard) as z:
            disjoint(y, [z["fit"], z["cal"], z["test"]])
            done.extend(z["test"])
    require(sorted(done) == list(range(len(y))), "evaluation coverage")
    emit(
        "admission.json",
        dict(
            schedule=schedule,
            census=counts,
            prior_preserved=46,
            denied=192,
            evaluated_once=len(done),
            eligible_sha=sha(path),
            role_sha=[sha(root() / f"roles{i}.npz") for i in range(5)],
        ),
    )
    print("admitted", len(done), "never selected", schedule["rankable_before_quality"], "rotation", h(text))


def eligible():
    receipt = json.loads((root() / "results/admission.json").read_text())
    path = root() / "eligible.parquet"
    require(sha(path) == receipt["eligible_sha"], "admission cache changed")
    table = pd.read_parquet(path)
    for i, v in enumerate(receipt["role_sha"]):
        require(sha(root() / f"roles{i}.npz") == v, "role drift")
    return table


if __name__ == "__main__":
    plan()
