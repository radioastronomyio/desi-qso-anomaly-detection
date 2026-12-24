"""Sensitivity checks for the W2 physical and measurement controls."""

import math

import numpy as np
import pytest

from dqad_audit.experiment import normalize
from dqad_audit.w2_recovery import FAMILIES, inject, perturb, profile


def test_profiles_on_actual_bin_size():
    edges = np.arange(1440.0, 3561.0, 4.0)
    x = np.ones((2, 530))
    ok = x.astype(bool)
    ok[1, 339] = False  # half-open bin starting at 2796
    t, support = profile(edges, "trough", ok)
    assert support.all()
    y = inject(x, ok, np.ones(2), "trough", t, 0.5)
    expected = 0.5 * 14 / 4 * math.sqrt(math.pi / 2) * math.erf(4 / (14 * math.sqrt(2)))
    assert (1 - y[0, 16]) == pytest.approx(expected, abs=2e-6)
    d, support = profile(edges, "doublet", ok)
    assert support.tolist() == [True, False]
    assert 4 * d.sum() == pytest.approx(1.7 * 1.6 * math.sqrt(2 * math.pi), rel=1e-10)
    ok[1, 340] = False
    ok[1, 339] = True
    assert not profile(edges, "doublet", ok)[1][1]
    for name in FAMILIES:
        p, _ = profile(edges, name, ok)
        assert np.array_equal(inject(x, ok, np.ones(2), name, p, 0.0), x)
        assert inject(x, ok, np.ones(2), name, p, 0.2)[1, 340] == 1


def test_noise_requires_changed_weights_and_shared_draw():
    rng = np.random.default_rng(18)
    x = 3 + rng.normal(size=(1000, 530)) / 2
    w = np.full_like(x, 4.0)
    x[:, 0] = np.nan
    w[:, 0] = 0
    draw = rng.normal(size=x.shape)
    y, v = perturb(x, w, draw)

    def check(weights):
        assert np.mean((y[:, 1:] - 3) ** 2 * weights[:, 1:]) == pytest.approx(1.0, abs=0.01)

    check(v)
    with pytest.raises(AssertionError):
        check(w)
    assert np.isnan(y[:, 0]).all() and (v[:, 0] == 0).all()
    assert np.allclose(perturb(x + 0.3, w, draw)[0][:, 1:] - y[:, 1:], 0.3)
    norm = normalize(y, v)
    assert np.allclose(norm.ivar[:, 1], 2 * np.nanmedian(y, axis=1) ** 2)
