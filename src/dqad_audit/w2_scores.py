"""W2 nested cross-fitting. Calibration never uses an outer evaluation tile.

The same projection serves all scorers. Persist only numeric arrays and
training identities in the ML01 study, with aggregate digests for readback.
"""

import json

import numpy as np

from .experiment import Baseline, fit_baseline, normalize, score_baseline
from .w2_design import design, separated
from .w2_integrity import require, save, sha


def project(model, x, w, overlap):
    ans = score_baseline(model, x, w, overlap)
    pred = ans["reconstruction"]
    valid = np.isfinite(pred) & (w > 0) & np.isfinite(x)
    error = np.where(valid, (x - pred) ** 2, 0.0)
    original = (error * np.where(valid, w, 0.0)).sum(1) / valid.sum(1)
    require(np.allclose(original, ans["score"], atol=1e-12, rtol=1e-12), "V0 formula drift")
    return ans["score"], pred, error, valid


def floors(pred, error, weight, valid):
    # Estimate physical residual variance in normalized-flux units.
    v = np.divide(1.0, weight, out=np.zeros_like(weight), where=valid)
    excess = np.where(valid, error - v, 0.0)
    predictor = np.where(valid, pred**2, 0.0)
    denom = np.sum(predictor**2)
    require(denom > 0, "unidentifiable floor")
    f = np.sqrt(max(0.0, np.sum(predictor * excess) / denom))
    support = valid.sum(0)
    pooled = excess.sum() / support.sum()
    by_bin = np.where(support >= 32, excess.sum(0) / np.maximum(support, 1), pooled)
    return f, np.maximum(0.0, by_bin), support


def fit_partition(data, norm, fit, test):
    # A tile can supply one or several spectra. Test membership by tile.
    separated(data["tile"], fit, test)
    return fit_baseline(norm.flux[fit], norm.ivar[fit], components=8)


def calibrate(data, norm, fold, k):
    snr = data["features"][:, 0]
    fit = np.flatnonzero(fold != k)
    test = np.flatnonzero(fold == k)
    outer = fit_partition(data, norm, fit, test)
    spec = {name: getattr(outer, name) for name in vars(outer)}
    spec.update(fit=fit, test=test)
    preds = np.full_like(norm.flux, np.nan)
    raw = np.full(len(fold), np.nan)
    for j in range(4):
        if j == k:
            continue
        train = fit[fold[fit] != j]
        val = fit[fold[fit] == j]
        inner = fit_partition(data, norm, train, val)
        for name, a in vars(inner).items():
            spec[f"inner{j}_{name}"] = a
        spec[f"inner{j}_train"] = train
        spec[f"inner{j}_val"] = val
        raw[val], preds[val], _, _ = project(inner, norm.flux[val], norm.ivar[val], data["overlap"][val])
    require(np.isfinite(raw[fit]).all() and np.isnan(raw[test]).all(), "inner coverage")
    pred = preds[fit]
    ivar = norm.ivar[fit]
    good = np.isfinite(pred) & (ivar > 0)
    f, s2, count = floors(pred, (norm.flux[fit] - pred) ** 2, ivar, good)
    edges = np.quantile(snr[fit], [1 / 3, 2 / 3])
    groups = np.searchsorted(edges, snr[fit], side="right")
    spec.update(f=f, s2=s2, support=count, edges=edges, inner_scores=raw[fit])
    for g in range(3):
        ref = np.sort(raw[fit][groups == g])
        require(len(ref) >= 32, "sparse SNR group")
        spec[f"ref{g}"] = ref
    return spec


def midcdf(ref, values):
    return (np.searchsorted(ref, values, side="left") + np.searchsorted(ref, values, side="right")) / (2 * len(ref))


def apply(spec, x, w, overlap, snr):
    """Return all four scores for copies of the same hosts."""
    model = Baseline(**{n: spec[n] for n in Baseline.__annotations__})
    v0, pred, squared, good = project(model, x, w, overlap)
    variance = np.divide(1.0, w, out=np.ones_like(w), where=good)

    def weighted(extra):
        return np.divide(squared, variance + extra, out=np.zeros_like(w), where=good).sum(1) / good.sum(1)

    group = np.searchsorted(spec["edges"], snr, side="right")
    v3 = np.empty_like(v0)
    for g in range(3):
        sel = group == g
        v3[sel] = midcdf(spec[f"ref{g}"], v0[sel])
    values = np.stack([v0, weighted((spec["f"] * pred) ** 2), weighted(spec["s2"]), v3])
    require(np.isfinite(values).all(), "nonfinite comparison")
    return values, group


def permute_clean(values, fold, seed):
    rng = np.random.default_rng(seed)
    result = values.copy()
    for k in range(4):
        sel = fold == k
        result[sel] = rng.permutation(values[sel])
    return result


def score(study):
    data, fold = design(study)
    require(np.isfinite(data["features"]).all(), "invalid covariates")
    norm = normalize(data["flux"], data["ivar"])
    require(norm.included.all(), "normalization")
    scores = np.full((5, len(fold)), np.nan)
    groups = np.full(len(fold), -1)
    files = {}
    for k in range(4):
        spec = calibrate(data, norm, fold, k)
        idx = spec["test"]
        scores[:4, idx], groups[idx] = apply(
            spec, norm.flux[idx], norm.ivar[idx], data["overlap"][idx], data["features"][idx, 0]
        )
        path = study / f"fit{k}.npz"
        with path.open("xb") as f:
            np.savez_compressed(f, **spec)
        files[path.name] = sha(path)
    scores[4] = permute_clean(scores[0], fold, 20261007)
    require(np.isfinite(scores).all() and (groups >= 0).all(), "coverage")
    path = study / "scores.npz"
    with path.open("xb") as f:
        np.savez(f, values=scores, groups=groups)
    files[path.name] = sha(path)
    save(
        study / "scores.json",
        dict(files=files, rows=len(fold), outer=4, inner=12, parity=True, design=sha(study / "design.json")),
    )


def load_scores(study):
    receipt = json.loads((study / "scores.json").read_text())
    require(sha(study / "design.json") == receipt["design"], "design drift")
    for name, h in receipt["files"].items():
        require(sha(study / name) == h, "fitted artifact drift")
    with np.load(study / "scores.npz") as stored:
        scores, groups = stored["values"], stored["groups"]
    models = []
    for k in range(4):
        with np.load(study / f"fit{k}.npz") as z:
            models.append({key: z[key] for key in z if not key.startswith("inner")})
    return scores, groups, models
