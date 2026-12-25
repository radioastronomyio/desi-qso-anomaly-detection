"""ML01 offline atlas. Reveal rankings only after the paired evaluation has finished."""

import io
import json

import numpy as np
import pandas as pd

from .full_cache import arrays
from .full_fit import BANDS, features, reference, replay, scored
from .full_keys import cdf, contract, digest, emit, identity, orders, root, supplement
from .full_manifest import eligible
from .full_rank import load_ranks
from .w2_integrity import require, sha


def proxy(df):
    for name, key in [("T", "T"), ("R", "pR")]:
        good = ~df["missing" + name]
        vals = df.loc[good, key]
        require(np.isfinite(vals).all(), "unknown label")
        num, den = cdf(np.sort(vals.values), vals.values)
        df.loc[good, name + "parent"] = num / den
        df["high" + name] = df[name + "parent"].gt(0.95)
    return df


def rates(df, strict=False):
    flags = {}
    a, b = ~df.missingT, ~df.missingR
    if strict:
        a = a & ~df.poorT
        b = b & ~df.poorR & ~df.nonpositive
    for name, ok, h in [
        ("T", a, df.highT),
        ("R", b, df.highR),
        ("both", a & b, df.highT & df.highR),
        ("either", a & b, df.highT | df.highR),
    ]:
        n = int(ok.sum())
        count = int((ok & h).sum())
        flags[name] = dict(
            valid=n, flagged=count, unmeasured_or_excluded=len(df) - n, fraction=count / n if n else None
        )
    return flags


def classes(df):
    return dict(
        n=len(df),
        missingT=int(df.missingT.sum()),
        missingR=int(df.missingR.sum()),
        poorT=int(df.poorT.sum()),
        poorR=int(df.poorR.sum()),
        invalid_color=int(df.nonpositive.sum()),
        all=rates(df),
        quality=rates(df, True),
        unflagged=int((~(df.highR | df.highT)).sum()),
    )


def populations(d):
    out = classes(d)
    out.update(
        previous=int(d.history.sum()),
        tiles=d.tile_id.nunique(),
        per_tile_max=d.tile_id.value_counts().max(),
        fold=d.fold.value_counts().to_dict(),
        third=d.group.value_counts().to_dict(),
        saturated=int((d.V3 == 1).sum()),
        poor=int(d.poor.sum()),
        missing_any=int(d[[f"missing{c}" for c in "TEDR"]].any(axis=1).sum()),
        overlap_sensitive=int((d.overlap_residual_fraction > 0.5).sum()),
    )
    cols = [
        "V0",
        "V3",
        "B",
        "snr",
        "z",
        "valid_fraction",
        "mask",
        "zero",
        "rank_V3",
        "rank_B",
        "rank_V0",
        "shift",
        "overlap_pixel_fraction",
        "overlap_residual_fraction",
        "score_without_overlap",
        "T",
        "Tparent",
        "pR",
        "Rparent",
    ]
    out["distribution"] = {c: d[c].quantile([0, 0.1, 0.25, 0.5, 0.75, 0.9, 1]).tolist() for c in cols}
    out["by_exposure"] = {str(name): classes(df) for name, df in d.groupby("history")}
    return out


def exhibits(data):
    groups = partition(data)
    picks = {}
    for key, frame in groups.items():
        d = frame.copy()
        d["criterion"] = np.maximum(d.rank_B, d.rank_V3) if key == "shared" else -d["shift"].abs()
        d["hash"] = d.row_uid.map(digest)
        picks[key] = d.sort_values(["criterion", "hash", "row_uid"]).head(12).index.tolist()
    return picks


def partition(frame):
    a = frame.rank_V3 <= 100
    b = frame.rank_B <= 100
    return dict(V3_only=frame[a & ~b], B_only=frame[b & ~a], shared=frame[a & b])


