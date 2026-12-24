"""An unavailable classification or channel can never become a negative identification."""

import pandas as pd
import pytest

from dqad_audit.full_atlas import classes, exhibits, proxy, select_cases


def test_unknowns():
    data = pd.DataFrame(
        dict(
            T=[0.2, 0.2, 0.2],
            pR=[0.5, 0.5, 0.5],
            poorT=False,
            poorR=False,
            nonpositive=False,
            missingT=[True, False, False],
            missingR=[False, False, True],
            target_id=[1, 2, 3],
            row_uid=list("abc"),
            rank_V3=[1, 2, 3],
            rank_B=[1, 2, 3],
            shift=0,
        )
    )
    out = classes(proxy(data))
    assert out["all"]["T"]["valid"] == 2 and out["all"]["T"]["flagged"] == 0
    assert out["all"]["both"]["valid"] == 1
    assert exhibits(data)["V3_only"] == []
    assert len(select_cases(data)) == 3
    with pytest.raises(ValueError):
        select_cases(pd.concat([data, data]))
