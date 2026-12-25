"""Rebuild discovery and diagnostic ranks. Never print identities or inspect candidates here."""

import json
from itertools import combinations

import numpy as np
import pandas as pd

from .full_fit import replay, scored
from .full_keys import CHANNELS, KLIST, contract, digest, emit, fraction_key, orders, root, supplement, thirds
from .w2_integrity import require, sha


def verify(df, order):
    # Independent literal order uses fractions rather than the production common denominator.
    cols = [q + c for c in CHANNELS for q in ("u", "n")]
    pairs = [fraction_key(row) for row in df[cols].itertuples(index=False, name=None)]
    tail = [(-z, -x, digest(u), u) for z, x, u in zip(df.Z, df.V0, df.row_uid, strict=True)]
    for name in order:

        def key(i, name=name):
            v, b = pairs[i]
            if name == "V0":
                return tail[i][1:]
            if name == "V3":
                return (-v, *tail[i])
            return (-b, -v, *tail[i])

        oracle = sorted(range(len(df)), key=key)
        require(np.array_equal(oracle, order[name]), "independent ordering " + name)
        for k in KLIST:
            require(set(oracle[:k]) == set(order[name][:k]), "list mismatch")
    ranked = df.iloc[order["V3"]]
    require((ranked.groupby(["fold", "group"]).V0.diff().dropna() <= 0).all(), "inversion within group")
    shuffled = df.sample(frac=1, random_state=773)
    rebuilt = orders(shuffled)
    for name in order:
        require(np.array_equal(shuffled.index[rebuilt[name]], df.index[order[name]]), "shard order")


def compare(a, b, c, k):
    aa, bb, cc = [set(q[:k]) for q in (a, b, c)]
    common = aa & bb
    require(len(aa | bb) == 2 * k - len(common) and len(aa - bb) == len(bb - aa) == k - len(common), "union")
    return dict(
        shared=len(common),
        v_only=len(aa - bb),
        b_only=len(bb - aa),
        union=len(aa | bb),
        jaccard=len(common) / len(aa | bb),
        retain=len(common) / k,
        V0_V3=len(aa & cc),
        V0_B=len(bb & cc),
    )


def membership(order):
    a, b = order["V3"], order["B"]
    return {str(k): compare(a, b, order["V0"], k) for k in KLIST}


def breakdown(df, sets):
    """Tabulate composition relative to the actual pool and to equal thirds."""
    groups = df.group.values
    hist = df.history.values
    folds = df.fold.values
    out = []
    for f in [-1, *range(5)]:
        for label, mask in [("all", np.ones(len(df), bool)), ("previous", hist), ("fresh", ~hist)]:
            base = mask & (True if f == -1 else folds == f)
            _, expected = thirds(groups, base)
            for name, ix in sets.items():
                pos = np.asarray(ix, dtype=int)
                count, frac = thirds(groups[pos], base[pos])
                out.append(
                    dict(
                        fold=f,
                        parent=label,
                        slice=name,
                        n=int(count.sum()),
                        counts=count,
                        fractions=frac,
                        vs_parent_pp=100 * (frac - expected),
                        vs_third_pp=100 * (frac - 1 / 3),
                    )
                )
    return out


def audit(df, order):
    from .full_keys import exact

    v, b, _ = exact(df)
    variants = {p: orders(df, p) for p in ["H", "V0"]}
    sets = {"pool": np.arange(len(df)), "saturated": np.flatnonzero(df.V3.values == 1)}
    tie = {}
    switches = []
    for name, values in [("V0", df.V0.values), ("V3", v), ("B", b)]:
        counts = pd.Series(values).value_counts()
        tie[name] = dict(distinct=len(counts), largest=int(counts.max()), cuts={})
        for k in KLIST:
            primary = order[name]
            at = values[primary[k - 1]]
            tied = np.flatnonzero(values == at)
            prefix = name + "_" + str(k)
            sets[prefix] = primary[:k]
            sets[prefix + "_boundary"] = tied
            cut = dict(total=len(tied), crosses=bool(at == values[primary[k]]), policies={})
            for policy, alt in dict(Z=order, **variants).items():
                top = alt[name][:k]
                enter = np.setdiff1d(top, primary[:k])
                exits = np.setdiff1d(primary[:k], top)
                require(len(enter) == len(exits), "tie accounting")
                taken = np.intersect1d(top, tied)
                sets[prefix + "_tied_in_" + policy] = taken
                sets[prefix + "_enter_" + policy] = enter
                sets[prefix + "_exit_" + policy] = exits
                cut["policies"][policy] = dict(selected=len(taken), changed=len(enter))
                for change, ids in [("enter", enter), ("exit", exits)]:
                    switches.extend((prefix, policy, change, int(t)) for t in df.target_id.values[ids])
            tie[name]["cuts"][k] = cut
    pd.DataFrame(switches, columns=["boundary", "policy", "change", "target_id"]).to_parquet(
        root() / "tie_changes.parquet"
    )
    return tie, breakdown(df, sets)


