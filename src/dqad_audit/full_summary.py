"""Paired group bootstrap and tile sign swaps. All transfer comparisons condition on fitted models."""

import json

import numpy as np
import pandas as pd

from .full_keys import METHODS, contract, emit, profiles, root
from .full_metrics import get_metrics, panels
from .w2_integrity import require
from .w2_recovery import FAMILIES

TRIALS = ["matched", "added_clean", "native_clean"]
METRICS = ["rank", "fraction7", "seven", "nine"]
GROUPS = ["all", "low", "middle", "high"]
SCOPE = "One host per selected tile. Equal tile sampling, clean SNR group, fixed models and peer lists."


def weights(seed):
    rng = np.random.default_rng(seed)
    ids = rng.integers(0, 8, (2000, 5, 8))
    draws = np.stack([(ids == j).sum(2) for j in range(8)], axis=-1).reshape(2000, 40)
    require((draws.reshape(-1, 5, 8).sum(2) == 8).all(), "group bootstrap")
    return np.vstack([np.ones(40), draws])


def effects(values, ok, w):
    """Estimate per cell, preserving each of the 40 original lists and denominators."""
    shape = values.shape
    counts = ok.reshape(len(ok), 40, 144).sum(2)
    count = w @ counts.T
    sums = np.where(ok[:, :, None], values, 0.0).reshape(len(ok), 40, 144, -1).sum(2)
    product = w @ sums.transpose(1, 0, 2).reshape(40, -1)
    with np.errstate(divide="ignore", invalid="ignore"):
        means = product.reshape(len(w), shape[0], -1) / count[:, :, None]
    return means, counts.sum(1)


