"""Gate 0 only. Rebuild the original arrays and release training rows on exact replay.

No reference score, holdout identifier or evaluation spectrum is exported.
"""

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from .experiment import fit_baseline, normalize, score_baseline
from .manifest_loader import ManifestLoader
from .spectral_loader import common_grid, load_rest_spectrum
from .w2_integrity import SELECTION, pins, require, save, sha

KEYS = {"row_uid": str, "tile_id": str, "target_id": "int64"}


def check_selection(data):
    require(hashlib.sha256(data).hexdigest() == SELECTION, "selection digest")


def compare(a, b):
    require(a.shape == b.shape, "array shape")
    for fn in (np.isnan, np.isposinf, np.isneginf):
        require(np.array_equal(fn(a), fn(b)), "nonfinite mask")
    good = np.isfinite(a)
    delta = float(np.max(np.abs(a[good] - b[good]), initial=0))
    require(delta <= 1e-12, "array drift")
    return delta


def replay(run: Path, manifests: Path, corpus: Path, out: Path):
    import json

    receipt = json.loads((out / "before.json").read_text())
    require(all(receipt[k] == v for k, v in pins(run, manifests).items()), "reference changed")
    require(not (out / "replay.json").exists() and not (out / "development.npz").exists(), "replay already completed")
    csv = run / "W2-selection.csv"
    original = csv.read_bytes()
    check_selection(original)
    try:
        check_selection(original[:-1] + bytes([original[-1] ^ 1]))
    except ValueError:
        pass
    else:
        raise ValueError("mutated selection accepted")
    frame = pd.read_csv(csv, dtype=KEYS, float_precision="round_trip")
    require(len(frame) == frame.row_uid.nunique() == frame.target_id.nunique() == 768, "reference identity")
    frame = frame.set_index("row_uid", drop=False)
    reader = ManifestLoader(manifests, corpus)
    rows = {}
    for record, raw in reader.load(frame.reset_index(drop=True)):
        key = record["row_uid"]
        require(key not in rows, "duplicate")
        spectrum = load_rest_spectrum(raw, 1.5, 1.75)
        f, v, mask = [np.asarray(raw[k]) for k in ("flux", "ivar", "mask_array")]
        valid = mask == 0
        snr = float(np.median(f[valid] * np.sqrt(v[valid])))
        require(np.isclose(snr, record["snr_proxy"], rtol=1e-10, atol=1e-12), "SNR changed")
        require(np.isclose(np.mean(~valid), record["masked_fraction"], rtol=0, atol=1e-12), "mask changed")
        rows[key] = (
            spectrum.flux,
            spectrum.ivar,
            spectrum.overlap,
            (record["snr_proxy"], record["masked_fraction"], np.mean(v == 0)),
        )
    with np.load(run / "W2-arrays.npz", allow_pickle=False) as saved:
        ids = saved["row_uid"]
        require(ids.shape == (768,) and len(rows) == 768 and set(rows) == set(ids) == set(frame.index), "bijection")
        frame = frame.loc[ids]
        x, w, overlap, features = [np.asarray([rows[k][i] for k in ids]) for i in range(4)]
        require(x.shape == w.shape == overlap.shape == (768, 530), "geometry")
        edges = common_grid(1.5, 1.75)
        deltas = {k: compare(a, saved[k]) for k, a in (("flux", x), ("ivar", w), ("edges", edges))}
        require(np.array_equal(overlap, saved["overlap"]), "overlap changed")
        norm = normalize(x, w)
        train = (frame.split == "train").to_numpy() & norm.included
        held = (frame.split == "holdout").to_numpy() & norm.included
        require(train.sum() == 576 and held.sum() == 192 and not np.any(train & held), "split")
        require(np.array_equal(train, saved["train"]) and np.array_equal(held, saved["holdout"]), "membership")
        require(set(frame.tile_id[train]).isdisjoint(frame.tile_id[held]), "shared tile")
    model = fit_baseline(norm.flux[train], norm.ivar[train])
    pred = score_baseline(model, norm.flux[held], norm.ivar[held], overlap[held])["score"]
    ref = pd.read_csv(run / "W2-scores.csv", dtype=KEYS, float_precision="round_trip").set_index("row_uid")
    require(len(ref) == 192 and set(ref.index) == set(ids[held]), "score identity")
    ref = ref.loc[ids[held]]
    rank = pd.Series(pred).rank(ascending=False, method="first").to_numpy()
    deltas["score"] = float(np.max(np.abs(pred - ref.score.to_numpy())))
    deltas["rank"] = float(np.max(np.abs(rank - ref["rank"].to_numpy())))
    print("Replay maximum differences", deltas, flush=True)
    require(np.array_equal(pred, ref.score.to_numpy()) and np.array_equal(rank, ref["rank"].to_numpy()), "replay drift")
    path = out / "development.npz"
    # Slice before serialization. The scoring interface has no raw or evaluation path.
    with path.open("xb") as stream:
        np.savez_compressed(
            stream,
            flux=x[train],
            ivar=w[train],
            overlap=overlap[train],
            edges=edges,
            uid=ids[train],
            tile=frame.tile_id.to_numpy(dtype=str)[train],
            features=features[train],
        )
    with np.load(path, allow_pickle=False) as dev:
        require(
            len(dev["uid"]) == 576 and set(dev["uid"]) == set(ids[train]) and set(dev["uid"]).isdisjoint(ids[held]),
            "export",
        )
    save(
        out / "replay.json",
        dict(
            rows=len(ids),
            training=int(train.sum()),
            reference=int(held.sum()),
            deltas=deltas,
            mutation_rejected=True,
            holdout_exported=0,
            development_sha256=sha(path),
        ),
    )
