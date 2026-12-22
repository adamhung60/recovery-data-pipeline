---
title: 2. Physics Cap Tightening
eyebrow: Stage 2 · Calibration Part A
subtitle: We test how far the robot can stray and still recover cleanly, lowering the shared limits only where tight contact jams.
---

## Why Tighten Only Where Physics Jams?

Open-air motions leave plenty of room for error, while tight contact can jam after a small nudge. Rather than hand-tuning cap tables for every phase, Stage 2 lets the simulator tighten the shared ceilings only where recovery actually breaks down.

Starting from clean scenes where the expert succeeds with zero backtracks, calibration computes a retained fraction $\lambda_{g,\phi}$ for each eligible phase-and-group pair. Calibration can only lower a ceiling and never raises it above $\Delta_{\text{global}}(g)$:

:::equation Effective Cap
\Delta_{\text{eff}}(g,\phi) = \lambda_{g,\phi}\,\Delta_{\text{global}}(g)
chips:
$\Delta_{\text{global}}(g)$ | Stage 1 shared global ceiling for control group $g$
$\lambda_{g,\phi} \in [0, 1]$ | fraction retained after physics testing (zero disables the pair)
$\Delta_{\text{eff}}(g,\phi)$ | final cap used during data collection
:::

## Step 1 · Single-Axis Tightening

First, we test one mistake direction at a time from full strength downward. Each test checks whether the expert recovers and produces a valid trimmed clip.

For every eligible `(phase, group)` pair, calibration evaluates five descending scales: **100%, 75%, 55%, 40%, and 25%** of the global ceiling. Every trial applies the disturbance at near-full strength (90% of the tested scale) and counts as passing only if the rollout recovers and the trimmed clip passes all Stage 5 validation checks.

:::callout invariant Single-Axis Tightening Rule
Keep the highest scale whose valid trimmed recovery pass rate is at least **55%**. If no scale reaches 55%, keep the best-performing scale unless its pass rate falls below **30%**, in which case disable the pair.
:::

:::diagram assets/diagrams/stage2-cap-ladder.svg Step 1 tests five descending scales per axis to tighten only where single-axis recovery fails. Step 2 tests realistic multi-group pushes and scales failing phases down together.
:::

## Step 2 · Realistic Multi-Group Joint Check

Two small errors that are harmless alone can combine in tight contact and wedge a part beyond recovery. Next, Stage 2 tests each phase under the exact combined-push distribution used during collection.

Each joint check disturbs all enabled groups together in 80% of trials and isolates one group in 20%, sampling offset fractions from the collection draw (minimum 5% of cap, gentle downward power 1.15). For any multi-group phase whose valid trimmed recovery pass rate falls below **65%**, calibration shrinks its limits together:

1. Multiply every enabled cap in that phase by **0.80**.
2. Keep each retained fraction at or above the **25%** floor.
3. Retest on fresh scenes, repeating for up to two rounds until the phase clears 65%.

## Example: Round Peg-in-Hole

All 15 enabled `(phase, group)` pairs passed both single-axis tightening and realistic joint checks at 100% of their global ceilings. Zero pairs were tightened and zero were disabled.

The final limits stay at **20 mm** for `XY`, **15 mm** for `Z`, and **9°** for `tilt` across every eligible phase.
