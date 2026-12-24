---
title: "W2 full PCA · design and reproduction"
author: "GPT"
date: "2026-12-24"
status: "Frozen design"
tags: [type/experiment, domain/astronomy]
---

# W2 full PCA

[Run contract](contract.json) · [Signals](profiles.csv) · [Census](census.json) · [Tile schedule](schedule.json) · [Prior experiment](../2026-10-05-w2-scoring/README.md)

The 192 protected targets are outside this experiment. Discard historical tiles from model building, calibration and sensitivity tests. Rank previously unselected targets including flagged neighbors. Cross-fit at the tile level. Fold k evaluates, k+1 modulo five calibrates, the other three fresh folds train. Use eight PCA components. Freeze the two rankings, V0 comparator and all tests before examining outcomes.

The calibration mid-CDF U is half the sum of strict and inclusive counts divided by the group size. V3 uses U(V0), then standardized V0 (subtract the median and divide by IQR), then V0, then ascending SHA-256 and the original row key. B uses the uncentered formula in the contract, breaking ties with the entire V3 key. Counts permit exact comparisons.

Use 40 groups of 144 with one host per selected fresh tile. **Tile-weighted panel only.** Keep the host's clean SNR third and condition on its fitted model and peers. Targeted profiles and the three transfer probes are separate. In-band gains alone cannot justify a change of broad method. Primary recovery compares added noise with a matched sham. Native and added signals versus clean are diagnostics. Treat seven slots, and separately nine versus seven plus two, as small-group tests. Survey turnover uses matched 125-target budgets. No simulated result measures actual discovery yield.
