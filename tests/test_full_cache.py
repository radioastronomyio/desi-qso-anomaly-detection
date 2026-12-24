"""The page can include other rows. The transform must never see them."""

import numpy as np
import pyarrow as pa
import pytest

from dqad_audit.full_cache import selected


def test_allowed():
    tab = pa.table(
        dict(
            target_id=[1, 2, 3],
            z=[1.6] * 3,
            wavelength=[[1.0]] * 3,
            flux=[[0.0], [2.0], [None]],
            ivar=[[1.0]] * 3,
            mask_array=[[0], [8], [0]],
        )
    )
    for how in ["row", "array"]:
        allowed = selected(tab.slice(1), [0], how)
        assert len(allowed) == 1 and allowed[0]["target_id"] == 2
        np.testing.assert_equal(allowed[0]["mask_array"], [8])
        assert allowed[0]["flux"][0] == 2
    with pytest.raises(ValueError):
        selected(tab, [2], "array")
