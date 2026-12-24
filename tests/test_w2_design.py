"""Synthetic leakage and replay guard tests."""

import numpy as np
import pytest

from dqad_audit.w2_design import assign, separated, validate
from dqad_audit.w2_replay import check_selection, compare


def test_tile_contract():
    tiles = np.array(["a", "a", "b", "b", "c", "c", "d", "e", "f"])
    folds = assign(tiles)
    validate(tiles, folds)
    assert np.array_equal(assign(tiles[::-1])[::-1], folds)
    folds[0] = (folds[1] + 1) % 4
    with pytest.raises(ValueError, match="leakage"):
        validate(tiles, folds)
    with pytest.raises(ValueError, match="leakage"):
        separated(tiles, [0, 2], [1, 7])


def test_replay_guards():
    with pytest.raises(ValueError, match="digest"):
        check_selection(b"wrong")
    with pytest.raises(ValueError, match="drift"):
        compare(np.ones(3), np.ones(3) + 2e-12)
    with pytest.raises(ValueError, match="nonfinite"):
        compare(np.array([np.nan]), np.array([np.inf]))