def without_channels(disc):
    info = {}
    base = disc.rank_B.values <= 100
    for c in "TEDR":
        ix = orders(disc, drop=c)["B"]
        changed = np.argsort(ix) + 1
        disc["no" + c] = changed
        disc["demotion" + c] = changed - disc.rank_B
        entered = int(((changed <= 100) & ~base).sum())
        lost = int((base & (changed > 100)).sum())
        require(entered == lost, "ablation")
        info[c] = dict(
            enter=entered,
            exit=lost,
            retained=100 - lost,
            demotion=disc.loc[base, "demotion" + c].quantile([0.1, 0.5, 0.9]).tolist(),
        )
    return info


def panel_data(row, a, model, pred):
    i = row.Index
    y = a["flux"][i]
    v = a["ivar"][i]
    fit = pred[i] * row.median
    keep = np.isfinite(y) & (v > 0)
    valid = keep & model.active
    err = np.divide(1, np.sqrt(v), out=np.full_like(v, np.nan), where=keep)
    resid = np.where(valid, (y - fit) * np.sqrt(v), np.nan)
    require(np.isclose(np.nanmean(resid**2), row.V0, rtol=1e-10, atol=1e-10), "panel residual")
    f = features(y[None, :], v[None, :], np.array([row.median]))
    for c in "TEDR":
        np.testing.assert_allclose(f[c][0], getattr(row, c), rtol=1e-10, atol=1e-10)
    require(
        np.isclose(sum(getattr(row, "delta" + c) for c in "TEDR"), row.B - row.V3 - 0.3125), "contribution mismatch"
    )
    return np.where(keep, y, np.nan), fit, err, resid, ~valid, a["overlap"][i]


def power(data):
    r = data[3]
    p = np.where(np.isfinite(r), r**2, 0.0)
    total = p.sum()
    require(total > 0, "zero residual")
    wave = np.arange(1442, 3560, 4)
    masks = [(wave >= lo) & (wave < hi) for lo, hi in BANDS]
    fractions = {
        k: p[mask].sum() / total
        for k, mask in zip("TEDR", [masks[0], masks[3], masks[6], masks[9] | masks[10]], strict=True)
    }
    fractions["elsewhere"] = 1 - sum(fractions.values())
    return dict(
        power=fractions,
        peak=float(wave[np.argmax(p)]),
        max_share=float(p.max() / total),
        peak_sigma=float(r[np.argmax(p)]),
        mask_bins=int(data[4].sum()),
        overlap_power=float(p[data[5]].sum() / total),
    )


def plot(data, title):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import MaxNLocator

    wave = np.arange(1442, 3560, 4)
    y, fit, err, r, invalid, overlap = data
    fig = Figure(figsize=(13, 6.2), dpi=108, facecolor="#f7f7f5")
    FigureCanvasAgg(fig)
    ax, bx = fig.subplots(2, 1, sharex=True, gridspec_kw=dict(height_ratios=[2.3, 1]))
    fig.subplots_adjust(left=0.085, right=0.975, top=0.84, bottom=0.115, hspace=0.10)
    fig.text(0.085, 0.938, title, fontsize=14, weight="bold", color="#122636")
    fig.text(
        0.085,
        0.898,
        "Tinted windows   T / E / D / colour       ·       Grey ticks   unused bins       ·       "
        "Amber ticks   arm overlap",
        fontsize=10,
        color="#466071",
    )
    for axis in [ax, bx]:
        axis.spines[["top", "right", "left", "bottom"]].set_visible(False)
        axis.grid(axis="y", color="#e5e8ec", lw=0.6)
        axis.set_xlim(1440, 3560)
        axis.tick_params(length=0, pad=6, labelsize=9)
        axis.yaxis.set_major_locator(MaxNLocator(5))
        for i in [0, 3, 6, 9, 10]:
            axis.axvspan(*BANDS[i], alpha=0.12, color="#0c938c" if i < 9 else "#9061be", lw=0)
        for mask, level, color in [(invalid, 0.025, "#687580"), (overlap, 0.06, "#c97a12")]:
            axis.plot(
                wave[mask], np.full(mask.sum(), level), "|", color=color, ms=5, transform=axis.get_xaxis_transform()
            )
    ax.fill_between(wave, y - err, y + err, color="#acbfcd", alpha=0.45, label="1σ uncertainty")
    ax.plot(wave, y, color="#143252", lw=0.85, label="Observed")
    ax.plot(wave, fit, color="#d04435", lw=1.3, label="PCA")
    ax.set_ylabel("Flux density · archive units")
    ax.legend(loc="lower right", bbox_to_anchor=(1, 1.015), frameon=False, ncol=3, fontsize=9)
    bx.axhline(0, color="#858e93", lw=0.8)
    bx.plot(wave, r, color="#176d76", lw=0.9)
    bx.set_ylabel("Residual / σ")
    bx.set_xlabel("Rest wavelength (Å)")
    buff = io.BytesIO()
    fig.savefig(buff, format="png", metadata={"Software": "DESI W2"})
    fig.clear()
    return buff.getvalue()