def groups():
    defs = profiles()
    for i, p in enumerate(defs.itertuples()):
        for j, amp in enumerate(FAMILIES[p.family]):
            yield p.band, p.profile, str(j + 1), amp, [3 * i + j]
        yield p.band, p.profile, "pooled", None, list(range(i * 3, i * 3 + 3))
    for name, col, choice, band in [
        ("original", "trial", "original", "in"),
        ("stress_inside", "trial", "stress", "in"),
        ("in_band", "band", "in", "in"),
        ("out_of_band", "band", "out", "out"),
    ]:
        yield (
            band,
            name,
            "pooled",
            None,
            [j for j in range(42) if defs.iloc[j // 3][col] == choice and defs.band[j // 3] == band],
        )


def summary(values):
    healthy = np.isfinite(values[1:])
    quantiles = np.full((2, values.shape[1]), np.nan)
    valid = np.any(healthy, axis=0)
    if valid.any():
        quantiles[:, valid] = np.nanquantile(values[1:, valid], [0.025, 0.975], method="linear", axis=0)
    return np.vstack([values[0], quantiles, 2000 - healthy.sum(0)]).T


def swaps(master, ok, seed):
    signs = np.random.default_rng(seed).choice([-1, 1], (999, 5760))
    out = {}
    for _, name, label, _, cells in groups():
        if label != "pooled":
            continue
        denom = ok[cells].sum(1)
        require((denom > 0).all(), "empty swap cell")
        weighted = np.where(ok[cells, :, None], master[cells], 0) / denom[:, None, None]
        contributions = weighted.mean(0)
        paired = np.column_stack(
            (contributions, contributions[:, 1] - contributions[:, 0], contributions[:, 2] - contributions[:, 1])
        )
        null = signs @ paired
        point = paired.sum(0)
        out[name] = dict(observed=point, p=(1 + (np.abs(null) >= abs(point)).sum(0)) / 1000, null=null)
    emit("swaps.json", dict(scope=SCOPE, columns=["V0", "V3", "B", "V3-V0", "B-V3"], outcomes=out))


def transfer(raw, valid, placed, strata, w):
    record = []
    for mode, trial in enumerate(TRIALS):
        ok = valid[1 if mode < 2 else 0, 1:]
        available = placed[1 if mode < 2 else 0, 1:]
        values = raw[mode]
        if mode == 0:
            swaps(values[1:, :, :, 0] - values[:1, :, :, 0], ok, contract()["seeds"]["swaps"])
        for j, key in enumerate(METRICS):
            methods = METHODS + (["mix"] if key == "nine" else [])
            data = values[:, :, :, j]
            if key == "nine":
                data = np.concatenate([data, values[:, :, 0, 4, None]], axis=-1)
            q = data[1:]
            sham = np.broadcast_to(data[:1], q.shape)
            net = q - sham
            labels = []
            terms = []
            for term, array in [("signal", q), ("sham", sham), ("net", net)]:
                labels.extend([term + "_" + m for m in methods])
                terms.append(array)
            if key in ("seven", "nine"):
                labels.extend(["turnover_" + m for m in methods])
                terms.append(np.abs(net))
            measures = np.concatenate(terms, axis=2)
            pools = []
            for group in range(-1, 3):
                mask = np.ones(5760, bool) if group == -1 else strata == group
                means, count = effects(measures, ok & mask, w)
                pools.append((means, count, (available & mask).sum(1), int(mask.sum())))
            for band, name, level, amp, cells in groups():
                collapsed = [v[:, cells].mean(1) for v, _, _, _ in pools]
                collapsed.extend([collapsed[3] - collapsed[1], abs(collapsed[3] - collapsed[1])])
                for idx, (tag, column) in enumerate(
                    zip(GROUPS + ["high_minus_low", "absolute_gap"], collapsed, strict=True)
                ):
                    # A gap has both denominators in the accompanying strata rows.
                    row = dict(
                        trial=trial,
                        band=band,
                        profile=name,
                        level=level,
                        amplitude=amp,
                        stratum=tag,
                        endpoint=key,
                        cells=len(cells),
                        scope=SCOPE,
                    )
                    if idx < 4:
                        _, count, avail, n = pools[idx]
                        row.update(
                            opportunities=n * len(cells),
                            placed=int(avail[cells].sum()),
                            eligible=int(count[cells].sum()),
                            empty_cells=int((count[cells] == 0).sum()),
                        )
                    pairs = [("V3", "V0"), ("B", "V0"), ("B", "V3")]
                    if key == "nine":
                        pairs.extend([("mix", "V3"), ("mix", "B")])
                    changes = [
                        column[:, labels.index("net_" + m)] - column[:, labels.index("net_" + r)] for m, r in pairs
                    ]
                    metrics = labels + [a + "_minus_" + b for a, b in pairs]
                    for metric, (point, lo, hi, missing) in zip(
                        metrics, summary(np.column_stack([column, *changes])), strict=True
                    ):
                        row.update(
                            {metric: point, metric + "_lo": lo, metric + "_hi": hi, metric + "_undefined": int(missing)}
                        )
                    record.append(row)
    return pd.DataFrame(record)


def transfer_evidence(pass_null, lower):
    return bool(pass_null and np.isfinite(lower) and lower > 0)


def main():
    cfg = contract()
    panel, _ = panels()
    raw, _, ok, placed = get_metrics()
    require(ok.shape == (2, 43, 5760) and (placed[ok]).all(), "incomplete grid")
    ctrl = json.loads((root() / "results/control.json").read_text())
    w = weights(cfg["seeds"]["groups"])
    np.save(root() / "panel/group_counts.npy", w)
    result = transfer(raw, ok, placed, panel.group.values, w)
    require(len(result) == 3 * 4 * 60 * 6, "transfer size")
    for band, count in [("in", 33), ("out", 9)]:
        part = result[result.band == band]
        require(len(part[part.level != "pooled"]) == count * 3 * 4 * 6, "partition")
        part.to_csv(root() / "results" / f"transfer-{band}.tsv", index=False, sep="\t", float_format="%.10g")
    row = result.query("trial=='matched' and stratum=='all' and profile=='out_of_band' and endpoint=='seven'").iloc[0]
    zeros = raw[:, 0, :, :, 0].mean(axis=1)
    emit(
        "endpoints.json",
        dict(
            scope=SCOPE,
            eligibility=ok.sum(2),
            placed=placed.sum(2),
            trials=TRIALS,
            zero_percentiles=zeros,
            confounded=(zeros < 45) | (zeros > 55),
            transfer_lower_positive=transfer_evidence(ctrl["passed"], row.B_minus_V3_lo),
            controls=ctrl["passed"],
            comparisons=len(result),
            empty=int(result.empty_cells.sum()),
        ),
    )
    print(len(result), "aggregate rows written, zero percentiles", zeros)


if __name__ == "__main__":
    main()
