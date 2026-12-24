"""Run the aggregate-only review and render the comparison figure from the archived tables."""

import hashlib
import json
from pathlib import Path

import matplotlib as mpl
import numpy as np
import pandas as pd
from matplotlib.figure import Figure

D = Path(__file__).resolve().parent


def receipt(name):
    return json.loads((D / (name + ".json")).read_text())


def check():
    for line in (D / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        assert hashlib.sha256((D / name).read_bytes()).hexdigest() == expected, name
    v = receipt("ranking")
    assert v["valid"] == 144523 - 192 - 34 - 4 and v["discovery"] == v["valid"] - 745
    assert v["plateau"] == sum([10, 4, 9]) and v["replayed"] == 2460
    for k, p in v["union"].items():
        assert p["shared"] + p["union"] == 2 * int(k)
        assert p["v_only"] == p["b_only"] == int(k) - p["shared"]
    atlas = receipt("atlas")
    assert atlas["plots"] == v["union"]["125"]["union"] == 245
    assert v["union"]["100"]["shared"] == 3
    for k, r in atlas["populations"].items():
        a = r["all"]
        assert a["either"]["flagged"] <= a["either"]["valid"] <= r["n"]
        if a["either"]["valid"] == r["n"]:
            assert (
                a["either"]["flagged"]
                == a["T"]["flagged"] + a["R"]["flagged"] - a["both"]["flagged"]
            )
    for key, r in atlas["rank_gaps"].items():
        assert sum(r) == atlas["populations"][key]["n"]
    assert all(
        v["exit"] == v["enter"] == 100 - v["retained"]
        for v in atlas["ablations"].values()
    )
    assert np.all(np.sum(receipt("endpoints")["eligibility"], axis=1) == 245568)
    ctrl = receipt("control")
    assert (
        len(ctrl["draws"]) == 1000
        and abs(ctrl["primary"][0]) <= 0.1
        and 45 <= ctrl["primary"][1] <= 55
    )
    for row in receipt("swaps")["outcomes"].values():
        draws = np.asarray(row["null"])
        assert draws.shape == (999, 5)
        np.testing.assert_allclose(
            (1 + (abs(draws) >= np.abs(row["observed"])).sum(0)) / 1000, row["p"]
        )
    all_tables = []
    for band, nprofiles, label in [("in", 11, "in_band"), ("out", 3, "out_of_band")]:
        df = pd.read_csv(D / f"transfer-{band}.tsv", sep="\t")
        assert (df.band == band).all()
        raw = df[df.level != "pooled"]
        assert (
            raw.profile.nunique() == nprofiles and len(raw) == nprofiles * 3 * 3 * 4 * 6
        )
        for (trial, group, endpoint), rows in raw.groupby(
            ["trial", "stratum", "endpoint"]
        ):
            if group in ["absolute_gap", "high_minus_low"]:
                continue
            for name in ["V0", "V3", "B"] + (["mix"] if endpoint == "nine" else []):
                np.testing.assert_allclose(
                    rows["signal_" + name] - rows["sham_" + name],
                    rows["net_" + name],
                    atol=2e-7,
                )
            total = df[
                (df.trial == trial)
                & (df.stratum == group)
                & (df.endpoint == endpoint)
                & (df.profile == label)
            ].iloc[0]
            np.testing.assert_allclose(
                rows.B_minus_V3.mean(), total.B_minus_V3, atol=2e-7
            )
            assert total.eligible == rows.eligible.sum()
        all_tables.append(df)
    combined = pd.concat(all_tables, ignore_index=True)
    assert len(combined) == 4320
    points = combined.query(
        "trial=='matched' and stratum=='all' and endpoint=='seven' and level=='pooled'"
    ).set_index("profile")
    assert (
        points.loc["out_of_band", "B_minus_V3_hi"]
        < 0
        < points.loc["in_band", "B_minus_V3_lo"]
    )
    print(
        "Coverage, deduplication, proxies, null tails, denominators and paired effects checked."
    )
    return points


def draw(points, path):
    labels = {
        "trough": "Trough · 1508 Å",
        "emission": "Emission · 1909 Å",
        "doublet": "Doublet · 2796 / 2803 Å",
        "slope": "Red tilt",
        "in_band": "All 11 targeted profiles",
        "new_emission_2250": "Emission · 2250 Å",
        "new_trough_2400": "Trough · 2400 Å",
        "reverse": "Reverse tilt",
        "out_of_band": "All three transfer probes",
    }
    style = {
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "text.color": "#19354b",
        "axes.facecolor": "white",
    }
    with mpl.rc_context(style):
        fig = Figure(figsize=(11, 6.8), dpi=150, facecolor="white")
        fig.text(
            0.035,
            0.93,
            "The blend gains on targeted features and loses on all three transfer probes",
            size=14,
            weight="bold",
        )
        fig.text(
            0.035,
            0.88,
            "Change in net top-seven entry versus V3  ·  percentage points  ·  matched noise",
        )
        ax = fig.add_axes([0.32, 0.235, 0.52, 0.58])
        y = [9, 8, 7, 6, 5, 3, 2, 1, 0]
        ax.axvline(0, color="#253b50", lw=1.3)
        ax.grid(axis="x", color="#e0e8ee", lw=0.7)
        for i, (key, level) in enumerate(zip(labels, y, strict=True)):
            r = points.loc[key]
            c = "#007569" if i < 5 else "#a43916"
            if i in [4, 8]:
                ax.axhspan(level - 0.43, level + 0.43, color=c, alpha=0.08, lw=0)
            ax.plot(
                [r.B_minus_V3_lo, r.B_minus_V3_hi],
                [level, level],
                lw=2.2,
                color=c,
                solid_capstyle="round",
            )
            ax.scatter(
                [r.B_minus_V3],
                [level],
                s=52,
                marker="D" if i in [4, 8] else "o",
                color=c,
                zorder=3,
            )
            ax.text(
                1.06,
                level,
                f"{r.B_minus_V3:+.2f}",
                color=c,
                transform=ax.get_yaxis_transform(),
                va="center",
                weight="bold",
            )
        ax.set_yticks(y, labels.values())
        ax.set_ylim(-0.6, 9.6)
        ax.set_xlim(
            min(-2.5, points.B_minus_V3_lo.min() - 0.25),
            points.B_minus_V3_hi.max() + 0.35,
        )
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=8, colors="#19354b")
        fig.text(
            0.035,
            0.117,
            "One host per selected fresh tile, 5,760 total. "
            "The original four profiles are shown above the targeted mean.",
            size=10,
        )
        fig.text(
            0.035,
            0.078,
            "Bars show paired 95% intervals conditional on fitted models, clean SNR groups and fixed peer lists.",
            size=10,
        )
        fig.text(
            0.035,
            0.039,
            "Seven slots per 144 hosts. Tile weighting differs from an object-weighted survey yield.",
            size=10,
        )
        fig.savefig(path, metadata={"Software": "DESI W2"})


if __name__ == "__main__":
    import sys

    points = check()
    if len(sys.argv) == 2:
        draw(points, sys.argv[1])
