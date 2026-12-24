"""F1, profile eligibility and fixed review budgets, without survey input."""

from fractions import Fraction as F
from itertools import product

import numpy as np
import pandas as pd
import pytest

from dqad_audit.full_keys import (
    cdf,
    check_profiles,
    exact,
    fraction_key,
    orders,
    profiles,
    standardized,
    supplement,
    thirds,
)


def fixture():
    y = pd.DataFrame(dict(target_id=range(4), row_uid=list("0123"), V0=[6.0, 510.0, 9.0, 510.0]))
    y["Z"] = [standardized(np.arange(1.0, 6.0) * m, v) for m, v in zip([1, 100, 1, 100], y.V0, strict=True)]
    for c in "VTEDR":
        y["u" + c] = 10
        y["n" + c] = 10
    return y


def test_tail():
    f = fixture()
    for a in (f, f.iloc[::-1], f.sample(frac=1, random_state=22)):
        assert a.iloc[orders(a)["V3"]].target_id.tolist() == [2, 0, 3, 1]
    assert cdf(np.array([1, 1, 1, 2]), [1, 2, 3])[0].tolist() == [3, 7, 8]
    with pytest.raises(ValueError):
        standardized([1] * 10, 8)
    for c in ["row_uid", "target_id"]:
        g = f.copy()
        g.loc[2, c] = g.loc[1, c]
        with pytest.raises(ValueError):
            orders(g)
    f.uV = [6, 7, 7, 7]
    assert orders(f)["V3"][0] == 2
    assert thirds([0, 0, 0, 2], f.uV == 10)[0].sum() == 0
    np.testing.assert_allclose(thirds([0, 0, 0, 2], f.uV == 7)[1], [2 / 3, 0, 1 / 3])


def test_fractions():
    f = pd.DataFrame(list(product(range(5), repeat=5)), columns=["u" + c for c in "VTEDR"])
    for c in "VTEDR":
        f["n" + c] = 4
    _, b, unit = exact(f)
    for j, (v, t, e, d, r) in enumerate(product([F(i, 4) for i in range(5)], repeat=5)):
        centered = v + (t - F(1, 2)) / 4 + (r - F(1, 2)) / 4 + (2 * abs(r - F(1, 2)) - F(1, 2)) / 8 + (e + d - 1) / 8
        assert F(b[j], 8 * unit) == centered + F(5, 16)
    f = fixture()
    f.uV = [2**55 - 1, 2**55, 2**55 - 1, 2**55 - 2]
    f.nV = 2**55
    assert float(f.uV[0] / f.nV[0]) == 1
    assert orders(f)["V3"][0] == 1
    assert fraction_key([1, 2] * 5) == (F(1, 2), F(3, 4))


def test_budgets():
    a = list(range(250))
    for offset, expect in [(0, 100), (37, 63), (100, 0)]:
        b = a[offset:] + a[:offset]
        chosen, depth = supplement(a, b)
        assert len(set(a[:100]) & set(b[:100])) == expect
        assert len(set(chosen)) == 125 and depth == expect + 25
    with pytest.raises(ValueError):
        supplement(a, a[:-1] + [0])
    frame = profiles()
    assert frame.band.value_counts().to_dict() == {"in": 11, "out": 3}
    for bad in (frame.iloc[:-1], frame.assign(band="in"), pd.concat([frame, frame])):
        with pytest.raises(ValueError):
            check_profiles(bad)
