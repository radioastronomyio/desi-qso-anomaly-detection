#!/usr/bin/env python3
# Script Name  : toy_score.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Score the synthetic corpus with fixed fold projections and exact rank keys."""

from hashlib import sha256

import numpy as np

from ..experiment import Baseline
from ..full_fit import annotate
from ..full_keys import fraction_key
from .projection import project
from .toy_corpus import CDF_FIELDS


def toy_spectra(corpus):
    """One deterministic, positive continuum per host and frozen model per fold."""
    rng = np.random.default_rng(518472)  # toy noise only
    host = corpus.discovery.iloc[corpus.hosts]
    n = len(host)
    u = np.linspace(-1.0, 1.0, 530)
    flux = 1 + rng.normal(0.0, 0.006, (n, 1)) * u + rng.normal(0.0, 0.03, (n, 530))
    ivar = np.full_like(flux, 400.0)
    # Include holes away from blend bands and a few deliberately unplaceable cores.
    ivar[::41, 320:322] = 0
    ivar[::103, 26:28] = 0
    models = []
    for k in range(5):
        # These are synthetic bases. No PCA fitting or data access.
        generators = [u**j for j in range(4)]
        generators += [np.sin((j + k / 10) * np.pi * u) for j in range(1, 5)]
        comps = np.linalg.qr(np.array(generators).T)[0].T
        models.append(Baseline(np.ones(530, bool), np.ones(530), comps, np.ones(530), np.ones(8), 1))
    return host.reset_index(drop=True), flux, ivar, models


def model_pins(models):
    return [
        sha256(
            b"".join(
                getattr(m, field).tobytes() for field in ["active", "center", "components", "fill", "singular_values"]
            )
        ).hexdigest()
        for m in models
    ]


def scored_rows(corpus, hosts, flux, ivar, models):
    """One immutable rotation, SNR group, own-bin control population and UID per row."""
    scores = [None] * len(hosts)
    s_tail = np.zeros(len(hosts), dtype=bool)
    for k, rotation in enumerate(corpus.rotations):
        idx = np.flatnonzero(hosts.fold.to_numpy() == k)
        if not len(idx):
            continue
        scored, _ = project(models[k], flux[idx], ivar[idx])
        admitted = scored.ok.to_numpy(dtype=bool)
        valid = idx[admitted]
        if not len(valid):
            continue
        batch = scored.loc[admitted].copy()
        batch["group"] = hosts.group.to_numpy()[valid]
        annotated = annotate(batch, rotation.refs)
        cal = rotation.calibration
        bins = hosts.snr_bin.to_numpy()[valid]
        for b in np.unique(bins):
            control = np.sort(cal.loc[cal.snr_bin == b, "V0"].to_numpy())
            if len(control) < 1000 or not np.isfinite(control).all():
                raise ValueError("toy own-bin support")
            v = annotated.V0.to_numpy()[bins == b]
            c = np.searchsorted(control, v) + np.searchsorted(control, v, side="right")
            s_tail[valid[bins == b]] = c >= 0.99 * (2 * len(control))
        columns = ["V0", "Z", "T", "E", "D", "R", *CDF_FIELDS]
        for i, values in zip(valid, annotated[columns].itertuples(index=False, name=None), strict=True):
            v3, blend = fraction_key(values[6:])
            scores[i] = dict(zip(columns, values, strict=True))
            scores[i].update(uid=hosts.row_uid.iat[i], V3=v3, B=blend)
    return scores, s_tail
