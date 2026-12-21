---
title: 2. Cap Validation & Combined Stress
eyebrow: Stage 2 · Calibration Part A
subtitle: Before collecting data, we test how far the robot can stray without jamming a part or breaking physics—first one mistake at a time, then all together.
---

## Why Test the Limits?

An offset that looks reasonable on paper can wedge a part against a wall or push a joint past its limits once real contact dynamics kick in. Stage 2 checks every proposed mistake limit in simulation before collection begins.

Starting from clean scenes where the expert succeeds without backtracking and passes the physical audit, calibration computes a validated fraction $\lambda_{g,\phi}$ for each default-enabled `(phase, group)` pair:

:::equation Effective Cap
\Delta_{\text{eff}} = \lambda_{g,\phi}\,\Delta_{\text{nom}}
chips:
$\Delta_{\text{nom}}$ | Stage 1 nominal cap
$\lambda_{g,\phi} \in [0, 1]$ | validated fraction (zero disables the pair)
$\Delta_{\text{eff}}$ | calibrated sampling limit
:::

Both Stage 3 phase-weighting methods reuse these exact validated caps $\Delta_{\text{eff}}$. A coverage check also warns when a non-terminal forward phase of substantial duration has no control groups enabled by default.

## Testing One Mistake at a Time

We repeat the same mistake at four increasing strengths—25%, 50%, 75%, and 100% of its nominal cap—while holding the scene, timing, direction, and planned duration fixed so error size is the only variable.

A strength rung fails only if physical violations during the injection window $[t_{\text{start}}, t_{\text{handoff}})$ occur repeatedly (at least two trials and at least one-third of applied trials). Calibration keeps the rung just below the first failure, or disables the pair if the 25% rung fails.

:::callout invariant Single-Group Calibration Rule
Only repeated physical violations **during injection** can shrink an individual cap. Failed recoveries after handoff or early safety stops never shrink a single-group limit, preventing calibration from quietly deleting hard, high-value recovery states.
:::

:::diagram assets/diagrams/stage2-cap-ladder.svg Matched single-group ladder tests set per-pair fractions, followed by combined-group stress checks on multi-group phases.
:::

## Testing Mistakes Together

Two errors that are harmless alone can combine in tight contact to wedge a part beyond recovery. For every phase with two or more enabled groups, Stage 2 tests all of them simultaneously at their current caps and flags the phase if:

- No trials could be applied.
- Injection-window violations reach the same failure threshold as on the ladder.
- At least four trials were applied and none ended in a valid recovery.

Flagged phases scale all of their enabled caps down together and retest on fresh scenes. Persistent failures stay flagged for engineering review before collection.

## Example: Round Peg-in-Hole

Across all 15 enabled `(phase, group)` pairs, single-group ladders saw only one isolated violation at full strength, so every pair kept $\lambda_{g,\phi} = 1.0$. All six multi-group phases passed combined stress testing on the first pass. The coverage check flagged only `clear_start`, the initial lift intentionally left undisturbed.
