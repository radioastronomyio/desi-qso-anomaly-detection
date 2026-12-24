"""Inject four frozen perturbations into development copies only.

Work on the original rest-frame flux. The same host supplies both members
of every pair. The noise draw belongs to the host, never to the method.
"""

import json

import numpy as np

from .experiment import normalize
from .w2_design import design
from .w2_integrity import require, save, sha
from .w2_scores import apply, load_scores

FAMILIES = {
    "trough": (0.10, 0.25, 0.50),
    "emission": (0.15, 0.40, 0.80),
    "doublet": (0.20, 0.45, 0.75),
    "slope": (0.04, 0.10, 0.20),
}
CELLS = [(name, a) for name, levels in FAMILIES.items() for a in levels]


def profile(edges, name, valid):
    mid = (edges[1:] + edges[:-1]) / 2
    grid = edges[:-1, None] + np.diff(edges)[:, None] * (np.arange(32) + 0.5) / 32

    def line(c, s):
        return np.exp(-0.5 * ((grid - c) / s) ** 2).mean(axis=1)

    if name in ("trough", "emission"):
        c, s = (1508, 14) if name == "trough" else (1909, 12)
        return line(c, s), valid[:, abs(mid - c) <= 1.5 * s].any(1)
    if name == "doublet":
        centers = np.searchsorted(edges, [2796, 2803], side="right") - 1
        return line(2796, 1.6) + 0.7 * line(2803, 1.6), valid[:, centers].all(1)
    require(name == "slope", "family")
    return ((grid - 2500) / 1060).mean(1), valid[:, mid < 2500].any(1) & valid[:, mid > 2500].any(1)


def inject(x, valid, scale, name, shape, amplitude):
    change = amplitude * shape
    if name == "emission":
        y = x + scale[:, None] * change
    else:
        y = x * (1 + change if name == "slope" else 1 - change)
    return np.where(valid, y, x)


def perturb(x, w, draw):
    valid = np.isfinite(x) & np.isfinite(w) & (w > 0)
    noise = np.divide(draw, np.sqrt(np.where(valid, w, 1.0)), where=valid, out=np.zeros_like(x))
    return np.where(valid, x + noise, x), np.where(valid, w * 0.5, w)


def copies(data, models, groups, x, w, eligible):
    norm = normalize(x, w)
    ok = eligible & norm.included
    values = np.full((4, len(x)), np.nan)
    for model in models:
        idx = model["test"]
        idx = idx[ok[idx]]
        if not len(idx):
            continue
        values[:, idx], strata = apply(
            model, norm.flux[idx], norm.ivar[idx], data["overlap"][idx], data["features"][idx, 0]
        )
        require(np.array_equal(strata, groups[idx]), "stratum drift")
    require(np.isfinite(values[:, ok]).all(), "invalid copy")
    return values, ok


def recover(study):
    data, fold = design(study)
    clean, groups, models = load_scores(study)
    x, w, edges = data["flux"], data["ivar"], data["edges"]
    require(np.array_equal(edges, np.arange(1440, 3561, 4)), "grid")
    valid = np.isfinite(x) & (w > 0) & np.isfinite(w)
    active = np.stack([m["active"] for m in models])[fold]
    scale = np.array([np.median(row[mask]) for row, mask in zip(x, valid, strict=True)])
    noise = np.random.default_rng(20261006).standard_normal(x.shape)
    signals = np.full((2, len(CELLS), 4, len(x)), np.nan)
    sham = np.full((2, 4, len(x)), np.nan)
    eligible = np.zeros((2, len(CELLS), len(x)), bool)
    placement = np.zeros((len(CELLS), len(x)), bool)
    for mode in range(2):

        def vary(y):
            return perturb(y, w, noise) if mode == 0 else (y, w)

        zero, weights = vary(x)
        sham[mode], accepted = copies(data, models, groups, zero, weights, np.ones(len(x), bool))
        require(accepted.all(), "incomplete sham pool")
        if mode == 1:
            require(np.array_equal(sham[mode], clean[:4]), "native parity")
        for j, (name, level) in enumerate(CELLS):
            shape, supported = profile(edges, name, valid & active)
            placement[j] = supported
            if level == FAMILIES[name][0]:
                # Even unsupported hosts must be unchanged at zero.
                z, v = vary(inject(x, valid, scale, name, shape, 0.0))
                require(np.array_equal(z, zero, equal_nan=True) and np.array_equal(v, weights), "zero flux drift")
                score, _ = copies(data, models, groups, z, v, accepted)
                require(np.array_equal(score, sham[mode]), "zero score drift")
            y, v = vary(inject(x, valid, scale, name, shape, level))
            require(np.array_equal(v, weights), "noise mismatch")
            signals[mode, j], eligible[mode, j] = copies(data, models, groups, y, v, supported)
    path = study / "copies.npz"
    with path.open("xb") as f:
        np.savez_compressed(f, signals=signals, sham=sham, eligible=eligible, placement=placement)
    save(
        study / "copies.json",
        dict(
            scores=sha(study / "scores.json"),
            copies=sha(path),
            hosts=len(x),
            zero_checks=2 * len(FAMILIES) * len(x) * 4,
            native_exact=True,
        ),
    )


def load_copies(study):
    receipt = json.loads((study / "copies.json").read_text())
    require(
        sha(study / "scores.json") == receipt["scores"] and sha(study / "copies.npz") == receipt["copies"], "copy drift"
    )
    with np.load(study / "copies.npz") as z:
        return tuple(z[key] for key in ("signals", "sham", "eligible", "placement"))
