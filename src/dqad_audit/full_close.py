"""Close an ordered W2 run. Validate cached science products and every published cohort."""

import json

import numpy as np
import pandas as pd

from .full_atlas import partition
from .full_fit import reference, scored
from .full_injections import profiles
from .full_keys import DOC, contract, emit, identity, root
from .full_manifest import eligible, inventory_check
from .full_rank import load_ranks
from .w2_integrity import require, sha


def load(k):
    return json.loads((root() / "results" / (k + ".json")).read_text())


def main():
    require(__debug__, "optimized run")
    cfg = contract()
    require(sha(DOC / "protocol.md") == cfg["spec_sha256"], "contract drift")
    rows = eligible()
    src = scored()
    require(rows[["row_uid", "target_id"]].equals(src[["row_uid", "target_id"]]), "evaluation ledger")
    valid = src[src.reason == "ok"]
    clean = load_ranks()
    identity(clean)
    require(set(clean.target_id) == set(valid.target_id[~valid.prior]), "discovery mask")
    # This audit starts from the row-level ML01 records and recomputes aggregate counts.
    for i in range(5):
        model, d = reference(i)
        require(np.isin(d["cal"], d["eval"]).sum() == 0 and len(d["training_ids"]) == int(model.n_train), "fit binding")
        require(sha(root() / "panel" / f"copies{i}.parquet") == load("panel")["copies"][i], "injected copies")
        require(sha(root() / "panel" / f"metrics{i}.npz") == load("metrics")["sha"][i], "rank matrices")
    for p in load("cache")["shards"]:
        require(sha(root() / "cache" / p["file"]) == p["digest"], "grid integrity")
    counts = load("ranking")
    for k, r in counts["union"].items():
        mask = (clean.rank_V3 <= int(k)) | (clean.rank_B <= int(k))
        ids = pd.read_parquet(root() / f"union{k}.parquet", columns=["target_id"])
        require(len(ids) == r["union"] and set(ids.target_id) == set(clean.target_id[mask]), "union")
    atlas = load("atlas")
    require(sha(root() / "atlas-files.json") == atlas["atlas_sha"], "atlas changed")
    records = json.loads((root() / "atlas-files.json").read_text())
    for name, h in records.items():
        require(sha(root() / "atlas" / name) == h, "panel drift")
    require(len([key for key in records if key.endswith(".png")]) == atlas["plots"], "unique panels")
    require(
        set(pd.read_csv(root() / "atlas/annotations.csv").target_id)
        == set(clean.target_id[(clean.rank_V3 <= 125) | (clean.rank_B <= 125)]),
        "atlas coverage",
    )
    for name, frame in partition(clean).items():
        require(atlas["populations"][name]["n"] == len(frame), "class counts")
    require(len(profiles()) == 14 and len(load("control")["draws"]) == 1000, "control count")
    detail = {}
    for b in ["in", "out"]:
        path = root() / "results" / f"transfer-{b}.tsv"
        d = pd.read_csv(path, sep="\t")
        require((d.band == b).all() and (d.scope.str.contains("tile")).all(), "transfer scope")
        require(not d.duplicated(["trial", "profile", "level", "stratum", "endpoint"]).any(), "duplicate transfer rows")
        require(np.allclose(d.net_B - d.net_V3, d.B_minus_V3, rtol=0, atol=1e-7, equal_nan=True), "paired contrasts")
        detail[b] = len(d)
    require(sum(detail.values()) == load("endpoints")["comparisons"], "transfer size")
    inventory_check("after")
    pins = {
        s.name: sha(s) for s in root().iterdir() if s.is_file() and s.suffix in (".parquet", ".npy", ".npz", ".json")
    }
    emit(
        "close.json",
        dict(
            contract=sha(DOC / "contract.json"),
            files=pins,
            panels=len(records) - 4,
            transfer_rows=detail,
            inventory=sha(root() / "after.tsv"),
            baseline_preserved=46,
            admitted=len(rows),
            valid=len(valid),
            discovery=len(clean),
        ),
    )
    print("closeout passed", detail, len(valid), len(clean))


if __name__ == "__main__":
    main()
