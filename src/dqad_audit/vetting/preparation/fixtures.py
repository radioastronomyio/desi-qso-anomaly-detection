#!/usr/bin/env python3
# Script Name  : fixtures.py
# Description  : DESI QSO 06 invented Order A rehearsal
# Repository   : desi-qso-anomaly-detection
# Author       : GPT-6 (Codex) for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the preparation README.
"""Produce an in-memory analogue of the Spec 02 writers, with no input path."""

import hashlib
import io
import json
from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

from ... import full_fit, full_injections, full_keys, full_manifest
from ...experiment import Baseline, normalize
from ..signals import WAVE


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pack(**values):
    buf = io.BytesIO()
    np.savez(buf, **values)
    return buf.getvalue()


def unpack(raw):
    with np.load(io.BytesIO(raw), allow_pickle=False) as file:
        return dict(file)


@dataclass(frozen=True)
class Invented:
    files: dict
    anchor: str


def census(files):
    # 6,875 fresh files, 745 admitted prior rows and mixed history pages.
    i = np.arange(144523)
    history = i >= 110000
    tile = np.where(history, 7000 + (i - 110000) // 48, i // 16)
    offset = np.where(history, (i - 110000) % 48, i % 16)
    names = [f"fiction-{j:05}" for j in tile]
    uid = [f"{name}:{j}" for name, j in zip(names, offset, strict=True)]
    manifest = pd.DataFrame(
        dict(tile_id=names, row_uid=uid, target_id=-1 - i, array_length=7927, z=1.5 + (i % 239) / 1000)
    )
    sizes = manifest.groupby("tile_id").size().rename("n_rows_actual").reset_index()
    sizes["path"] = "invented/" + sizes.tile_id + ".parquet"
    sizes["size_bytes"] = sizes.n_rows_actual * 100
    files["objects.parquet"] = manifest.to_parquet(index=False)
    files["files.parquet"] = sizes.to_parquet(index=False)
    files["provenance.json"] = encode({"source": "invented", "rows": len(i)})
    files["corpus.tsv"] = sizes.to_csv(index=False, sep="\t").encode()
    # One historical selection in every such tile. The remainder represents
    # invented objects in other windows. Never infer history from a numeric ID.
    prior = np.r_[np.arange(110000, 144523, 48), np.arange(110001, 110001 + 25 * 48, 48)]
    check(len(prior) == 745, "fixture prior count")
    held = np.arange(110002, 110002 + 192 * 48, 48)
    for window, idx in (("W1", []), ("W2", np.r_[prior[:576], held]), ("W3", prior[576:])):
        keys = manifest.iloc[idx][["tile_id", "row_uid", "target_id"]]
        other = np.arange(768 - len(keys))
        filler = pd.DataFrame(
            dict(
                tile_id=window + "-outside",
                row_uid=[f"{window}-outside:{n}" for n in other],
                target_id=other + int(window[-1]) * 1000,
            )
        )
        chosen = pd.concat([keys, filler], ignore_index=True)
        chosen["split"] = np.where(np.arange(768) < 576, "train", "holdout")
        files[window + "-selection.csv"] = chosen.to_csv(index=False).encode()
    # Original inventory includes the three selection files and 43 inert bytestrings.
    names = [f"W{k}-selection.csv" for k in (1, 2, 3)]
    for j in range(43):
        names.append(f"old/{j}")
        files[names[-1]] = encode(["invented", j])
    files["inventory.json"] = encode(
        {name: dict(bytes=len(files[name]), mtime_ns=j, sha256=digest(files[name])) for j, name in enumerate(names)}
    )
    x = manifest.drop(held).merge(sizes, on="tile_id", validate="m:1")
    x["offset"] = x.row_uid.str.split(":").str[-1].astype(int)
    x["history"] = x.target_id < -110000
    x["prior"] = x.target_id.isin(manifest.target_id.iloc[prior])
    x["fold"] = x.tile_id.str[-5:].astype(int) % 5
    x["tile_hash"] = x.tile_id.map(full_keys.digest)
    x = x.sort_values(["tile_hash", "tile_id", "offset"]).reset_index(drop=True)
    x["snr_proxy"] = 8 + (np.arange(len(x)) * 71 % 24001) / 1000
    x["masked_fraction"] = 0.0
    x["ivar_zero_frac"] = 0.0
    return x


def grid(x):
    # Correlated T and E sidebands keep incidental high B scores away from
    # the engineered boundary cases. Every ordinary spectrum has its own phase.
    n = len(x)
    j = np.arange(n)
    f = np.empty((n, 530))
    for section in np.array_split(j, 72):
        u = section[:, None]
        f[section] = (
            1 + 0.018 * np.sin(WAVE * (0.004 + (u % 41) / 7000) + u * 0.419) + 0.009 * np.cos(0.281 * WAVE + u * 0.203)
        )
    t = 0.04 * np.sin(j * 0.517)
    for lo, hi in full_fit.BANDS[:6]:
        f[:, (WAVE >= lo) & (WAVE < hi)] = (1 + t[:, None]) if lo in (1480, 1888) else 1.0
    # This is a construction, not a selection from a population. All special
    # rows evaluate in fold zero. Sixty-six of the first 100 are history.
    fresh = np.flatnonzero((x.fold == 0) & ~x.history)
    old = np.flatnonzero((x.fold == 0) & x.history & ~x.prior)
    special = np.r_[old[:66], fresh[:1780]]
    x.loc[special, "snr_proxy"] = 20.0
    high = np.r_[special[66:69], special[1000:1097]]
    medium = np.r_[special[100:251], special[1097:]]
    low = np.setdiff1d(special, np.r_[high, medium])
    for ix, direction in ((high, 1), (medium, 1), (low, -1)):
        for band, sign in ((0, -1), (3, 1), (6, -1), (9, 1)):
            lo, hi = full_fit.BANDS[band]
            f[np.ix_(ix, (WAVE >= lo) & (WAVE < hi))] = 1 + 0.25 * direction * sign
    f[np.ix_(medium, (WAVE >= 2788) & (WAVE < 2812))] = 1.25
    f[special, 230] = np.repeat([80.0, 40.0, 15.0], [100, 900, 846])
    w = np.broadcast_to(x.snr_proxy.to_numpy()[:, None] ** 2, f.shape).copy()
    w[j, 300 + (j % 200)] = 0
    w[old[-38:]] = 0
    x.loc[w[:, 0] == 0, "ivar_zero_frac"] = 1.0
    return f, w, np.zeros_like(f, bool)


def basis(k, n):
    # Known fixed orthonormal axes, deliberately different by rotation.
    return Baseline(
        np.ones(530, bool), np.full(530, 1.0 + 0.0005 * k), np.eye(8, 530, k=260 + k), np.ones(530), np.ones(8), n
    )


def fitted(files, x, f, w, m):
    rows = x.copy()
    rows["snr"] = rows.snr_proxy
    rows["mask"] = rows.masked_fraction
    rows["zero"] = rows.ivar_zero_frac
    rows["group"] = -1
    for part in np.array_split(np.arange(len(x)), 72):
        norm = normalize(f[part], w[part])
        rows.loc[part, "valid_fraction"] = norm.valid_fraction
        rows.loc[part, "median"] = norm.scale
    valid = rows.valid_fraction.to_numpy() >= 0.8
    rows["reason"] = np.where(valid, "ok", "coverage")
    blocks = []
    for k in range(5):
        fit, cal, test = full_manifest.roles(x, k)
        files[f"roles{k}.npz"] = pack(fit=fit, cal=cal, test=test)
        training = fit[valid[fit]]
        model = basis(k, len(training))
        edges = np.quantile(rows.snr.to_numpy()[training], [1 / 3, 2 / 3])
        groups = np.searchsorted(edges, rows.snr, side="right")
        rows.loc[test, "group"] = groups[test]
        for role, idx in (("cal", cal), ("test", test)):
            use = idx[valid[idx]]
            scored = pd.concat([full_fit.score(model, f[p], w[p], m[p])[0] for p in np.array_split(use, 10)])
            scored.index = use
            scored["group"] = groups[use]
            if role == "cal":
                refs = {
                    c + str(g): np.sort(scored.loc[scored.group == g, "V0" if c == "V" else c].dropna().to_numpy())
                    for c in full_keys.CHANNELS
                    for g in range(3)
                }
                files[f"model{k}.npz"] = pack(
                    **asdict(model),
                    **refs,
                    edges=edges,
                    training=training,
                    training_ids=x.target_id.to_numpy()[training],
                    cal=use,
                    eval=test,
                )
                files[f"cal{k}.parquet"] = full_fit.annotate(scored, refs).to_parquet()
            else:
                blocks.append(
                    full_fit.annotate(scored, refs)
                    .drop(columns="group")
                    .assign(model_digest=digest(files[f"model{k}.npz"]))
                )
    return rows.join(pd.concat(blocks, verify_integrity=True))


def lists(disc, order):
    a, b = order["V3"], order["B"]
    chosen, _ = full_keys.supplement(a, b)
    return {
        key: disc.target_id.to_numpy()[ix].tolist()
        for key, ix in (("v3", a[:125]), ("blend", b[:125]), ("mixed", chosen))
    }


def generate():
    files = {}
    x = census(files)
    f, w, m = grid(x)
    files["eligible.parquet"] = x.to_parquet(index=False)
    shards = []
    for j, p in enumerate(np.array_split(np.arange(len(x)), 72)):
        name = f"shard{j:03}.npz"
        norm = normalize(f[p], w[p])
        data = pack(
            index=p,
            flux=f[p],
            ivar=w[p],
            overlap=m[p],
            sig=np.full(len(p), ""),
            diag=x.loc[p, ["snr_proxy", "masked_fraction", "ivar_zero_frac"]].to_numpy(),
            included=norm.included,
            coverage=norm.valid_fraction,
            median=norm.scale,
        )
        files["cache/" + name] = data
        shards.append(
            dict(rows=len(p), ids=full_keys.digest("\n".join(x.row_uid.iloc[p])), file=name, digest=digest(data))
        )
    files["cache.json"] = encode(dict(shards=shards, route="invented"))
    full = fitted(files, x, f, w, m)
    files["scored.parquet"] = full.to_parquet(index=False)
    disc = full.loc[(full.reason == "ok") & ~full.prior].copy()
    for c in full_keys.CHANNELS:
        for q in ("u", "n"):
            disc[q + c] = disc[q + c].astype("int64")
    order = full_keys.orders(disc)
    for name, idx in order.items():
        disc["rank_" + name] = np.argsort(idx) + 1
    files["discovery.parquet"] = disc.to_parquet()
    files["lists.json"] = encode(lists(disc, order))
    for cut in (100, 1000):
        a, b = disc.rank_V3 <= cut, disc.rank_B <= cut
        sub = disc.assign(category=np.select([a & b, a], ["shared", "V3"], "B")).loc[a | b]
        files[f"union{cut}.parquet"] = sub.to_parquet()
    panel, _ = full_injections.choose(full)
    hosts = panel[["target_id", "tile_id", "row_uid", "fold", "group", "snr"]]
    files["panel/hosts.parquet"] = hosts.to_parquet()
    files["panel.json"] = encode(dict(host_sha=digest(files["panel/hosts.parquet"]), hosts=len(hosts)))
    files["close.json"] = encode(dict(files={n: digest(v) for n, v in files.items() if "/" not in n}))
    sums = encode({n: digest(files[n]) for n in ("close.json", "cache.json", "panel.json")})
    files["SHA256SUMS"] = sums
    return Invented(files, digest(sums))
