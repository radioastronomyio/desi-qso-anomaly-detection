"""Paired within-tile-panel ranks and literal roster checks, never reading survey candidates."""

import json
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .full_keys import contract, digest, emit, exact, root
from .w2_controls import pooled_median
from .w2_integrity import require, sha


def panels():
    folder = root() / "panel"
    p = json.loads((root() / "results/panel.json").read_text())
    require(sha(folder / "hosts.parquet") == p["host_sha"], "host order")
    return pd.read_parquet(folder / "hosts.parquet"), p


def ranks(ref, q, slots=7):
    # For each row of q compare each column with the other 143 hosts.
    a = np.sort(ref)
    lo = np.searchsorted(a, q, "left") - (ref < q)
    hi = np.searchsorted(a, q, "right") - (ref <= q)
    greater = len(ref) - 1 - hi
    require(((hi >= lo) & (lo >= 0) & (greater >= 0)).all(), "peer exclusion")
    return 50 * (lo + hi) / (len(ref) - 1), 100 * np.clip((slots - greater) / (hi - lo + 1), 0, 1)


def codes(values):
    return np.unique(values, return_inverse=True)[1].reshape(86, 144)


def dense(df, uids):
    v, b, _ = exact(df)
    v0, v, b, z = map(codes, [df.V0.values, v, b, df.Z.values])
    coded = []
    # Low integer code = higher priority. Include the query variants of each host
    # in this one ordering, then count only reference peers in a substitution.
    h = np.argsort(np.argsort([digest(x) + "|" + x for x in uids]))
    for keys in [(v0,), (v0, z, v), (v0, z, v, b)]:
        order = np.lexsort((np.tile(h, 86), *[-a.ravel() for a in keys]))
        coded.append(np.argsort(order).reshape(86, 144))
    return [v0, v, b], coded


def substitute(primary, total, ref, mode):
    """Query one host at a time using the other hosts' fixed orders."""
    out = np.empty((43, 144, 3, 5))
    hit = []
    for j in range(3):
        rank, prob = ranks(primary[j][ref], primary[j][mode])
        r = total[j][ref]
        q = total[j][mode]
        ahead = np.searchsorted(np.sort(r), q) - (r < q)
        hit.append(ahead)
        out[:, :, j, :4] = np.stack([rank, prob, 100 * (ahead < 7), 100 * (ahead < 9)], axis=2)
    # If outside the seven V3 picks, discount any better B candidates already
    # occupying those seven slots. A host cannot spend two slots.
    ix = np.arange(144)
    flat = np.argsort(total[1][ref])
    seven = np.stack([flat[flat != h][:7] for h in ix])
    skipped = (total[2][ref][seven][None, :, :] < total[2][mode][:, :, None]).sum(2)
    mix = (hit[1] < 7) | (hit[2] - skipped < 2)
    out[:, :, :, 4] = 100 * mix[:, :, None]
    for j in range(13):
        for h in ix:
            literal = []
            for m in range(3):
                keys = total[m][ref].copy()
                keys[h] = total[m][mode][j, h]
                order = np.argsort(keys)
                require(order[hit[m][j, h]] == h, "literal rank mismatch")
                literal.append(order[:9].tolist())
            v = literal[1][:7]
            roster = v + [i for i in literal[2] if i not in v][:2]
            require(len(set(roster)) == 9 and (h in roster) == mix[j, h], "literal mixed list")
    return out


def work(k):
    hosts, receipt = panels()
    host = hosts[hosts.fold == k]
    p = root() / "panel" / f"copies{k}.parquet"
    require(sha(p) == receipt["copies"][k], "copy drift")
    data = pd.read_parquet(p)
    results = []
    for i in range(8):
        pos = np.arange(i * 144, (i + 1) * 144)
        take = (np.arange(86)[:, None] * 1152 + pos).ravel()
        sub = data.iloc[take]
        prim, code = dense(sub, host.row_uid.iloc[pos])
        metrics = np.stack(
            [
                substitute(prim, code, 43, slice(43, None)),
                substitute(prim, code, 0, slice(43, None)),
                substitute(prim, code, 0, slice(0, 43)),
            ]
        )
        results.append(metrics)
    path = root() / "panel" / f"metrics{k}.npz"
    np.savez(
        path,
        raw=np.concatenate(results, axis=2),
        v0=data.V0.values.reshape(2, 43, -1),
        ok=data.ok.values.reshape(2, 43, -1),
        placed=data.placed.values.reshape(2, 43, -1),
    )
    return sha(path)


