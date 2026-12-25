"""Test shifts, weights, direction, masks and tile sampling without survey access."""

import numpy as np
import pandas as pd

from dqad_audit.full_injections import choose, noisy, profiles, signal


def test_signals():
    x = np.ones((2, 530))
    v = np.ones_like(x)
    v[0, 0] = 0
    for p in profiles().itertuples():
        y, ok = signal(x, v > 0, np.ones(2), p, 0.2)
        assert ok.all() and y[0, 0] == x[0, 0]
        if p.family == "slope":
            assert (y[1, -1] > 1) == (p.profile == "slope")
        else:
            peak = np.argmax(abs(y[1] - 1))
            assert abs(1442 + 4 * peak - int(p.position_or_direction.split("/")[0])) <= 2
    y, w = noisy(x, v, np.ones_like(x))
    assert (w == v / 2).all() and y[0, 0] == x[0, 0] and y[1, 0] == 2


def test_panel_reversal():
    n = 12000
    d = pd.DataFrame(
        dict(
            tile_id=[str(i // 2) for i in range(n)],
            fold=(np.arange(n) // 2) % 5,
            row_uid=[str(i) for i in range(n)],
            prior=False,
            history=False,
            reason="ok",
        )
    )
    assert choose(d)[0].index.equals(choose(d.iloc[::-1])[0].index)


def test_weighted_ties():
    from dqad_audit.full_rho import expanded, plan, weighted

    g = np.random.default_rng(67)
    sample = g.integers(0, 5, (7, 25))
    for _ in range(10):
        w = g.integers(0, 4, 25)
        np.testing.assert_allclose(expanded(sample, w), weighted(list(map(plan, sample)), w), atol=1e-11, rtol=0)
