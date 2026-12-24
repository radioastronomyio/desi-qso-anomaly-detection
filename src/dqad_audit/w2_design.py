"""Training-only W2 interface and frozen outer tile assignment."""

import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np

from .w2_integrity import require, save, sha

INPUT = "ce17c9d7bad843cc593e080906eeda8fad28c9c2ae4e205d19e654b346e4a9b6"
PLAN = "734eec1fb551259b1d2836e399d806a35c485c7de01180a16d52690c46e00a98"


def assign(tiles):
    counts = Counter(tiles)
    ordered = sorted(counts, key=lambda t: (-counts[t], hashlib.sha256(f"20261005:{t}".encode()).digest()))
    sizes = np.zeros(4, int)
    nt = np.zeros(4, int)
    lookup = {}
    for t in ordered:
        k = min(range(4), key=lambda i: (sizes[i], nt[i], i))
        sizes[k] += counts[t]
        nt[k] += 1
        lookup[t] = k
    return np.array([lookup[t] for t in tiles])


def separated(tiles, fit, test):
    require(len(fit) > 0 and len(test) > 0, "empty fold")
    require(not np.intersect1d(tiles[fit], tiles[test]).size, "tile leakage")


def validate(tiles, fold):
    require(tiles.shape == fold.shape and set(fold) == set(range(4)), "fold domain")
    for k in range(4):
        separated(tiles, np.flatnonzero(fold != k), np.flatnonzero(fold == k))


def training(study: Path):
    path = study / "development.npz"
    require(sha(path) == INPUT and sha(study / "plan.md") == PLAN, "unfrozen input or plan")
    with np.load(path, allow_pickle=False) as data:
        dataset = dict(data)
    require(len(set(dataset["uid"])) == len(dataset["uid"]) == 576, "development size")
    return dataset


def plan(study):
    data = training(study)
    tiles = data["tile"]
    fold = assign(tiles)
    validate(tiles, fold)
    rows = np.bincount(fold).tolist()
    groups = [len(np.unique(tiles[fold == k])) for k in range(4)]
    require(rows == [144] * 4 and groups == [135, 136, 136, 136], "assignment mismatch")
    path = study / "folds.npz"
    with path.open("xb") as f:
        np.savez(f, fold=fold, tile=tiles, uid=data["uid"])
    save(study / "design.json", dict(plan=PLAN, development=INPUT, folds=sha(path), rows=rows, tiles=groups))


def design(study):
    data = training(study)
    path = study / "folds.npz"
    require(sha(path) == json.loads((study / "design.json").read_text())["folds"], "map drift")
    with np.load(path, allow_pickle=False) as x:
        fold = x["fold"]
        require(np.array_equal(x["uid"], data["uid"]) and np.array_equal(x["tile"], data["tile"]), "identity")
    validate(data["tile"], fold)
    require(np.array_equal(assign(data["tile"]), fold), "assignment drift")
    return data, fold
