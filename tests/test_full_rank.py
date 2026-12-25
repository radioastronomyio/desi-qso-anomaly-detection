"""List budgets and exact ranks are independent of serialized shard order."""

import numpy as np
import pandas as pd

from dqad_audit.full_rank import breakdown, compare, rank


def test_order():
    df = pd.DataFrame(
        dict(
            target_id=range(12),
            row_uid=list("abcdefghijkl"),
            group=[0, 1, 2] * 4,
            history=[False, True] * 6,
            fold=0,
            V0=np.arange(12.0),
            Z=np.arange(12.0) / 4,
        )
    )
    for c in "VTEDR":
        df["u" + c] = [1, 2, 3] * 4
        df["n" + c] = [2, 4, 6] * 4
    r, o = rank(df, "rank_")
    assert r.rank_B.tolist() == list(range(12, 0, -1))
    assert compare(o["V3"], o["B"], o["V0"], 5)["shared"] == 5
    assert compare(o["V3"], o["B"][::-1], o["V0"], 5)["shared"] == 0
    assert compare(o["V3"], o["B"][::-1], o["V0"], 8)["shared"] == 4
    data = breakdown(df, {"none": [], "all": o["B"]})
    assert data[0]["n"] == 0 and data[1]["n"] == 12


def test_float_counts_from_outer_join():
    from dqad_audit.full_keys import exact, fraction_key

    df = pd.DataFrame({"u" + c: [2.0, 6.0, 7.0, 8.0] for c in "VTEDR"})
    for c in "VTEDR":
        df["n" + c] = [20014.0, 20122.0, 30002.0, 23054.0]
    a, b, u = exact(df, unit=2 * 20014 * 20122 * 30002 * 23054 * 10**54)
    assert all(type(i) is int for i in a)
    for i in range(4):
        v, bl = fraction_key([df.uV[i], df.nV[i]] * 5)
        assert v * u == a[i] and bl * u * 8 == b[i]
