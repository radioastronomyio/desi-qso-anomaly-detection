"""Tile weights, paired tails, rank ties and conditional confidence bounds."""

import numpy as np
from scipy.stats import spearmanr

from dqad_audit.w2_statistics import associations, bootstrap, interval, mean_rank, swaps


def test_bootstrap_preserves_members_and_ties():
    fold = np.repeat(np.arange(4), 6)
    tiles = np.repeat(np.arange(12), 2)
    w = bootstrap(tiles, fold, 10)
    assert (w[0] == 1).all()
    assert np.array_equal(w[:, ::2], w[:, 1::2])
    for k in range(4):
        assert (w[:, fold == k].sum(1) == 6).all()
    scores = np.array([np.arange(24) % 5])
    features = np.arange(24)[:, None]
    rho = associations(scores, features, w)
    for j, row in enumerate(w):
        a, b = np.repeat(scores[0], row), np.repeat(features[:, 0], row)
        assert np.isclose(rho[0, 0, j], spearmanr(a, b).statistic)
    assert interval(np.array([1.0, 0.0, np.nan, 4.0])) == [1.0, 0.1, 3.9, 1]


def test_tile_swaps_do_not_split_correlated_rows():
    tiles = np.array([1, 1, 2, 2])
    ok = np.array([[True, True, True, True], [True, True, False, False]])
    delta = np.array([[[3.0, -3.0, 2.0, -2.0], [4.0, -4.0, np.nan, np.nan]]])
    observed, dist = swaps(tiles, delta, ok)
    assert (observed == 0).all() and (dist == 0).all()
    assert np.isclose(mean_rank(delta[0, 1:, :], np.array([[2, 1, 3, 4]]), ok[1])[0], 4 / 3)
