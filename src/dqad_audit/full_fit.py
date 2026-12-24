"""Train on three fresh folds and project held-apart calibration and evaluation rows."""

import json
import time
from dataclasses import asdict

import numpy as np
import pandas as pd

from .experiment import Baseline, fit_baseline, normalize, score_baseline
from .full_cache import arrays
from .full_keys import CHANNELS, cdf, contract, digest, emit, root, standardized
from .full_manifest import eligible, roles
from .w2_integrity import require, sha

BANDS = [
    (1480, 1532),
    (1440, 1476),
    (1580, 1616),
    (1888, 1932),
    (1836, 1868),
    (1952, 1984),
    (2788, 2812),
    (2752, 2776),
    (2824, 2848),
    (3000, 3320),
    (1680, 1800),
]


def features(x, w, scale):
    wave = np.arange(1442, 3560, 4)
    means = []
    result = {}
    support = []
    for i, (lo, hi) in enumerate(BANDS):
        use = (wave >= lo) & (wave < hi)
        fx = x[:, use]
        valid = (w[:, use] > 0) & np.isfinite(fx)
        n = valid.sum(axis=1)
        means.append(np.divide(np.where(valid, fx, 0.0).sum(axis=1), n, out=np.full(len(n), np.nan), where=n > 0))
        result[f"pixels{i}"] = n
        support.append(2 * n < use.sum())
    for c, i, sign in zip("TED", [0, 3, 6], [-1, 1, -1], strict=True):
        result[c] = sign * (means[i] - (means[i + 1] + means[i + 2]) / 2) / scale
    result["R"] = np.arctan2(means[9], means[10])
    result["poor"] = np.any(support, axis=0)
    result["nonpositive"] = (means[9] <= 0) | (means[10] <= 0)
    for c, i in zip("TEDR", [0, 3, 6, 9], strict=True):
        missing = np.any([result[f"pixels{j}"] == 0 for j in range(i, min(i + 3, 11))], axis=0)
        require(np.array_equal(missing, ~np.isfinite(result[c])), "feature arithmetic")
        result["missing" + c] = missing
        result["poor" + c] = np.any(support[i : min(i + 3, 11)], axis=0)
    return result


def score(model, x, w, overlap):
    norm = normalize(x, w)
    require(norm.included.all(), "inadmissible projection")
    v = score_baseline(model, norm.flux, norm.ivar, overlap)
    recon = v.pop("reconstruction")
    v.pop("coefficients")
    v["V0"] = v.pop("score")
    v.update(features(x, w, norm.scale))
    return pd.DataFrame(v), recon


def annotate(df, refs):
    z = np.empty(len(df))
    ranks = {}
    for c in CHANNELS:
        num = np.zeros(len(df), dtype=np.int64)
        den = np.zeros_like(num)
        raw = df["V0" if c == "V" else c].values
        for g in range(3):
            ix = df["group"].values == g
            ref = refs[f"{c}{g}"]
            num[ix], den[ix] = cdf(ref, raw[ix])
            if c == "V":
                require(np.isfinite(raw[ix]).all(), "invalid V0")
                z[ix] = standardized(ref, raw[ix])
        require((den > 0).all(), "missing stratum")
        ranks["u" + c], ranks["n" + c] = num, den
        ranks["V3" if c == "V" else "p" + c] = num / den
    ranks["Z"] = z
    ranks["B"] = ranks["V3"] + ranks["pT"] / 4 + (ranks["pE"] + ranks["pD"]) / 8 + np.maximum(0, ranks["pR"] - 0.5) / 2
    return df.assign(**ranks)


def reference(k):
    rec = json.loads((root() / "results/fits.json").read_text())["folds"][k]
    p = root() / f"model{k}.npz"
    require(sha(p) == rec["digest"], "model drift")
    with np.load(p) as z:
        return Baseline(**{key: z[key] for key in Baseline.__annotations__}), dict(z)


def projection_issue(model, x, w):
    # Distinguish support from deficient design at the same numerical rank convention.
    status = []
    for a, b in zip(x[:, model.active], w[:, model.active], strict=True):
        good = (b > 0) & np.isfinite(a)
        if good.sum() <= len(model.components):
            status.append("support")
        else:
            design = model.components[:, good].T * np.sqrt(b[good])[:, None]
            require(
                np.linalg.lstsq(design, np.zeros(good.sum()), rcond=None)[2] < len(model.components),
                "unexpected nonfinite V0",
            )
            status.append("rank")
    return status


