"""W2 recovery estimates conditional on the fitted development folds.

Run with python -m dqad_audit.w2_statistics --study DIRECTORY. Every
resample has one shared vector of host multiplicities. Only aggregates
and integrity receipts are returned to the authoring machine.
"""

import argparse
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

from .w2_controls import control, mix, peers, pooled_median
from .w2_design import design
from .w2_integrity import require, save, sha
from .w2_recovery import CELLS, FAMILIES, load_copies
from .w2_scores import load_scores

METHODS = ("V0", "V1", "V2", "V3", "C0")
SCENARIOS = ("matched", "added_clean", "native")
STRATA = ("low", "middle", "high")


def bootstrap(tiles, fold, draws=2000):
    rng = np.random.default_rng(20261012)
    weights = np.ones((draws + 1, len(fold)), dtype=np.int16)
    for k in range(4):
        idx = np.flatnonzero(fold == k)
        ids, inv = np.unique(tiles[idx], return_inverse=True)
        n = len(ids)
        freq = rng.multinomial(n, np.full(n, 1 / n), size=draws)
        weights[1:, idx] = freq[:, inv]
    return weights


def associations(scores, features, weights):
    # Expand whole tile draws so tied observations take the correct midrank.
    data = np.vstack([scores, features.T])
    out = np.empty((len(scores), features.shape[1], len(weights)))
    for i, w in enumerate(weights):
        r = rankdata(np.repeat(data, w, axis=1), axis=1)
        r -= r.mean(axis=1, keepdims=True)
        with np.errstate(invalid="ignore", divide="ignore"):
            r /= np.linalg.norm(r, axis=1, keepdims=True)
        out[:, :, i] = r[: len(scores)] @ r[len(scores) :].T
    return out


def interval(x):
    # Entry 0 is the observed sample, not a bootstrap replicate.
    require(np.isfinite(x[0]), "undefined point estimate")
    vals = x[1:][np.isfinite(x[1:])]
    require(len(vals) > 0, "no defined replicates")
    lo, hi = np.percentile(vals, [2.5, 97.5], method="linear")
    return [float(x[0]), float(lo), float(hi), int(len(x) - 1 - len(vals))]


def mean_rank(values, weights, mask):
    denom = weights[:, mask].sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (weights[:, mask] * values[:, mask]).sum(1) / denom


def swaps(tiles, deltas, ok):
    # Each observed lift is a weighted sum of tile contributions.
    ids, index = np.unique(tiles, return_inverse=True)
    signs = np.random.default_rng(20261011).choice([-1, 1], size=(999, len(ids)))
    coeff = np.where(ok[None], deltas, 0.0) / ok.sum(1)[None, :, None] / len(ok)
    per_tile = np.stack([np.bincount(index, weights=v) for v in coeff.sum(1)])
    return per_tile.sum(1), per_tile @ signs.T


def summarize(est, counts):
    """One row per method and group, plus paired high-minus-low contrasts."""
    rows = {}
    lift = est[:, :, 0] - est[:, :, 1]
    gaps = lift[:, 2] - lift[:, 0]
    for m, name in enumerate(METHODS):
        row = {}
        for g, label in enumerate(STRATA):
            row[label] = dict(
                n=int(counts[g]),
                signal=interval(est[m, g, 0]),
                sham=interval(est[m, g, 1]),
                lift=interval(lift[m, g]),
                change=interval(lift[m, g] - lift[0, g]),
            )
        row.update(gap=interval(gaps[m]), absolute_change=interval(abs(gaps[m]) - abs(gaps[0])))
        rows[name] = row
    return rows


