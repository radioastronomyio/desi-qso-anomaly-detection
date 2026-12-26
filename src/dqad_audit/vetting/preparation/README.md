---
title: "Order A preparation"
description: "Rehearse on a generated W2 population"
author: "GPT-6 (Codex)"
date: "2026-12-26"
tags: [type/directory-readme, domain/astronomy]
---

# Order A preparation

[Fixtures](fixtures.py) create serialized, in-memory Parquet, NPZ, CSV and JSON inputs. [Binding](bind.py) checks their synthetic anchor, admissions, discovery positions, unlabelled reference populations and separate list membership. No run path is accepted. The basis and edge cases are invented, with no PCA refit. Run [binding tests](test_bind.py) from the root.

```sh
PYTHONPATH=src python -B -m pytest -p no:cacheprovider src/dqad_audit/vetting/preparation/test_bind.py
```

## Dependency graph for a later order

Run `20261224T082339Z-fa588d` stays closed. Spec 04 lines 46 to 60 require a separately authorized read-only comparison to the merged SHA256SUMS. A future verifier needs the following anchors before use.

| Anchor | SHA-256 | Children |
|---|---|---|
| close.json | c18da6e09fccffe10cc55f2162573f48505d26100a3aee27455991b2ffb61ac4 | eligible, scored, discovery, lists, both unions and all five sets of roles, model and indexed calibration |
| cache.json | bc442c83037c1db815e40fa3b4e294d0e1a65cdb6291e8961a034a944258b9e1 | 72 ordered shards with row counts, identity digests and file checksums |
| panel.json | 20b2b75534f48bf357261e8d14309d5e8052b1a0982a243e5bb357b32bbf9bbb | host_sha for 5,760 prior hosts |

Spec 02 also requires before and after verification of both manifests and provenance, three selection digests, the 46 original file hashes, sizes and mtimes and the ordered metadata for 10,793 corpus files. The synthetic source uses its own checksums, invented timestamps and a smaller tile inventory. It constructs 144,523 rows with 192 denied, 38 invalid and 745 prior valid. It exercises deterministic overlapping lists and 131 other-rotation memberships. Positions map through the gapped discovery index. Each calibration keeps its own model scores, raw SNR, ordered model indices and full tails. The evaluation model and third are separate. No ranking or list flag determines a reference bin.