def get_metrics():
    files = [root() / "panel" / f"metrics{k}.npz" for k in range(5)]
    for p, pin in zip(files, json.loads((root() / "results/metrics.json").read_text())["sha"], strict=True):
        require(sha(p) == pin, "metric drift")
    blocks = []
    for p in files:
        with np.load(p) as part:
            blocks.append(dict(part))
    return [
        np.concatenate([b[key] for b in blocks], axis=axis)
        for key, axis in [("raw", 2), ("v0", 2), ("ok", 2), ("placed", 2)]
    ]


def one_perm(ref, signal, valid, rng):
    use = np.flatnonzero(valid)
    order = rng.permutation(144 + len(use))
    result = np.full((2, 144), np.nan)
    for j, query in enumerate([signal, ref]):
        values = np.r_[ref, query[use]][order]
        peers = values[:144]
        v = values[144:]
        keys = np.sort(peers)
        lo = np.searchsorted(keys, v) - (peers[use] < v)
        hi = np.searchsorted(keys, v, "right") - (peers[use] <= v)
        result[j, use] = 50 * (lo + hi) / 143
    return result


def control(data, ok, hosts):
    # Fixed C0 is independent of the candidate tables. Reuse each reassignment
    # for signal and sham to preserve their pairing.
    config = contract()
    seeds = config["seeds"]
    eligible = ok[1, 1:13]
    require(eligible.sum(1).min() > 0, "empty C0 cell")
    aux = []
    for trial in range(config["aux"] + 1):
        g = np.random.default_rng(seeds["clean"] + 100 * trial)
        r = np.concatenate([g.permutation(x) for x in data[0, 0].reshape(5, -1)])
        rho = spearmanr(r, hosts.snr.to_numpy()).statistic
        rng = np.random.default_rng(seeds["recovery"] + 100 * trial)
        pairs = np.empty((12, 2, 40, 144))
        for c in range(12):
            for group in range(40):
                ix = slice(144 * group, 144 * (group + 1))
                pairs[c, :, group] = one_perm(data[1, 0, ix], data[1, c + 1, ix], eligible[c, ix], rng)
        ranks_ = pairs.reshape(12, 2, -1)
        med = pooled_median(ranks_[:, 0][None], eligible, np.ones((1, 5760), int))[0]
        aux.append([rho, med, float(np.nanmean(ranks_[:, 0] - ranks_[:, 1]))])
    a = np.asarray(aux)
    require(np.isfinite(a).all(), "C0 finite")
    passed = (abs(a[:, 0]) <= 0.10) & (a[:, 1] >= 45) & (a[:, 1] <= 55)
    emit(
        "control.json",
        dict(
            primary=a[0],
            passed=bool(passed[0]),
            auxiliary_rate=passed[1:].mean(),
            draws=a,
            columns=["clean_rho", "recovery_median", "mean_paired_null_lift"],
        ),
    )
    print("C0 primary", a[0], passed[0])


def main():
    hosts, _ = panels()
    with ProcessPoolExecutor(5, mp_context=mp.get_context("spawn")) as pool:
        pins = list(pool.map(work, range(5)))
    emit("metrics.json", dict(sha=pins, literal_rosters=3 * 13 * 5760))
    raw, data, ok, placed = get_metrics()
    require((ok[:, 0]).all() and np.isfinite(raw).all(), "unusable sham")
    print("literal sorts passed", 3 * 13 * 5760)
    control(data, ok, hosts)


if __name__ == "__main__":
    main()