def main():
    start = time.monotonic()
    contract()
    rows = eligible()
    a = arrays(rows)
    rows[["snr", "mask", "zero"]] = a["diag"]
    rows["valid_fraction"] = a["coverage"]
    rows["median"] = a["median"]
    reasons = np.select(
        [a["coverage"] < 0.8, ~a["included"], ~np.isfinite(rows.snr)], ["coverage", "median", "snr"], "ok"
    ).astype(object)
    keep = reasons == "ok"
    rows["group"] = -1
    preds = np.full(a["flux"].shape, np.nan)
    blocks = []
    receipts = []
    for k in range(5):
        begin = time.monotonic()
        fit, cal, test = roles(rows, k)
        base = fit[keep[fit]]
        norm = normalize(a["flux"][base], a["ivar"][base])
        require(norm.included.all(), "fit selection")
        model = fit_baseline(norm.flux, norm.ivar)
        del norm
        edges = np.quantile(rows.snr.values[base], [1 / 3, 2 / 3], method="linear")
        require(edges[0] < edges[1], "edges")
        strata = np.searchsorted(edges, rows.snr, side="right")
        strata[~np.isfinite(rows.snr)] = -1
        rows.loc[test, "group"] = strata[test]
        detail = []
        targets = [("cal", cal), ("test", test)]
        refs = {}
        model_path = root() / f"model{k}.npz"
        for role, idx in targets:
            subset = idx[keep[idx]]
            raw, recon = score(model, a["flux"][subset], a["ivar"][subset], a["overlap"][subset])
            ok = np.isfinite(raw.V0.to_numpy())
            bad = subset[~ok]
            if len(bad):
                failures = projection_issue(model, a["flux"][bad], a["ivar"][bad])
                if role == "test":
                    reasons[bad] = failures
            use = subset[ok]
            raw = raw.loc[ok].copy()
            raw.index = use
            raw["group"] = strata[use]
            if role == "cal":
                for g in range(3):
                    sel = raw[raw.group == g]
                    for c in CHANNELS:
                        ref = np.sort(sel["V0" if c == "V" else c].dropna().to_numpy())
                        require(len(ref) >= 1000, "short calibration")
                        refs[f"{c}{g}"] = ref
                np.savez(
                    model_path,
                    **asdict(model),
                    **refs,
                    edges=edges,
                    training=base,
                    cal=use,
                    training_ids=rows.target_id.values[base],
                    eval=test,
                )
                pin = sha(model_path)
            else:
                require(sha(model_path) == pin, "fit changed")
                preds[use] = recon[ok]
            rated = annotate(raw, refs)
            if role == "cal":
                rated.to_parquet(root() / f"cal{k}.parquet")
            else:
                blocks.append(rated.drop(columns="group").assign(model_digest=pin))
            for label, slice_ in (
                [("calibration", rated)]
                if role == "cal"
                else [("fresh", rated[~rows.history.loc[use]]), ("previous", rated[rows.history.loc[use]])]
            ):
                for g, b in slice_.groupby("group"):
                    detail.append(
                        dict(
                            pool=label,
                            third=int(g),
                            valid=len(b),
                            saturated=int((b.V3 == 1).sum()),
                            counts={c: len(refs[f"{c}{g}"]) for c in CHANNELS},
                            rho={m: b[m].corr(rows.snr.loc[b.index], method="spearman") for m in ["V0", "V3", "B"]},
                            quantiles={
                                m: b[m].quantile([0, 0.25, 0.5, 0.75, 0.99, 1]).tolist() for m in ["V0", "V3", "B"]
                            },
                        )
                    )
        elapsed = time.monotonic() - begin
        receipts.append(
            dict(
                fold=k,
                digest=pin,
                fit=len(base),
                cal=len(np.load(model_path)["cal"]),
                eval=len(rated),
                edges=edges,
                detail=detail,
                active=int(model.active.sum()),
                seconds=elapsed,
            )
        )
        print(
            "rotation",
            k,
            "valid",
            len(rated),
            "elapsed",
            round(elapsed, 2),
            "remaining fits estimate",
            round(elapsed * (4 - k), 2),
        )
    rows["reason"] = reasons
    full = rows.join(pd.concat(blocks, verify_integrity=True))
    require(np.array_equal(full.V0.notna(), reasons == "ok"), "coverage status")
    np.save(root() / "reconstruction.npy", preds)
    full.to_parquet(root() / "scored.parquet", index=False)
    emit(
        "fits.json",
        dict(
            folds=receipts,
            ledger=sha(root() / "scored.parquet"),
            predictions=sha(root() / "reconstruction.npy"),
            counts=full.groupby(["fold", "history", "group", "reason"]).size().reset_index(name="n").to_dict("records"),
            valid=int((reasons == "ok").sum()),
            total=len(rows),
            seconds=time.monotonic() - start,
        ),
    )


def scored():
    pin = json.loads((root() / "results/fits.json").read_text())
    require(sha(root() / "scored.parquet") == pin["ledger"], "score drift")
    return pd.read_parquet(root() / "scored.parquet")


def replay(full, idx):
    x = eligible()
    grids = arrays(x)
    pin = json.loads((root() / "results/fits.json").read_text())
    require(sha(root() / "reconstruction.npy") == pin["predictions"], "prediction drift")
    preds = np.load(root() / "reconstruction.npy", mmap_mode="r")
    for k in range(5):
        model, z = reference(k)
        take = idx[full.fold.values[idx] == k]
        require(np.isin(take, z["eval"]).all(), "fold drift")
        require((full.model_digest.iloc[take] == pin["folds"][k]["digest"]).all(), "model pin")
        y = grids["flux"][take]
        v = grids["ivar"][take]
        norm = normalize(y, v)
        valid = (v > 0) & np.isfinite(y) & np.isfinite(v)
        require(np.array_equal(valid, norm.ivar > 0), "mask drift")
        actual = score_baseline(model, norm.flux, norm.ivar, grids["overlap"][take])
        for name, key in [("score", "V0"), ("score_without_overlap", "score_without_overlap")]:
            np.testing.assert_allclose(actual[name], full[key].values[take], atol=1e-10, rtol=1e-10)
        np.testing.assert_allclose(actual["reconstruction"], preds[take], atol=1e-10, rtol=1e-10)
        require(np.array_equal(actual["score"], full.V0.values[take]), "rank-sensitive drift")
    return len(idx)


def sample():
    full = scored()
    valid = full[full.reason == "ok"]
    ix = np.concatenate([f.row_uid.map(digest).sort_values().index.values[:32] for _, f in valid.groupby("fold")])
    require(replay(full, ix) == 160, "sample")
    emit("replay.json", dict(hash_sample_rows=len(ix), score_mismatches=0))
    print("Verified 160 projections and reconstructions")


if __name__ == "__main__":
    main()
    sample()
