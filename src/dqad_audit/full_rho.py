"""Whole-tile uncertainty for nuisance correlations. Multiplicity changes every midrank."""

import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from .full_fit import scored
from .full_keys import contract, emit, exact, root
from .w2_integrity import require


def plan(x):
    order = np.argsort(x)
    starts = np.r_[0, np.flatnonzero(np.diff(x[order])) + 1]
    return order, starts, np.diff(np.r_[starts, len(order)])


def corr(z):
    with np.errstate(invalid="ignore", divide="ignore"):
        a = z / np.linalg.norm(z, axis=1)[:, None]
        return a[:3] @ a[3:].T


def weighted(keys, w):
    z = np.empty((len(keys), len(w)))
    for j, (order, start, count) in enumerate(keys):
        mass = np.add.reduceat(w[order], start)
        z[j, order] = np.repeat(np.cumsum(mass) - 0.5 * mass - 0.5 * w.sum(), count)
    z *= np.sqrt(w)
    return corr(z)


def expanded(x, w):
    values = np.repeat(x, w, axis=1)
    return corr(rankdata(values, axis=1) - (values.shape[1] + 1) / 2)


def evaluate(job):
    name, x, tiles, draws = job
    keys = list(map(plan, x))
    points = expanded(x, np.ones(len(tiles), int))

    def weights(i):
        return draws[i, tiles].astype(int)

    fast = True
    for i in [0, 511, 1999]:
        w = weights(i)
        fast &= np.allclose(weighted(keys, w), expanded(x, w), rtol=0, atol=1e-11, equal_nan=True)
    obs = []
    for j in range(2000):
        w = weights(j)
        obs.append(weighted(keys, w) if fast else expanded(x, w))
    stack = np.array(obs)

    def summary(k, ref=None):
        pt, bs = points[k], stack[:, k]
        if ref is not None:
            pt = np.abs(pt) - np.abs(points[ref])
            bs = np.abs(bs) - np.abs(stack[:, ref])
        return dict(rho=pt, ci=np.nanquantile(bs, [0.025, 0.975], axis=0), undefined=np.isnan(bs).sum(axis=0))

    return name, dict(
        n=x.shape[1],
        fast=fast,
        V0=summary(0),
        V3=summary(1),
        B=summary(2),
        V3_abs_minus_V0=summary(1, 0),
        B_abs_minus_V0=summary(2, 0),
        B_abs_minus_V3=summary(2, 1),
    )


def main():
    df = scored()
    df = df[df.reason == "ok"].copy()
    names = ["snr", "mask", "zero", "z"]
    v, b, _ = exact(df)
    x = np.stack(
        [df.V0, np.unique(v, return_inverse=True)[1], np.unique(b, return_inverse=True)[1], *(df[j] for j in names)]
    ).astype(float)
    require(np.isfinite(x).all(), "missing nuisance")
    codes, ids = pd.factorize(df.tile_id, sort=True)
    rng = np.random.default_rng(contract()["seeds"]["tiles"])
    draws = np.zeros((2000, len(ids)), dtype=np.int16)
    pools = [np.unique(codes[ix]) for ix in df.groupby(["fold", "history"], sort=True).indices.values()]
    require(sum(map(len, pools)) == len(ids), "split bootstrap tile")
    for draw in draws:
        for pool in pools:
            draw[pool] = np.bincount(rng.integers(0, len(pool), len(pool)), minlength=len(pool))
    np.save(root() / "tile_draws.npy", draws)
    jobs = []
    for parent, ok in [("scored", np.ones(len(df), bool)), ("discovery", ~df.prior.values)]:
        for exposure, select in [
            ("both", ok),
            ("fresh", ok & ~df.history.values),
            ("previous", ok & df.history.values),
        ]:
            for third in [-1, 0, 1, 2]:
                if parent == "scored" and exposure == "fresh":
                    continue
                ix = select if third < 0 else (select & (df.group.values == third))
                jobs.append((f"{parent}_{exposure}_{third}", np.ascontiguousarray(x[:, ix]), codes[ix], draws))
    # Largest subsets first to balance the six bounded single-thread processes.
    with ProcessPoolExecutor(6, mp_context=mp.get_context("spawn")) as pool:
        results = dict(pool.map(evaluate, sorted(jobs, key=lambda j: -len(j[2]))))
    for third in [-1, 0, 1, 2]:
        results[f"scored_fresh_{third}"] = results[f"discovery_fresh_{third}"]
    emit("rho.json", dict(names=names, draws=2000, results=results))
    print("correlations done", len(results), "slices")


if __name__ == "__main__":
    main()
