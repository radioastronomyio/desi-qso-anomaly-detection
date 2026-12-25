"""Group budgets, masked placements, zero differences, ties and reordering."""

import numpy as np

from dqad_audit.full_metrics import one_perm, ranks, substitute


def test_peer_ties():
    a = np.ones(144)
    rank, prob = ranks(a, a)
    np.testing.assert_allclose(rank, 50)
    np.testing.assert_allclose(prob, 700 / 144)
    ok = np.arange(144) != 6
    null = one_perm(a, a, ok, np.random.default_rng(91))
    assert np.isnan(null[:, 6]).all()
    assert (null[:, ok] == 50).all()
    g = np.random.default_rng(0)
    primary = [g.integers(0, 3, (86, 144)) for j in range(3)]
    codes = [g.permutation(86 * 144).reshape(86, 144) for j in range(3)]
    result = substitute(primary, codes, 0, slice(0, 43))
    assert (result[0, :, 0, 4] == 100).sum() == 9
    assert (result[0, :, 0, 2] == 100).sum() == 7
