"""Exercise paired denominators, profile weights and evidence rule."""

import numpy as np

from dqad_audit.full_summary import effects, groups, summary, transfer_evidence, weights


def test_distribution():
    w = weights(2026122406)
    assert w.shape == (2001, 40)
    assert np.all(w.sum(1) == 40)
    cells = {name: len(c) for _, name, k, _, c in groups() if k == "pooled"}
    assert [cells[k] for k in ["original", "stress_inside", "in_band", "out_of_band"]] == [12, 21, 33, 9]
    assert not transfer_evidence(True, -0.1) and not transfer_evidence(False, 5.0)
    ok = np.ones((2, 5760), bool)
    ok[0, :288] = False
    x = np.arange(11520.0).reshape(2, -1, 1)
    y, n = effects(x, ok, w)
    assert n.tolist() == [5472, 5760]
    for i in [0, 29]:
        mult = np.repeat(w[i], 144)
        np.testing.assert_allclose(y[i, :, 0], np.average(x[:, :, 0], axis=1, weights=mult * ok))
    assert summary(y[:, :, 0])[0, 3] == 0
