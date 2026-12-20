---
title: 1. Reactive Expert & Control Groups
eyebrow: Stage 1 · Foundation
subtitle: How a single phase-structured expert handles both clean execution and recovery, and how geometry-relative control groups define physically meaningful mistakes.
---

## Why One Reactive Expert Is Enough

- Placeholder outline: contrast a single state-reactive expert against separate nominal and recovery policies.
- Phase state machine, state-driven transitions, and the single-backtrack budget (allowing at most one retreat per rollout so recoveries remain crisp and finite).

:::diagram assets/diagrams/stage1-phase-graph.svg Phase state machine and single-backtrack recovery transition for the running Round Peg-in-Hole example.
:::

## Control Groups & Disjoint Error Subspaces

- Placeholder outline: defining physically meaningful control groups (translation, height, tilt/yaw, coupled multi-finger aperture), phase eligibility rules, and why only disjoint axes on the same robot combine simultaneously.

## Geometry-Relative Scaling

To generalize cleanly across geometric variation (different peg diameters, clearances, nut sizes, or target allowances), disturbance ceilings are defined relative to live scene geometry rather than hard-coded millimeters:

$$
\Delta_{\max}(g, \phi; \mathcal{G}) = \min\!\Big(c_{\text{phys}}(g),\; \alpha_{g,\phi} \cdot S_g(\mathcal{G})\Big)
$$

where $S_g(\mathcal{G})$ is the live geometric reference scale for group $g$, $\alpha_{g,\phi}$ is the phase multiplier, and $c_{\text{phys}}(g)$ is the robot-level physical ceiling.

:::callout insight Accounting for Geometric Variation
Full prose will detail how geometry-relative scaling keeps mistakes proportional across varying part dimensions without per-instance retuning, while appearance variation has no effect on the disturbance mechanics.
:::

## Running Example: Round Peg-in-Hole

:::video-sync assets/data/stage1_round_insert_nominal.json Clean nominal Round Peg-in-Hole rollout with live phase annotations illustrating free-travel vs. tight-contact regimes.
:::
