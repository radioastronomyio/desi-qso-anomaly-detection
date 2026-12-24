"""Window boundaries, neutral missing data and calibration membership."""

import numpy as np
import pandas as pd

from dqad_audit.full_fit import annotate, features


def test_contrasts():
    x = np.ones((3, 530))
    w = np.ones_like(x)
    wave = np.arange(1442, 3560, 4)
    x[0, (wave >= 1480) & (wave < 1532)] = 0.5
    x[0, (wave >= 1888) & (wave < 1932)] = 2
    x[0, (wave >= 2788) & (wave < 2812)] = 0.75
    x[0, (wave >= 3000) & (wave < 3320)] = 1.5
    w[1, (wave >= 1480) & (wave < 1532)] = 0
    d = features(x, w, np.ones(3))
    assert d["T"][0] == 0.5 and d["E"][0] == 1 and d["D"][0] == 0.25
    assert d["R"][0] > d["R"][2]
    assert d["missingT"][1] and d["poor"][1] and not d["poor"][0]
    refs = {c + str(i): np.arange(10) + i for c in "VTEDR" for i in range(3)}
    rated = annotate(pd.DataFrame(d).assign(group=[0, 1, 2], V0=10.0), refs)
    assert rated.pT[1] == 0.5 and rated.pE[1] == 0
    assert rated.V3.tolist() == [1, 0.95, 0.85]
