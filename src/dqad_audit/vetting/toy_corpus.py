#!/usr/bin/env python3
# Script Name  : toy_corpus.py
# Description  : In-memory DESI 05 fixtures for calibration, selection and rank binding
# Repository   : desi-qso-anomaly-detection
# Author       : GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : Import build_corpus and validate_corpus from dqad_audit.vetting.
"""Invented score rows only. No loaders, files, study keys, or fitted science models."""

from dataclasses import dataclass, replace
from fractions import Fraction
from hashlib import sha256

import numpy as np
import pandas as pd

from ..full_fit import annotate
from ..full_keys import CHANNELS, digest, exact, fraction_key, orders
from ..full_manifest import admit, roles
from ..w2_integrity import require
from .insertion import Replacement

N, FRESH, HOSTS = 143_548, 120_000, 5_760
CDF_FIELDS = tuple(prefix + c for c in CHANNELS for prefix in ("u", "n"))
RAW = ["V0", "T", "E", "D", "R"]
IDENTITY = ["row_uid", "target_id", "tile_id", "z", "array_length", "offset"]
METHODS = ("V0", "V3", "B")


@dataclass(frozen=True)
class Rotation:
    training: np.ndarray
    cal: np.ndarray
    evaluation: np.ndarray
    calibration: pd.DataFrame
    refs: dict
    edges: np.ndarray
    model_digest: str
    development: np.ndarray
    validation: np.ndarray


@dataclass(frozen=True)
class ToyCorpus:
    """Pool indices address discovery and rows. Role indices address eligible."""

    rows: list
    discovery: pd.DataFrame
    eligible: pd.DataFrame
    denied: pd.DataFrame
    manifest: pd.DataFrame
    rotations: tuple
    orders: dict
    ranks: dict
    hosts: np.ndarray
    previous: np.ndarray
    controls: np.ndarray
    validation: np.ndarray
    reader: np.ndarray
    candidates: np.ndarray
    union1000: np.ndarray


