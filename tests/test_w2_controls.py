"""Check ranks, label exchange, control thresholds and equal-cell weights."""

import numpy as np
import pytest

from dqad_audit.w2_controls import guard, mix, peers, pooled_median


def test_weighted_rank_omits_every_copy_of_the_host():
    fold = np.array([0, 0, 0, 0, 1, 1])
    ref = np.array([1, 1, 2, 3, 0, 2])
    query = np.array([1, 2, 0, 3, 1, 2])
    weights = np.array([[3, 1, 2, 0, 2, 1], [1, 2, 3, 4, 1, 2]])
    result = peers(fold, ref, query, weights)
    for i, w in enumerate(weights):
        for j, q in enumerate(query):
            rows = np.repeat(np.arange(len(fold)), w)
            other = ref[rows[(rows != j) & (fold[rows] == fold[j])]]
            assert result[i, j] == pytest.approx(100 * ((other < q).mean() + 0.5 * (other == q).mean()))


def test_joint_permutation_crosses_arms_but_respects_folds():
    fold = np.repeat(np.arange(4), 6)
    ref = np.arange(len(fold))
    signal = np.array([ref + 100])
    eligible = np.array([ref % 3 != 2])
    mixed = mix(fold, ref, signal, signal[0], eligible, 403)
    np.testing.assert_equal(mixed[0, 0], mixed[0, 1])
    assert (mixed[0, 0, 0] > 99).any()
    for k in range(4):
        use = fold == k
        a, b = mixed[0, 0]
        assert set(np.r_[a[use], b[use & eligible[0]]]) == set(np.r_[ref[use], signal[0, use & eligible[0]]])
    assert np.isnan(b[~eligible[0]]).all()


def test_exact_split_and_control_failure():
    arr = np.array([[[3, 4, 6], [10, 11, 12]]])
    ok = np.array([[True, True, True], [True, False, False]])
    assert pooled_median(arr, ok, np.ones((1, 3)))[0] == 8
    guard(-0.1, 55)
    with pytest.raises(ValueError):
        guard(-0.101, 50)
    with pytest.raises(ValueError):
        guard(0.02, 44.9)