def page(title, body):
    return """<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <style>body{margin:0 auto;max-width:1180px;padding:24px 4%;background:#f7f7f5;
    font:16px/1.6 system-ui;color:#122636}h1,h2{letter-spacing:-.03em} a{color:#076e78}
    img{width:100%;height:auto}details{border-bottom:1px solid #b4c2ca;padding:12px 0}
    summary{cursor:pointer;font-variant-numeric:tabular-nums}
    section{padding:1em 0;overflow:auto}td,th{border-bottom:1px solid #c3d4dc;
    padding:7px 10px;text-align:left;white-space:nowrap}table{border-collapse:collapse}
    th{background:#143252;color:white}p{max-width:85ch}small{color:#425866}</style>""" + (
        f"<title>{title}</title><body><small>DESI &nbsp; / &nbsp; W2 &nbsp; / &nbsp; SPEC 02</small>"
        f"<h1>{title}</h1>{body}</body></html>"
    )


def describe(r, info):
    proxy = (
        " + ".join(label for flag, label in [(r.highT, "Deep trough"), (r.highR, "Red colour")] if flag) or "Unflagged"
    )
    if r.missingT or r.missingR:
        proxy += " · missing channel"
    scores = " · ".join(f"{c} {getattr(r, 'delta' + c):+.4f} / {getattr(r, 'no' + c):,}" for c in "TEDR")
    powertext = " · ".join(f"{c} {v:.1%}" for c, v in info["power"].items())
    flags = [
        name
        for name, flag in [
            ("poor support", r.poor),
            ("missing feature", any(getattr(r, "missing" + c) for c in "TEDR")),
            ("nonpositive colour", r.nonpositive),
            ("previous tile", r.history),
            ("overlap majority", info["overlap_power"] > 0.5),
        ]
        if flag
    ]
    return proxy, (
        f"<p>V0 rank {r.rank_V0:,} · V3 rank {r.rank_V3:,} · B rank {r.rank_B:,} · "
        f"promotion by B {r.shift:+,} · SNR {r.snr:.3f} · group {r.group} · fold {r.fold} · z {r.z:.5f}</p>"
        f"<p>Known class unknown. Proxy flags {proxy}. T depth {r.T:.4g}, parent percentile {r.Tparent:.2%}. "
        f"R percentile {r.pR:.2%}, parent percentile {r.Rparent:.2%}. "
        f"Masked {r.mask:.2%} · zero weight {r.zero:.2%} · overlap power {info['overlap_power']:.2%}.</p>"
        f"<p>Centered contribution / rank with that channel neutral<br>{scores}</p>"
        f"<p>Residual power by window<br>{powertext}. Peak {info['peak']:.0f} Å ({info['peak_sigma']:+.2f} σ). "
        f"Quality and exposure flags {', '.join(flags) or 'none'}.</p>"
    )


