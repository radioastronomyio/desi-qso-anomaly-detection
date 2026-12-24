"""Generate the W2 trial without opening either candidate list. All draws use panel order."""

import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter1d

from .experiment import normalize
from .full_cache import arrays
from .full_fit import annotate, reference, score, scored
from .full_keys import CHANNELS, contract, digest, emit, profiles, root
from .full_manifest import eligible
from .spectral_loader import common_grid
from .w2_integrity import require, sha
from .w2_recovery import FAMILIES, inject, perturb, profile


def choose(df):
    rows = df.loc[(~df.history) & (df.reason == "ok")].copy()
    rows["hkey"] = rows.row_uid.map(lambda u: digest("dqad02-host-v1|" + u))
    candidates = rows.sort_values(["hkey", "row_uid"]).drop_duplicates("tile_id").copy()
    candidates["tkey"] = candidates.tile_id.map(lambda t: digest("dqad02-panel-v1|" + t))
    supply = candidates.groupby("fold").size()
    require(len(supply) == 5 and min(supply) >= 1152, "insufficient eligible fresh tiles")
    panel = candidates.sort_values(["fold", "tkey", "tile_id"]).groupby("fold").head(1152)
    require(len(panel) == panel.tile_id.nunique() == 5760 and not panel.prior.any(), "panel independence")
    return panel, supply


def signal(x, good, scale, p, amp):
    first = {"trough": 1508, "emission": 1909, "doublet": 2796}
    delta = 0 if p.family == "slope" else int(p.position_or_direction.split("/")[0]) - first[p.family]
    template, ok = profile(common_grid(1.5, 1.75) - delta, p.family, good)
    if p.profile == "smooth":

        def blur(v):
            return gaussian_filter1d(v, 3, axis=1, mode="nearest")

        cont = blur(np.where(good, x, 0.0)) / np.maximum(blur(good.astype(float)), 1.0e-12)
        return x - np.where(good, amp * template * cont, 0.0), ok
    return inject(x, good, scale, p.family, template, -amp if p.profile == "reverse" else amp), ok


def noisy(y, v, draw):
    q, w = perturb(y, v, draw)
    good = (v > 0) & np.isfinite(y)
    require(np.array_equal(w[good] * 2, v[good]) and np.array_equal(w > 0, good), "noise weights")
    return q, w


def trial(k):
    model, ref = reference(k)
    cfg = profiles()
    folder = root() / "panel"
    with np.load(folder / f"input{k}.npz") as a:
        x, v, m, draw, g, base = [a[key] for key in ["x", "v", "m", "draw", "g", "V0"]]
    good = (v > 0) & np.isfinite(x)
    norm = normalize(x, v)
    require(norm.included.all(), "invalid host")
    columns = ["V0", "Z"] + [prefix + c for c in CHANNELS for prefix in ["u", "n"]]
    result = []
    for mode in ["native", "added"]:
        sham, w = (x, v) if mode == "native" else noisy(x, v, draw)
        for p in cfg.itertuples():
            z, _ = signal(x, good, norm.scale, p, 0.0)
            zero, weight = (z, v) if mode == "native" else noisy(z, v, draw)
            require(np.array_equal(zero, sham, equal_nan=True) and np.array_equal(weight, w), "zero mismatch")
        baseline = None  # Filled by the zero-strength copy at the start of each mode.
        for cell in range(43):
            if cell == 0:
                y = sham
                placement = np.ones(len(x), bool)
            else:
                p = cfg.iloc[(cell - 1) // 3]
                amp = FAMILIES[p.family][(cell - 1) % 3]
                y, placement = signal(x, good, norm.scale, p, amp)
                if mode == "added":
                    y, current = noisy(y, v, draw)
                    require(np.array_equal(w, current), "stale noise")
            require(np.array_equal(y[~good], x[~good], equal_nan=True), "changed mask")
            use = np.flatnonzero(placement & normalize(y, w).included)
            raw, _ = score(model, y[use], w[use], m[use])
            ok = np.isfinite(raw.V0.to_numpy())
            require(not np.isinf(raw.V0).any(), "nonfinite score")
            take = use[ok]
            if cell == 0:
                require(len(take) == 1152, "incomplete sham")
                if mode == "native":
                    require(np.array_equal(raw.V0.to_numpy(), base), "clean drift")
            data = annotate(raw[ok].assign(group=g[take]), ref)[columns]
            # Invalid queries use a placeholder only in the dense matrix. Exclude them
            # from every outcome and keep the clean peer or sham in the reference.
            valid = np.zeros(1152, bool)
            valid[take] = True
            data.index = take
            data = data.reindex(range(1152))
            if cell:
                data = data.where(valid[:, None].repeat(len(columns), axis=1), baseline)
            else:
                baseline = data
            result.append(data.assign(placed=placement, ok=valid))
    output = folder / f"copies{k}.parquet"
    pd.concat(result, ignore_index=True).to_parquet(output, index=False)
    return sha(output)


def generate():
    config = contract()
    full = scored()
    a = arrays(eligible())
    panel, supply = choose(full)
    folder = root() / "panel"
    folder.mkdir()
    draws = np.random.default_rng(config["seeds"]["noise"]).normal(size=(5760, 530))
    panel[["target_id", "tile_id", "row_uid", "fold", "group", "snr"]].to_parquet(folder / "hosts.parquet")
    for k in range(5):
        p = panel[panel.fold == k]
        i = p.index
        np.savez(
            folder / f"input{k}.npz",
            x=a["flux"][i],
            v=a["ivar"][i],
            m=a["overlap"][i],
            draw=draws[k * 1152 : (k + 1) * 1152],
            g=p.group.values,
            V0=p.V0.values,
        )
    del a, full
    with ProcessPoolExecutor(5, mp_context=mp.get_context("spawn")) as pool:
        hashes = list(pool.map(trial, range(5)))
    emit(
        "panel.json",
        dict(
            hosts=len(panel),
            unique_tiles=panel.tile_id.nunique(),
            eligible=supply.tolist(),
            group_sizes=panel.groupby("group").size().tolist(),
            copies=hashes,
            host_sha=sha(folder / "hosts.parquet"),
            opportunities=5760 * 86,
        ),
    )
    print("Matched panel generated, 5760 hosts across 40 groups")


if __name__ == "__main__":
    generate()
