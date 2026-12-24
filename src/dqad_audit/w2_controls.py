"""W2 seeded label controls and host-excluding, weighted peer ranks."""

import numpy as np
from scipy.stats import spearmanr

from .w2_integrity import require, save
from .w2_scores import permute_clean


def mix(fold, ref, signal, sham, eligible, seed):
    """Shuffle pooled labels with one mapping per cell and fold for both arms.

    Returns (cell, arm, role, host), arms signal/sham, roles reference/query.
    Hosts missing a placement can still act as references.
    """
    rng = np.random.default_rng(seed)
    mixed = np.full((len(signal), 2, 2, len(fold)), np.nan)
    for c in range(len(signal)):
        for k in range(4):
            all_rows = np.flatnonzero(fold == k)
            use = all_rows[eligible[c, all_rows]]
            count = len(all_rows)
            order = rng.permutation(count + len(use))
            for arm, values in enumerate((signal[c], sham)):
                pooled = np.concatenate([ref[all_rows], values[use]])[order]
                mixed[c, arm, 0, all_rows] = pooled[:count]
                mixed[c, arm, 1, use] = pooled[count:]
    return mixed


def peers(fold, ref, query, weights):
    """Weighted midrank against other rows of the fold, including tied peers."""
    result = np.full(weights.shape, np.nan)
    for k in range(4):
        i = np.flatnonzero(fold == k)
        if not len(i):
            continue
        order = np.argsort(ref[i])
        sorted_ref = ref[i[order]]
        w = weights[:, i]
        prefix = np.zeros((len(w), len(i) + 1), dtype=np.int32)
        np.cumsum(w[:, order], axis=1, dtype=np.int32, out=prefix[:, 1:])
        left = np.searchsorted(sorted_ref, query[i], "left")
        right = np.searchsorted(sorted_ref, query[i], "right")
        own = (query[i] > ref[i]).astype(int) + (query[i] >= ref[i])
        den = prefix[:, [-1]] - w
        with np.errstate(invalid="ignore", divide="ignore"):
            result[:, i] = 50.0 * (prefix[:, left] + prefix[:, right] - own * w) / den
    result[:, ~np.isfinite(query)] = np.nan
    return result


def pooled_median(ranks, ok, weights):
    """Equal cell weight with equal mass per eligible host occurrence inside each."""
    out = np.empty(len(weights))
    for j, (rank, w) in enumerate(zip(ranks, weights, strict=True)):
        mass = ok * w
        total = mass.sum(axis=1, keepdims=True)
        if np.any(total == 0):
            out[j] = np.nan
            continue
        use = mass > 0
        p = rank[use]
        order = np.argsort(p)
        cumulative = np.cumsum((mass / total)[use][order])
        # Bound roundoff when the middle falls between two mass points.
        mid = len(ok) / 2
        a, b = np.searchsorted(cumulative, [mid - 1.0e-10, mid + 1.0e-10])
        out[j] = (p[order[a]] + p[order[b]]) / 2
    return out


def guard(rho, median):
    require(abs(rho) <= 0.10 and 45 <= median <= 55, "frozen C0 failed, stop")


def control(study, fold, snr, scores, signal, sham, eligible):
    pairs = []
    unit = np.ones((1, len(fold)), dtype=int)
    for t in range(1000):
        clean = permute_clean(scores[0], fold, 20261007 + 100 * t)
        if not t:
            require(np.array_equal(clean, scores[4]), "clean control drift")
        rho = float(spearmanr(clean, snr).statistic)
        draw = mix(fold, sham, signal, sham, eligible, 20261008 + 100 * t)
        ranks = np.stack([peers(fold, *arms[0], unit) for arms in draw], axis=1)
        m = float(pooled_median(ranks, eligible, unit)[0])
        pairs.append([rho, m])
        if not t:
            save(study / "primary.json", dict(rho=rho, median=m))
            guard(rho, m)
            primary = draw
    save(study / "permutations.json", dict(columns=["rho", "median"], primary=pairs[0], auxiliary=pairs[1:]))
    return primary, pairs
