---
title: 2. When to Push
eyebrow: Recovery Pipeline · Step 2 of 5
subtitle: Two simple ways to choose which moments get extra recovery practice: one needs no baseline policy at all, and one watches a clean-demo policy fail.
---

## Bottom Line

Most seconds of a manipulation task are easy open-air motion. The moments that actually cause policies to fail are brief, delicate contact events like grasping, lining up over a hole, or starting threads on a bolt.

Step 2 decides how often to place pushes at each point in the task. We support two clean options: a **No-Policy Method** when you want to generate recovery data right away, and a **Policy-Guided Method** when you already have a baseline policy trained on clean demonstrations.

## Option A: No-Policy Method

When you do not have a baseline policy yet, you already have a free map of the hard moments from Step 1's ladder tests.

- **35% even base across the whole task.** Every one of the 10 time slices keeps a guaranteed share of pushes so reaching, carrying, placing, and releasing all stay covered.
- **65% extra focus on tricky slices.** Slices where Step 1's ladder pushes actually caused retries or failures receive extra weight automatically.

:::diagram assets/figures/step2_no_policy_dist.png No-Policy push distribution: a 35% uniform base covers the entire task while the remaining 65% automatically concentrates on the slices where Step 1 triggered real retries or failures.
:::

This option requires zero extra probing runs and zero policy training beforehand.

## Option B: Policy-Guided Method

If you have already trained a baseline policy on clean demonstrations, you can watch that policy fail in simulation and put recovery practice directly where it actually slips.

1. **Run the baseline alongside the clean twin.** Evaluate the clean-demo policy on hundreds of unseen layouts, and record the ideal expert clean twin on each exact same layout.
2. **Mark the last moment it was still on track.** For every failed rollout, find the furthest clean step where the policy still matched the clean twin closely: object within 7.5 mm, object tilt within about 7°, and robot hand within 10 mm of the object. Ignore everything that happens after it drifts away.
3. **Aim peak pushes right at those slip points.** Build a continuous sampling distribution with **75% weight centered on those failure moments** and a **25% even floor** across the full task.

:::diagram assets/figures/step2_policy_dist.png Policy-Guided push distribution: red dots mark the exact furthest on-track progress reached by failed clean-demo rollouts. Pushes concentrate around those slip points with a 25% even floor.
:::

## How They Compare

| Choice | Extra Cost | Best Used When |
| --- | --- | --- |
| **No-Policy Method** | None — reuses Step 1 directly | You want a fast, single-pass pipeline with no baseline training step. |
| **Policy-Guided Method** | One clean-demo baseline run and evaluation pass | You want maximum accuracy on hard multi-step tasks like Hex Nut Threading where exact failure timing matters most. |
