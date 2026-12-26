<!--
---
title: "Documentation"
description: "Project documentation and standards"
author: "VintageDon"
date: "2025-12-29"
version: "1.0"
status: "Active"
tags:
  - type: directory-readme
  - domain: documentation
---
-->

# Documentation

Project documentation for DESI QSO Anomaly Detection. Reference material, infrastructure specs, and documentation templates.

---

## 1. Contents

```
docs/
├── design.md                     # Design document
├── data-science-infrastructure.md  # Cluster resources reference
├── experiments/                   # W2 scoring and recovery
├── documentation-standards/        # Templates for project docs
│   └── README.md
└── README.md                       # This file
```

---

## 2. Key Documents

| Document | Purpose |
|----------|---------|
| [design.md](design.md) | How the project works and why: corpus contract, W2 scoring, holdouts and vetting orders |
| [Order A readiness](experiments/2026-12-26-order-a-preparation/README.md) | Synthetic reproducibility, tests and review questions |
| [data-science-infrastructure.md](data-science-infrastructure.md) | Compute cluster specs and configuration |

---

## 3. Subdirectories

| Directory | Description |
|-----------|-------------|
| [experiments/](experiments/README.md) | W2 scoring, controls and decision tables |
| [documentation-standards/](documentation-standards/README.md) | README, KB, and script header templates |

---

## 4. Related

| Document | Relationship |
|----------|--------------|
| [Project Root](../README.md) | Parent |
| [Upstream ARD Schema](https://github.com/radioastronomyio/desi-cosmic-void-galaxies/blob/main/docs/ARD-SCHEMA-v2.md) | Data specifications |

- [Full W2 PCA](experiments/2026-12-24-full-w2-pca/README.md) · five rotations, two rankings.