def render(folder, d, labels, objects):
    # Blind order and filenames carry no method, rank or exposure annotations.
    rows = []
    opened = []
    blind = []
    for r in d.itertuples():
        i = r.Index
        number = labels[i]
        proxy, detail = describe(r, objects[i])
        fig = f'<img src="{number}.png" alt="Spectrum and residual for {number}" loading="lazy">'
        blind.append(f"<details><summary>{number} · {r.target_id}</summary>{fig}</details>")
        opened.append(
            f'<details id="{number}"><summary>{number} · {r.target_id} · '
            f"V3 {r.rank_V3:,} / B {r.rank_B:,}</summary>{fig}{detail}</details>"
        )
        rows.append(
            f'<tr><td><a href="#{number}">{number}</a></td><td>{r.target_id}</td><td>{r.rank_V3}</td>'
            f"<td>{r.rank_B}</td><td>{r.rank_V0}</td><td>{proxy} · catalogue unknown</td></tr>"
        )
    html = page(
        "Blind inspection",
        "<p>Record observations in annotations.csv before reading the rankings.</p>" + "".join(blind),
    )
    require("V3" not in html and "rank_" not in html and "proxy" not in html, "blind disclosure")
    (folder / "blind.html").write_text(html)
    rec = json.loads((root() / "lists.json").read_text())
    by_id = dict(zip(d.target_id, d.index, strict=True))
    links = ""
    for name, targets in [
        ("V3 top 100", rec["v3"][:100]),
        ("Blend top 100", rec["blend"][:100]),
        ("100 + 25", rec["mixed"]),
        ("V3 at 125", rec["v3"]),
        ("Blend at 125", rec["blend"]),
    ]:
        links += (
            f"<details><summary>{name}</summary>"
            + " · ".join(f'<a href="#{labels[by_id[i]]}">{labels[by_id[i]]}</a>' for i in targets)
            + "</details>"
        )
    body = (
        '<p><a href="blind.html">Blind pass</a> · <a href="annotations.csv">Annotation sheet</a> · '
        '<a href="exhibits.csv">Disagreement cases</a></p><p>One spectrum per target. '
        "Trough and colour are screening flags. No catalogue classification inferred.</p>"
        + links
        + "<section><table><tr><th>Panel</th><th>Target</th><th>V3</th><th>Blend</th><th>V0</th>"
        "<th>Known class / proxy</th></tr>" + "".join(rows) + "</table></section>" + "".join(opened)
    )
    (folder / "index.html").write_text(page("Two rankings · candidate atlas", body))
    pd.DataFrame(
        dict(
            target_id=d.target_id,
            panel=[labels[i] for i in d.index],
            quality="",
            interpretation="",
            confidence="",
            follow_up="",
        )
    ).to_csv(folder / "annotations.csv", index=False)


def select_cases(df):
    identity(df)
    return df[(df.rank_V3 <= 125) | (df.rank_B <= 125)].copy()


