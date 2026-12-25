"""Synthetic holdout and split attacks must be rejected before a loader can run."""

import numpy as np
import pandas as pd
import pytest

from dqad_audit.full_manifest import admit, disjoint, distribute


def test_identity():
    keys = pd.DataFrame(dict(tile_id=list("abcd"), row_uid=list("abcd"), target_id=range(4), z=1.6, array_length=3))
    held = keys.iloc[:1]
    clean = keys.iloc[1:]
    admit(clean, keys, held)
    for bad in (
        keys,
        clean.assign(target_id=[0, 2, 3]),
        clean.assign(target_id=[2, 1, 3]),
        clean.assign(tile_id=list("cbd")),
        pd.concat([clean, clean]),
    ):
        with pytest.raises(ValueError):
            admit(bad, keys, held)
    assert distribute(keys) == distribute(keys.iloc[::-1])
    keys["history"] = False
    parts = [np.array([i]) for i in [0, 1, 2]]
    disjoint(keys, parts)
    with pytest.raises(ValueError):
        disjoint(keys.assign(tile_id=list("abac")), parts)
    with pytest.raises(ValueError):
        disjoint(keys.assign(history=True), parts)
