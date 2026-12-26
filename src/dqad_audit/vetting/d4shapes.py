#!/usr/bin/env python3
# Script Name  : d4shapes.py
# Description  : DESI QSO 04 methods on synthetic spectra
# Repository   : desi-qso-anomaly-detection
# Author       : GPT with Z.ai GLM-5.3-Flash for radioastronomyio
# Created      : 2026-12-25
# Usage        : See the local README for the synthetic test command.
"""Synthetic spectral shape template (Python 3.14 stdlib, math.exp only)."""

from math import exp, isfinite

_N = 32
_LO, _HI, _R = 2250.0, 2650.0, 16.0


def _plateau(x):
    if not _LO <= x < _HI:
        return 0.0
    if x < _LO + _R:
        return (x - _LO) / _R
    if x > _HI - _R:
        return (_HI - x) / _R
    return 1.0


def _gauss(c, s, a):
    def fn(x):
        if abs(x - c) > 3.0 * s:
            return 0.0
        return a * exp(-0.5 * ((x - c) / s) ** 2)

    return fn


def template(edges, valid, forbidden, lines=None, plateau=False):
    """Return (bin values, touched zero-based indices) or None if unplaceable."""
    e = [float(x) for x in edges]
    n = len(e) - 1
    if (
        n < 1
        or n != len(valid)
        or not all(map(isfinite, e))
        or any(a >= b for a, b in zip(e, e[1:]))
    ):
        raise ValueError("invalid wavelength grid")
    forbidden = tuple(forbidden)
    if any(not isfinite(a) or not isfinite(b) or a >= b for a, b in forbidden):
        raise ValueError("invalid mask")
    if lines is not None:
        lines = tuple(lines)
        if any(not all(map(isfinite, (c, s, a))) or s <= 0 for c, s, a in lines):
            raise ValueError("invalid Gaussian")
    if plateau and lines is not None:
        raise ValueError("choose either lines or plateau, not both")
    if not plateau and not lines:
        raise ValueError("choose lines or plateau")
    pieces = (
        [(_LO, _HI, _plateau)]
        if plateau
        else [(c - 3.0 * s, c + 3.0 * s, _gauss(c, s, a)) for c, s, a in lines]
    )
    touched = set()
    vals = [0.0] * n
    for lo, hi, fn in pieces:
        if lo < e[0] or hi > e[-1]:
            return None
        for i in range(n):
            if e[i] < hi and e[i + 1] > lo:
                touched.add(i)
                step = (e[i + 1] - e[i]) / _N
                vals[i] += sum(fn(e[i] + (k + 0.5) * step) for k in range(_N)) / _N
    for i in touched:
        if not valid[i] or any(e[i] < fh and e[i + 1] > fl for fl, fh in forbidden):
            return None
    return tuple(vals), tuple(sorted(touched))


def inject(flux, shape, amplitude, scale, absorption=False):
    """Preserve every untouched value, including missing samples outside support."""
    if (
        len(flux) != len(shape)
        or not isfinite(amplitude)
        or not isfinite(scale)
        or scale <= 0
        or not all(map(isfinite, shape))
    ):
        raise ValueError("shape, strength or scale")
    if not amplitude:
        return tuple(flux)
    return tuple(
        v
        if not w
        else v * (1 - amplitude * w)
        if absorption
        else v + amplitude * w * scale
        for v, w in zip(flux, shape, strict=True)
    )