def rank(frame, prefix):
    order = orders(frame)
    verify(frame, order)
    result = frame.copy()
    for name, idx in order.items():
        result[prefix + name] = np.argsort(idx) + 1
    result["shift"] = result[prefix + "V3"] - result[prefix + "B"]
    return result, order


def load_ranks():
    meta = json.loads((root() / "results/ranking.json").read_text())
    p = root() / "discovery.parquet"
    require(sha(p) == meta["digest"], "ranking drift")
    return pd.read_parquet(p)


def main():
    contract()
    full = scored()
    valid = full.loc[full.reason == "ok"].copy()
    require(len(valid) == int(full.V0.notna().sum()), "cohort")
    for c in CHANNELS:
        for q in ["u", "n"]:
            values = valid[q + c].to_numpy()
            require(np.array_equal(values, values.astype(np.int64)), "noninteger percentile")
            valid[q + c] = values.astype(np.int64)
    for flag in [c for c in valid if c.startswith(("poor", "missing", "nonpositive"))]:
        require(valid[flag].isin([True, False]).all(), "invalid quality flag")
        valid[flag] = valid[flag].astype(bool)
    diag, od = rank(valid, "audit_")
    diag.to_parquet(root() / "diagnostic.parquet")
    disc, o = rank(valid.loc[~valid.prior], "rank_")
    require(not disc.prior.any() and len(disc) == len(valid) - valid.prior.sum(), "discovery cohort")
    path = root() / "discovery.parquet"
    for c, val in dict(
        T=(disc.pT - 0.5) / 4, E=(disc.pE - 0.5) / 8, D=(disc.pD - 0.5) / 8, R=np.maximum(0, disc.pR - 0.5) / 2 - 1 / 16
    ).items():
        disc["delta" + c] = val
    np.testing.assert_allclose(disc.B - disc.V3 - 0.3125, disc[["delta" + c for c in "TEDR"]].sum(axis=1), atol=1e-15)
    from collections import Counter

    from .full_keys import exact

    vkeys, bkeys, _ = exact(disc)
    for c, values in [("V3", vkeys), ("B", bkeys), ("V0", disc.V0.to_numpy())]:
        cts = Counter(values)
        disc["ties_" + c] = [cts[x] for x in values]
    disc.to_parquet(path)
    again = pd.read_parquet(path)
    pd.testing.assert_frame_equal(again, disc)
    ties, table = audit(again, o)
    emit("composition.json", table)
    emit("ties.json", ties)
    a, b = o["V3"], o["B"]
    chosen, depth = supplement(a, b)
    require(len(chosen) == 125 and set(chosen) == set(a[:100]) | set(b[:depth]), "supplement")
    lists = dict(v3=a[:125], blend=b[:125], mixed=chosen)
    rec = {name: [int(t) for t in disc.target_id.values[ix]] for name, ix in lists.items()}
    for k in KLIST:
        ids = disc.index[np.union1d(a[:k], b[:k])]
        sub = disc.loc[ids].copy()
        sub["category"] = np.select([(sub.rank_V3 <= k) & (sub.rank_B <= k), sub.rank_V3 <= k], ["shared", "V3"], "B")
        sub.to_parquet(root() / f"union{k}.parquet")
    (root() / "lists.json").write_text(json.dumps(rec))
    reviewed = np.unique(
        np.concatenate([frame.index[ordr[m][:1000]] for frame, ordr in [(disc, o), (diag, od)] for m in ordr])
    )
    count = replay(full, reviewed)
    safe = disc.loc[~(disc.poor | disc.nonpositive)]
    require(len(safe) >= 1000, "quality cut")
    emit(
        "ranking.json",
        dict(
            valid=len(valid),
            discovery=len(disc),
            digest=sha(path),
            union=membership(o),
            matched={x + "_" + y: len(set(rec[x]) & set(rec[y])) for x, y in combinations(rec, 2)},
            depth=depth,
            replayed=count,
            clean_support=membership(orders(safe)),
            clean_n=len(safe),
            previous=int(disc.history.sum()),
            plateau=int((disc.V3 == 1).sum()),
            lists_sha=sha(root() / "lists.json"),
        ),
    )
    print("Rankings sealed. Verified replays", count)


if __name__ == "__main__":
    main()