def launch():
    contract()
    end = json.loads((root() / "results/endpoints.json").read_text())
    require(end["comparisons"] == 4320 and end["empty"] == 0, "incomplete benchmark")
    meta = json.loads((root() / "results/ranking.json").read_text())
    require(sha(root() / "lists.json") == meta["lists_sha"], "list integrity")
    disc = proxy(load_ranks())
    lists = json.loads((root() / "lists.json").read_text())
    for key, m in [("v3", "rank_V3"), ("blend", "rank_B")]:
        require(disc.nsmallest(125, m).target_id.tolist() == lists[key], "list drift")
    require(
        supplement(disc.sort_values("rank_V3").target_id.tolist(), disc.sort_values("rank_B").target_id.tolist())[0]
        == lists["mixed"],
        "mix drift",
    )
    ablate = without_channels(disc)
    pops = partition(disc)
    audits = {
        key: populations(data)
        for key, data in dict(
            parent=disc,
            **pops,
            V3=disc[disc.rank_V3 <= 100],
            B=disc[disc.rank_B <= 100],
            **{k + "125": disc[disc.target_id.isin(ids)] for k, ids in lists.items()},
        ).items()
    }
    gaps = {}
    for label, key in [("V3_only", "rank_B"), ("B_only", "rank_V3")]:
        ranks = pops[label][key]
        gaps[label] = [
            int((ranks <= 200).sum()),
            int(((ranks > 200) & (ranks <= 1000)).sum()),
            int((ranks > 1000).sum()),
        ]
    picks = exhibits(disc)
    gallery = select_cases(disc)
    gallery["blind"] = gallery.row_uid.map(lambda u: digest("dqad02-blind|" + u))
    gallery = gallery.sort_values("blind")
    folder = root() / "atlas"
    folder.mkdir()
    labels = {i: f"W2-{j:03}" for j, i in enumerate(gallery.index, 1)}
    selected = {i: label for label, indices in picks.items() for i in indices}
    replay(scored(), np.array(list(selected), int))
    a = arrays(eligible())
    models = [reference(k)[0] for k in range(5)]
    pred = np.load(root() / "reconstruction.npy", mmap_mode="r")
    info = {}
    checked = 0
    for r in gallery.itertuples():
        i = r.Index
        data = panel_data(r, a, models[r.fold], pred)
        info[i] = power(data)
        title = f"{labels[i]}   /   z {r.z:.4f}   /   raw SNR {r.snr:.2f}"
        panel = plot(data, title)
        path = folder / (labels[i] + ".png")
        path.write_bytes(panel)
        if i in selected:
            require(path.read_bytes() == plot(data, title), "plot reproduction")
            checked += 1
    require(
        len(list(folder.glob("*.png"))) == len(gallery) == len(set(lists["v3"] + lists["blend"] + lists["mixed"])),
        "missing or repeated panel",
    )
    render(folder, gallery, labels, info)
    examples = gallery.loc[list(selected)].copy()
    examples["set"] = [selected[i] for i in examples.index]
    examples["panel"] = [labels[i] for i in examples.index]
    for field in ["peak", "max_share", "peak_sigma", "mask_bins", "overlap_power"]:
        examples[field] = [info[i][field] for i in examples.index]
    for c in ["T", "E", "D", "R", "elsewhere"]:
        examples["power_" + c] = [info[i]["power"][c] for i in examples.index]
    examples.to_csv(folder / "exhibits.csv", index=False)
    summary = {}
    for key, df in examples.groupby("set"):
        summary[key] = dict(
            n=len(df),
            peak_concentration=float(df.max_share.median()),
            largest_power=df[["power_" + c for c in ["T", "E", "D", "R", "elsewhere"]]]
            .idxmax(axis=1)
            .value_counts()
            .to_dict(),
            majority_overlap=int((df.overlap_power > 0.5).sum()),
            positive_peaks=int((df.peak_sigma > 0).sum()),
            outside_top1000=int((df[["rank_V3", "rank_B"]].max(axis=1) > 1000).sum()),
            median_abs_promotion=df["shift"].abs().median(),
            demoted_out={c: int(((df["no" + c] > 100) & (df.rank_B <= 100)).sum()) for c in "TEDR"},
            proxies=classes(df),
        )
    require(all((folder / (label + ".png")).is_file() for label in labels.values()), "panel link")
    pins = {x.name: sha(x) for x in folder.iterdir()}
    (root() / "atlas-files.json").write_text(json.dumps(pins, sort_keys=True))
    emit(
        "atlas.json",
        dict(
            plots=len(gallery),
            checked=checked,
            populations=audits,
            rank_gaps=gaps,
            ablations=ablate,
            exhibits=summary,
            atlas_sha=sha(root() / "atlas-files.json"),
            catalogue="No compatible local BAL VAC identified in the checked DESI locations. Labels unknown.",
        ),
    )
    print("panels", len(gallery), "repeated and checked", checked)


if __name__ == "__main__":
    launch()