def scenario(s, fold, groups, weights, ref, signal, sham, ok, placement, draw):
    """Recompute ranks in each draw, including the C0 shuffled reference."""
    estimates = np.empty((len(CELLS), 5, 3, 2, len(weights)))
    delta = np.empty((5, len(CELLS), len(fold)))
    counts = np.empty((len(CELLS), 3), int)
    c0 = np.empty((len(weights), len(CELLS), len(fold))) if s == 0 else None
    zero = {}
    overall = np.zeros((5, len(weights)))
    # At zero use identical copies and the same random assignment for C0.
    null = mix(fold, ref[0], sham[[0]], sham[0], np.ones((1, len(fold)), bool), 20261008 + s)[0]
    require(np.array_equal(null[0], null[1]), "C0 zero mismatch")
    masks = [groups == g for g in range(3)]
    for m, key in enumerate(METHODS):
        ranks = peers(fold, ref[m], sham[m], weights) if m < 4 else peers(fold, *null[0], weights)
        avg = mean_rank(ranks, weights, np.ones(len(fold), bool))
        zero[key] = dict(
            mean=interval(avg),
            shifted=not bool(45 <= avg[0] <= 55),
            groups=[interval(mean_rank(ranks, weights, mask)) for mask in masks],
        )
        for c in range(len(CELLS)):
            if m == 4:
                a = peers(fold, *draw[c, 0], weights)
                b = peers(fold, *draw[c, 1], weights)
                if s == 0:
                    c0[:, c] = a
            else:
                a = peers(fold, ref[m], signal[c, m], weights)
                b = ranks
            delta[m, c] = a[0] - b[0]
            if s == 0:
                overall[m] += mean_rank(a - b, weights, ok[c]) / len(CELLS)
            for g, group in enumerate(masks):
                use = group & ok[c]
                counts[c, g] = use.sum()
                estimates[c, m, g, 0] = mean_rank(a, weights, use)
                estimates[c, m, g, 1] = mean_rank(b, weights, use)

    cells = {}
    for c, (family, level) in enumerate(CELLS):
        cells[f"{family}-{level:.2f}"] = dict(
            eligible=int(ok[c].sum()),
            unsupported=int((~placement[c]).sum()),
            normalization=int((placement[c] & ~ok[c]).sum()),
            rows=summarize(estimates[c], counts[c]),
        )
    families = {}
    for name in FAMILIES:
        idx = [j for j, (family, _) in enumerate(CELLS) if family == name]
        families[name] = summarize(estimates[idx].mean(0), counts[idx].sum(0))
    pooled = summarize(estimates.mean(0), counts.sum(0))
    result = dict(zero=zero, cells=cells, pooled=pooled, families=families)
    if s == 0:
        result["control_median"] = interval(pooled_median(c0, ok, weights))
    return result, delta, overall


def analyze(study):
    data, fold = design(study)
    clean, groups, models = load_scores(study)
    signals, shams, eligible, placement = load_copies(study)
    first, pairs = control(study, fold, data["features"][:, 0], clean, signals[0, :, 0], shams[0, 0], eligible[0])
    print("Frozen C0 passed. Starting resampling.", flush=True)
    null = np.array(pairs[1:])
    passes = (abs(null[:, 0]) <= 0.1) & (null[:, 1] >= 45) & (null[:, 1] <= 55)
    weights = bootstrap(data["tile"], fold)
    assoc = associations(clean, data["features"], weights)
    require(np.isclose(assoc[4, 0, 0], pairs[0][0]), "clean control mismatch")
    results = dict(
        permutations=dict(
            primary=pairs[0], minima=null.min(0).tolist(), maxima=null.max(0).tolist(), passed=int(passes.sum())
        ),
        groups=np.bincount(groups).tolist(),
        calibration=[
            dict(
                f=float(z["f"]),
                edges=z["edges"].tolist(),
                active=int(z["active"].sum()),
                support_min=int(z["support"].min()),
                s2_quartiles=np.quantile(z["s2"], [0.25, 0.5, 0.75]).tolist(),
                calibration_counts=[len(z[f"ref{g}"]) for g in range(3)],
            )
            for z in models
        ],
    )
    results["correlations"] = {
        key: dict(
            snr=interval(assoc[m, 0]),
            masked=interval(assoc[m, 1]),
            zero_ivar=interval(assoc[m, 2]),
            absolute_change=interval(abs(assoc[m, 0]) - abs(assoc[0, 0])),
        )
        for m, key in enumerate(METHODS)
    }
    for s, condition in enumerate(SCENARIOS):
        mode = int(s == 2)
        ref = shams[0] if s == 0 else clean[:4]
        ok = eligible[mode]
        sig = signals[mode]
        sham = shams[mode]
        draw = first if s == 0 else mix(fold, ref[0], sig[:, 0], sham[0], ok, 20261008 + s)
        table, delta, overall = scenario(s, fold, groups, weights, ref, sig, sham, ok, placement, draw)
        if s == 0:
            require(np.isclose(table["control_median"][0], pairs[0][1]), "recovery control mismatch")
            observed, dist = swaps(data["tile"], delta, ok)
            p = (1 + (abs(dist) >= abs(observed[:, None])).sum(1)) / 1000
            save(
                study / "swaps.json",
                dict(methods=METHODS, observed=observed.tolist(), draws=dist.T.tolist(), tail=p.tolist()),
            )
            table["swaps"] = {}
            for m, key in enumerate(METHODS):
                # Reuse the same reference ranks for conditional inference.
                values = overall[m]
                require(np.isclose(observed[m], values[0]), "tile contrast mismatch")
                table["swaps"][key] = dict(lift=interval(values), tail=float(p[m]))
        results[condition] = table
        print("Finished", condition, flush=True)
    results["digests"] = {p: sha(study / p) for p in ("copies.json", "primary.json", "permutations.json", "swaps.json")}
    save(study / "analysis.json", results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, required=True)
    analyze(parser.parse_args().study)