def _metadata():
    # The first N eligible indices are discovery. Historical files contain the
    # rest of the census and never enter a training or calibration fold.
    i = np.arange(144_523)
    file, offset = divmod(i, 16)
    tile = [f"toy-file-{t:05}" for t in range(int(file[-1]) + 1)]
    uid = [f"{tile[t]}:{j}" for t, j in zip(file, offset, strict=True)]
    rows = pd.DataFrame(
        dict(
            row_uid=uid,
            target_id=-1 - i,
            tile_id=np.take(tile, file),
            offset=offset,
            array_length=530,
            z=1.5 + ((i * 97) % 2500) / 10_000,
            fold=file % 5,
            history=i >= FRESH,
            prior=(i >= N) & (i < N + 745),
            reason=np.where(i < N + 745, "ok", "invalid"),
            snr=2 + ((file // 5 * 16 + offset) % 24_000) / 1_000,
            shard=i % 72,
        )
    )
    return rows.iloc[:-192].copy(), rows.iloc[-192:][IDENTITY].copy(), rows[IDENTITY].copy()


def _own_bins(cal, targets):
    # Spec 04 L67. Resolve ties on both SNR and original UID, even at a cut.
    sorted_cal = cal.sort_values(["snr", "row_uid"])
    lo = (np.arange(12) * len(cal) + 11) // 12
    bounds = pd.MultiIndex.from_frame(sorted_cal.iloc[lo][["snr", "row_uid"]])
    probes = pd.MultiIndex.from_frame(targets[["snr", "row_uid"]])
    return np.clip(bounds.searchsorted(probes, side="right") - 1, 0, 11)


def _rotation(eligible, k):
    # Three training folds define the original thirds. The calibration scores
    # are invented for this model alone, independently of every selection mask.
    train, cal, test = roles(eligible, k)
    edges = np.quantile(eligible.snr.values[train], [1 / 3, 2 / 3], method="linear")
    source = eligible.iloc[cal][["row_uid", "target_id", "tile_id", "snr"]].copy()
    source["group"] = np.searchsorted(edges, source.snr, side="right")
    pos = source.groupby("group").cumcount().to_numpy()
    pin = digest(f"toy/model/{k}")
    source["model_digest"] = pin
    refs = {}
    for j, name in enumerate(RAW):
        source[name] = ((pos * (101 + 10 * j) + 349 * k + 17 * j) % 8000 + 0.5) / 8000
        for third in range(3):
            refs[CHANNELS[j] + str(third)] = np.sort(source.loc[source.group == third, name].values)
    source["snr_bin"] = _own_bins(source, source)
    empty = np.empty(0, dtype=np.int64)
    return Rotation(train, cal, test, source, refs, edges, pin, empty, empty)


def _background(eligible, rotations):
    # Deliberate score tiers fix exactly 3 common and 97 exclusive per top 100,
    # and 154 shared among the top 1000. The tiers precede all pool selection.
    d = eligible.iloc[:N].copy()
    i = np.arange(N)
    for j, field in enumerate(RAW):
        d[field] = 0.05 + ((i * (127 + 12 * j) + 311 * j) % 8192) / 10000
    d.loc[:999, "V0"] = 1.1 - np.arange(1000) / 10000
    both = np.r_[0:3, 100:251]
    b_only = np.r_[1000:1031, FRESH : FRESH + 66, 1031:1780]
    # Control the blend without disturbing the V3 ordering.
    d.loc[:999, RAW[1:]] = 0.2
    d.loc[b_only, "V0"] = 0.97
    d.loc[np.r_[both, b_only], RAW[1:]] = 0.99
    d.loc[np.r_[0:3, b_only[:97]], RAW[1:]] = 1.0
    d.loc[both[3:], RAW[1:]] = 0.96
    d.loc[b_only[97:], RAW[1:]] = 0.985
    d.loc[N - 1, "T"] = np.nan  # Spec 02 neutral convention for an absent feature.
    blocks = []
    for r in rotations:
        block = d.iloc[r.evaluation[r.evaluation < N]].copy()
        block["model_digest"] = r.model_digest
        block["group"] = np.searchsorted(r.edges, block.snr, side="right")
        block["snr_bin"] = _own_bins(r.calibration, block)
        blocks.append(annotate(block, r.refs))
    return pd.concat(blocks).sort_index()


def _positions(order):
    out = {}
    for method, ix in order.items():
        rank = np.empty(len(ix), dtype=np.int32)
        rank[ix] = np.arange(1, len(ix) + 1)
        out[method] = rank
    return out


def _keys(d):
    # exact() uses Python integers, including for missing-channel neutrality.
    v, b, unit = exact(d)
    return [
        dict(uid=uid, V0=float(x), Z=float(z), V3=Fraction(a, unit), B=Fraction(c, 8 * unit))
        for uid, x, z, a, c in zip(d.row_uid, d.V0, d.Z, v, b, strict=True)
    ]


def _ordered(d, ix, label):
    uids = d.row_uid.to_numpy()
    return np.array(sorted(ix, key=lambda i: (digest("toy/" + label + "/" + uids[i]), uids[i])), dtype=int)


def _pool_indices(d, union):
    # Spec 04 L59, L77 and L145. Simulate the OLD panel on distinct fresh
    # files. The NEW challenge samples objects, so repeated files are expected.
    fresh = np.flatnonzero(~d.history.values & ~d.prior.values & (d.reason.values == "ok"))
    old = d.iloc[_ordered(d, fresh, "previous")].drop_duplicates("tile_id")
    previous = old.groupby("fold").head(1152).index.to_numpy()
    eligible = np.setdiff1d(fresh, np.union1d(union, previous))
    require(len(eligible) >= 98028, "ordinary pool too small")
    hosts = _ordered(d, eligible, "challenge")[:HOSTS]
    reserve = _ordered(d, np.setdiff1d(eligible, hosts), "controls")
    third = d.group.values
    controls = np.concatenate([reserve[third[reserve] == g][:2000] for g in range(3)])
    split = _ordered(d, controls, "reader-split")
    reader = np.concatenate([split[third[split] == g][:1000] for g in range(3)])
    validation = np.setdiff1d(controls, reader)
    development = np.setdiff1d(eligible, np.r_[hosts, controls])
    return previous, hosts, controls, reader, validation, development


def _unions(order):
    return tuple(np.union1d(order["V3"][:k], order["B"][:k]) for k in (100, 1000))


def build_corpus():
    """Build deterministic toy metadata, five role tables and 143548 rank keys."""
    eligible, denied, manifest = _metadata()
    admit(eligible, manifest, denied)
    rotations = tuple(_rotation(eligible, k) for k in range(5))
    d = _background(eligible, rotations)
    order = orders(d)
    candidates, union = _unions(order)
    previous, hosts, controls, reader, validation, dev = _pool_indices(d, union)
    rotations = tuple(
        replace(r, development=np.intersect1d(dev, r.cal), validation=np.intersect1d(validation, r.evaluation))
        for r in rotations
    )
    return ToyCorpus(
        _keys(d),
        d,
        eligible,
        denied,
        manifest,
        rotations,
        order,
        _positions(order),
        hosts,
        previous,
        controls,
        validation,
        reader,
        candidates,
        union,
    )


def rebind(corpus, host_rows):
    """Return an updated corpus for actual toy sham scores, without resampling.

    Each host must supply uid, V0, Z, exact V3/B Fractions and integer u/n
    pairs for VTEDR. Supply T,E,D,R too when available. Missing raw features
    are marked unavailable, never silently retained from the background.
    """
    host_rows = list(host_rows)
    require(len(host_rows) == HOSTS, "host score count")
    d = corpus.discovery.copy()
    uids = d.row_uid.to_numpy()[corpus.hosts]
    lookup = {r["uid"]: r for r in host_rows}
    require(len(lookup) == HOSTS and set(lookup) == set(uids), "host identity mismatch")
    aligned = [lookup[uid] for uid in uids]
    rows = corpus.rows.copy()
    for idx, r in zip(corpus.hosts, aligned, strict=True):
        pairs = [r[name] for name in CDF_FIELDS]
        require(all(isinstance(x, (int, np.integer)) and not isinstance(x, bool) for x in pairs), "noninteger host CDF")
        require(all(0 <= u <= n and n > 0 for u, n in zip(pairs[::2], pairs[1::2], strict=True)), "invalid host CDF")
        require(
            all(isinstance(r[c], Fraction) for c in ("V3", "B")) and fraction_key(pairs) == (r["V3"], r["B"]),
            "host fraction mismatch",
        )
        rows[idx] = {name: r[name] for name in ("uid", "V0", "Z", "V3", "B")}
    for name in ("V0", "Z", *CDF_FIELDS):
        d.loc[corpus.hosts, name] = [r[name] for r in aligned]
    for name in ("V3", "B"):
        d.loc[corpus.hosts, name] = [float(r[name]) for r in aligned]
    for name in "TEDR":
        d.loc[corpus.hosts, name] = [r.get(name, np.nan) for r in aligned]
        d["p" + name] = d["u" + name] / d["n" + name]
    order = orders(d)
    for method in ("V3", "B"):
        require(np.array_equal(order[method][:1000], corpus.orders[method][:1000]), "host changed frozen top 1000")
    return replace(corpus, rows=rows, discovery=d, orders=order, ranks=_positions(order))


def _validate_rotation(corpus, k, r, development):
    eligible, d = corpus.eligible, corpus.discovery
    ref = _rotation(eligible, k)
    require(
        np.array_equal(r.training, ref.training)
        and np.array_equal(r.cal, ref.cal)
        and np.array_equal(r.evaluation, ref.evaluation),
        "swapped rotation or role",
    )
    require(np.array_equal(r.edges, ref.edges) and r.model_digest == ref.model_digest, "third edges or model changed")
    cal = r.calibration
    require(np.array_equal(cal.index.to_numpy(), r.cal), "shifted calibration index")
    require(
        cal[["row_uid", "target_id", "tile_id", "snr"]].equals(
            eligible.loc[r.cal, ["row_uid", "target_id", "tile_id", "snr"]]
        ),
        "calibration identity",
    )
    require(cal.equals(ref.calibration), "wrong rotation calibration scores")
    require(
        set(r.refs) == set(ref.refs) and all(np.array_equal(v, ref.refs[key]) for key, v in r.refs.items()),
        "frozen reference drift",
    )
    counts = cal.groupby("snr_bin")[RAW].count()
    require(len(counts) == 12 and counts.min().min() >= 1000, "short own-SNR calibration")
    test = d.iloc[r.evaluation[r.evaluation < N]]
    require((test.model_digest == r.model_digest).all(), "evaluation model")
    require(np.array_equal(test.snr_bin, _own_bins(cal, test)), "original SNR bin changed")
    require(np.array_equal(test.group, np.searchsorted(r.edges, test.snr, side="right")), "original third changed")
    require(np.array_equal(r.development, np.intersect1d(development, r.cal)), "ordinary development leakage")
    require(np.array_equal(r.validation, np.intersect1d(corpus.validation, r.evaluation)), "validation rotation")
    require(not np.intersect1d(r.cal, r.evaluation).size, "self-reference")
    require(
        not set(eligible.tile_id.values[r.cal]) & set(eligible.tile_id.values[r.evaluation]),
        "same file in development and validation",
    )
    support = cal.loc[r.development].groupby("snr_bin")[RAW].count()
    return dict(
        fold=k,
        training=len(r.training),
        calibration=len(r.cal),
        role_digest=sha256(np.concatenate((r.training, r.cal, r.evaluation)).astype("<i8").tobytes()).hexdigest(),
        calibration_digest=_pin(cal),
        evaluation=len(r.evaluation),
        model_digest=r.model_digest,
        validation=len(r.validation),
        development=len(r.development),
        min_references=int(counts.min().min()),
        min_development=int(support.min().min()),
        support_losses=int(cal[RAW].isna().sum().sum()),
    )


def _validate_keys(corpus):
    d = corpus.discovery
    require(len(d) == len(corpus.rows) == N, "discovery size")
    for field in ("V3", "B"):
        expected = np.fromiter((float(row[field]) for row in corpus.rows), dtype=float, count=N)
        require(
            np.allclose(d[field].to_numpy(), expected, rtol=0, atol=4 * np.finfo(float).eps),
            "displayed rank value drift",
        )
    order = orders(d)
    for method, rank in _positions(order).items():
        require(
            np.array_equal(order[method], corpus.orders[method]) and np.array_equal(rank, corpus.ranks[method]),
            "full_keys.orders mismatch",
        )
    v, b, unit = exact(d)
    cols = zip(d.row_uid, d.V0, d.Z, v, b, corpus.rows, strict=True)
    for uid, x, z, a, c, row in cols:
        require(uid == row["uid"] and x == row["V0"] and z == row["Z"], "rank identity")
        p, q = row["V3"], row["B"]
        require(
            isinstance(p, Fraction)
            and isinstance(q, Fraction)
            and p.numerator * unit == a * p.denominator
            and q.numerator * 8 * unit == c * q.denominator,
            "exact ranking fractions",
        )
    candidates, union = _unions(order)
    require(len(candidates) == 197 and np.array_equal(candidates, corpus.candidates), "top 100 union")
    require(len(union) == 1846 and np.array_equal(union, corpus.union1000), "top 1000 union")
    require(int((~d.history.values[candidates]).sum()) == 131, "candidate reference census")


def _pin(frame):
    """Hash in-memory toy columns, including the saved index. No materialization."""
    values = pd.util.hash_pandas_object(frame, index=True).to_numpy(dtype="<u8")
    return sha256(values.tobytes()).hexdigest()


def validate_corpus(corpus):
    """Recheck identities and roles before scoring. Return only aggregate toy counts."""
    c, d = corpus, corpus.discovery
    require(not np.intersect1d(c.hosts, c.controls).size, "challenge/control overlap")
    require(not np.intersect1d(c.reader, c.validation).size, "reader/validation overlap")
    admit(c.eligible, c.manifest, c.denied)
    base, denied, manifest = _metadata()
    require(c.manifest.equals(manifest) and c.denied.equals(denied), "manifest or denial drift")
    require(c.eligible.equals(base) and d[base.columns].equals(base.iloc[:N]), "eligible binding")
    require(
        len(c.denied) == 192 and len(base) == 144331 and (base.reason != "ok").sum() == 38 and base.prior.sum() == 745,
        "census reconciliation",
    )
    _validate_keys(c)
    previous, hosts, controls, reader, validation, development = _pool_indices(d, c.union1000)
    for name, indices in (
        ("previous", previous),
        ("hosts", hosts),
        ("controls", controls),
        ("reader", reader),
        ("validation", validation),
    ):
        require(np.array_equal(indices, getattr(c, name)), "selection drift " + name)
    require(len(previous) == len(hosts) == HOSTS and len(controls) == 6000, "pool sizes")
    reserved = np.r_[hosts, controls]
    require(np.unique(reserved).size == len(reserved), "duplicate reserved identity")
    require(
        not np.intersect1d(reserved, np.r_[c.union1000, previous]).size and not d.history.values[reserved].any(),
        "ordinary exclusions",
    )
    for split in (reader, validation):
        require(np.array_equal(np.bincount(d.group.values[split]), [1000] * 3), "split imbalance")
    require(len(c.rotations) == 5, "five rotations required")
    rotations = [_validate_rotation(c, k, r, development) for k, r in enumerate(c.rotations)]
    require(sum(r["validation"] for r in rotations) == 3000, "validation coverage")
    require(
        all(r["min_references"] >= 1000 and r["min_development"] >= 1000 for r in rotations),
        "short synthetic calibration cell",
    )
    require(sum(r["development"] for r in rotations) == len(development), "development coverage")
    return dict(
        census=len(manifest),
        denied=len(denied),
        prior=745,
        invalid=38,
        discovery=len(d),
        shared=3,
        exclusive_each=97,
        candidates=len(c.candidates),
        candidate_calibrations=131,
        union1000=len(c.union1000),
        previous=len(previous),
        controls=len(controls),
        reader=len(reader),
        validation=len(validation),
        hosts=len(hosts),
        distinct_host_files=int(d.tile_id.iloc[hosts].nunique()),
        fresh_evaluated_and_calibrated=FRESH,
        rotations=rotations,
        manifest_digest=_pin(manifest),
        ranking_digest=_pin(d[["row_uid", "V0", "Z", *CDF_FIELDS]]),
        selection_digests={
            name: _pin(d.iloc[idx][IDENTITY])
            for name, idx in (("hosts", hosts), ("controls", controls), ("reader", reader))
        },
        shard_digests=[_pin(frame) for _, frame in c.eligible.groupby("shard")],
    )


def check_mixed_page(corpus):
    """Exercise Spec 02 offset selection on a toy Arrow page with a denied neighbor."""
    import pyarrow as pa

    from ..full_cache import selected

    accepted = corpus.eligible.tail(1)
    admit(accepted, corpus.manifest, corpus.denied)
    last = accepted.iloc[0]
    page = corpus.manifest.loc[corpus.manifest.tile_id == last.tile_id]
    require(
        len(page) > last.offset + 1 and page.iloc[last.offset + 1].row_uid in corpus.denied.row_uid.values,
        "no denied neighbor",
    )
    fields = {"target_id": page.target_id.to_list(), "z": page.z.to_list()}
    # Null fields in the denied neighbor fail conversion in array mode if
    # someone changes selection to materialize the entire page first.
    for field, value in (("wavelength", 1442.0), ("flux", 1.0), ("ivar", 1.0), ("mask_array", 0)):
        fields[field] = [[value] * 530 if off <= last.offset else None for off in page.offset]
    arrow = pa.table(fields)

    # Expose only take() until the selector has narrowed the mixed page.
    # A conversion of the full page before selection fails even in row mode.
    class GuardedPage:
        def __init__(self):
            self.taken = []

        def take(self, offsets):
            require(offsets.to_pylist() == [int(last.offset)], "denied offset selected")
            self.taken.extend(offsets.to_pylist())
            return arrow.take(offsets)

    guarded = GuardedPage()
    for mode in ("row", "array"):
        result = selected(guarded, [int(last.offset)], mode)
        require(
            len(result) == 1
            and result[0]["target_id"] == last.target_id
            and result[0]["z"] == last.z
            and len(result[0]["flux"]) == last.array_length,
            "mixed page selected wrong row",
        )
    require(guarded.taken == [int(last.offset)] * 2, "offset selector bypass")
    return {"modes": 2, "selected_per_mode": 1, "denied_materialized": 0}


def check_boundaries(corpus, replacements=None, oracles=None):
    """Check every sham and balanced literal controls separately from the random 1% audit.

    Pass prebuilt method-keyed dictionaries to reuse their indices. Otherwise
    only one method at a time is needed in memory.
    """
    from .literal_audit import LiteralResort

    out = {}
    for method in METHODS:
        pool = Replacement(corpus.rows, method) if replacements is None else replacements[method]
        oracle = LiteralResort(pool) if oracles is None else oracles[method]
        order = corpus.orders[method]
        require(
            len(pool.keys) == N
            and all(key[-1] == corpus.rows[i]["uid"] for key, i in zip(pool.keys, order, strict=True)),
            "original ranked order",
        )
        for i in corpus.hosts:
            row = corpus.rows[i]
            require(pool.rank(row) == corpus.ranks[method][i], "sham changed rank")
        checks = {}
        for k in (100, 1435):
            inside, outside = (corpus.rows[i] for i in order[k - 1 : k + 1])
            # The original UID is the final tie key. Copy another row's
            # numeric tuple without copying its UID to force a real tie.
            fixtures = {
                "at": inside,
                "after": outside,
                "up": dict(outside, V0=10.0, Z=20.0, V3=Fraction(1), B=Fraction(7, 4)),
                "down": dict(inside, V0=0.0, Z=-20.0, V3=Fraction(0), B=Fraction(0)),
                "numeric_tie": dict(inside, uid=outside["uid"]),
            }
            observed = {}
            for label, changed in fixtures.items():
                rank = pool.rank(changed)
                observed[label] = int(
                    oracle.check(changed, rank, pool.enters(changed, 100), pool.enters(changed, 1435))
                )
            require(
                observed["at"] == k and observed["after"] == k + 1 and observed["up"] <= k < observed["down"],
                "entry boundary",
            )
            checks[str(k)] = observed
        out[method] = {"shams": len(corpus.hosts), "literal_controls": 10, "cuts": checks}
        del oracle, pool
    return out
