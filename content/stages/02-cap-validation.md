---
title: 2. Cap Validation & Joint Stress Testing
eyebrow: Stage 2 · Calibration Part A
subtitle: Verifying physical disturbance ceilings via matched single-group ladder probes and simultaneous multi-group stress tests before collecting data.
---

## Why Engineering Priors Must Be Validated

- Placeholder outline: initial geometry-relative caps reflect engineering intuition, not guaranteed physical feasibility under MuJoCo contact dynamics and inverse kinematics.

## Single-Group Matched Ladder Probes

- Placeholder outline: evaluating discrete magnitude fractions ($25\%, 50\%, 75\%, 100\%$) on identical `(scene, onset, direction, horizon)` cases so differences reflect magnitude alone.
- **Physical-violation cap rule**: only repeated physical violations *during injection* shrink a group's validated fraction $\lambda_{g,\phi}$; valid task failures or post-handoff issues never silently erase difficult states.

:::diagram assets/diagrams/stage2-cap-ladder.svg Matched ladder probing across magnitude levels and automatic joint stress step-down logic.
:::

## Simultaneous Multi-Group Joint Stress & Automatic Step-Down

- Placeholder outline: because combined offsets across multiple axes can stress contact physics more than isolated axes, phases with multiple active groups undergo joint stress checks at full validated bounds.
- Whenever a phase flags repeated physical violations during injection, zero clean recoveries, or excessive stalls/slow recoveries, its validated limit fractions step down geometrically ($\lambda \leftarrow \max(\lambda_{\min}, 0.75\lambda)$) and re-verify.

:::callout invariant Separating Physical Validity from Task Difficulty
Full prose will highlight why calibration distinguishes physically impossible injection states from genuinely hard but valid recovery states.
:::

## Running Example: Round Peg-in-Hole

:::diagram assets/diagrams/stage2-round-insert-validation.svg Conceptual and empirical illustration of single-group ladder outcomes and joint stress verification on Round Peg-in-Hole.
:::
