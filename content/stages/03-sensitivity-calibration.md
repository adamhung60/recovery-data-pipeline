---
title: 3. Phase Weighting & Sensitivity Calibration
eyebrow: Stage 3 · Calibration Part B
subtitle: We measure which phases of a task cause the most trouble so the robot spends its recovery practice on real bottlenecks instead of easy open-air motion.
---

## Why Weight by Phase?

Picking disturbance times at random gives long, easy movements most of the practice budget while starving brief, high-stakes moments like grabbing an object or lining up a tight fit. Even splitting phases into shorter slices and summing slice scores lets longer phases accumulate extra weight.

Stage 3 therefore assigns **one score per enabled phase**, regardless of how long that phase lasts. We compare two ways to compute those scores—both sharing Stage 2's validated caps $\Delta_{\text{eff}}$ and the same 80/20 weighting rule.

## The Per-Phase 80/20 Blend

We want most recovery practice concentrated on the hardest phases while still giving every enabled phase a fair chance to appear. Both methods blend 80% measured difficulty with a 20% equal floor across all enabled phases:

:::equation Per-Phase 80/20 Blend
P(\phi) = 0.80 \cdot w_{\text{signal}}(\phi) + 0.20 \cdot \frac{1}{|\Phi_{\text{enabled}}|}
chips:
$\phi$ | enabled task phase
$w_{\text{signal}}(\phi)$ | normalized difficulty share (uniform if all scores are zero)
$\Phi_{\text{enabled}}$ | set of enabled phases
:::

Stage 4 uses $P(\phi)$ to choose which phase to target (renormalized over phases visited by the scene), and Stage 6 uses the same weights directly to set per-phase dataset quotas.

## Method A: Policy-Calibrated Failure-Stage Weighting

The most direct way to see where a robot struggles is to train a baseline policy on clean demonstrations and watch where it actually fails on its own.

We evaluate the clean baseline policy in **closed-loop rollouts**, classify the physical stage where each failed attempt breaks down, and split each stage's failure share evenly across its enabled phases to form $w_{\text{signal}}(\phi)$.

An **evidence-based early-stopping rule** avoids training a full baseline solely for calibration. Calibration stops early once both conditions hold:

- The policy reaches past the opening stage—shown by enough failures occurring in later stages or sufficient baseline success—so measurements reflect real downstream bottlenecks.
- Consecutive checkpoints agree closely on the failure-stage distribution (or baseline success is already high on the first check).

## Method B: Multi-Axis Equal-Strength Simulator Sensitivity

We can also locate fragile phases before training any policy by testing which small errors break a clean run in simulation—across **every** way the robot can be knocked off course, not just sideways motion.

:::callout invariant Zero-Offset Sanity Check
Before testing any nonzero error, calibration replays recorded clean commands with zero offset. Every replay must succeed, confirming that restoring a saved state and replaying commands preserves task outcomes.
:::

For every enabled phase, calibration probes **every active disturbance axis**—translation, height, tilt, yaw, and end-effector aperture—using the same small physical error grid across phases so tight-clearance phases are never hidden by smaller caps. Grid levels well beyond a phase's validated cap are skipped so rigid or constrained contacts are not crashed. Each probe ramps the offset smoothly into the phase and **holds it through phase exit with no decay back to zero**.

Each phase takes the score of its **most fragile axis**, weighting failures under smaller realistic errors more heavily. This catches non-translational bottlenecks like tilt or grip width without policy training, though open-loop probes can still underweight failure modes that emerge only under closed-loop policy drift.

## Example: Round Peg-in-Hole

Multi-axis simulator probes identify three contact bottlenecks—`close_grasp` (32%), `align_above_bore` (31%), and `insert_into_bore` (23%)—while closed-loop policy calibration concentrates 83% on `align_above_bore` (where the baseline policy fails most often), stopping early at about 23% of full training. Both methods preserve a 2.9% uniform floor on every other enabled phase.

:::diagram assets/diagrams/stage3-round-insert-sensitivity.svg Round Peg-in-Hole: per-phase 80/20 weights from policy-calibrated failure weighting and multi-axis simulator sensitivity compared against uniform phase weighting.
:::
