#!/usr/bin/env python3
# Script Name  : receipt.py
# Description  : Synthetic DESI QSO Order A instruments and controls
# Repository   : desi-qso-anomaly-detection
# Author       : GLM-5.3-Flash and GPT for radioastronomyio
# Created      : 2026-12-26
# Usage        : See the Order A instrument README for synthetic commands.
"""Spec 04 lines 92 and 122. Public synthetic reader view, closed at every node."""

_SCHEMA = {
    "result": {"status": ("complete", "failed")},
    "capability": {"promotion_possible": ("no",)},
}


def validate(record):
    def visit(item, rule):
        if isinstance(rule, dict):
            if type(item) is not dict or item.keys() != rule.keys():
                raise ValueError("unexpected receipt structure")
            for k in rule:
                visit(item[k], rule[k])
        elif type(item) is not str or item not in rule:
            raise ValueError("unexpected value in reader receipt")

    visit(record, _SCHEMA)


def reader(complete):
    if type(complete) is not bool:
        raise ValueError("boolean status required")
    result = {"result": {"status": "complete" if complete else "failed"}, "capability": {"promotion_possible": "no"}}
    validate(result)
    return result
