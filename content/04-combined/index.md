---
title: Combining Diverse Demos + Recovery
eyebrow: Combining Both Pipelines
---

## Why Naive Combination Breaks

Our [Diverse Demo Pipeline](diverse/overview.html) broadens the clean motions and grasps the expert can generate, while our [Recovery Pipeline](recovery/overview.html) adds coverage of error states, as well as recovery actions. We want to combine both of these data distributions to get the widest and richest possible coverage of task executions.

However, our recovery pipeline was built to recover to a specific nominal path, so we must make some small adjustments to combine the two pipelines.

## The Fix

Both pipelines share the same reactive expert and physics-based contact-phase slicing, so we run our recovery pipeline directly on top of diverse demonstrations (reusing the calibrated perturbation limits from nominal demos, or optionally re-probing on diverse rollouts):

1. **Use the diverse demo as the clean twin.** Because a diverse rollout runs at its own speed and grasp angle, we slice active contact phases on that diverse rollout, apply the open-loop perturbation to its actions, and compare against it to detect when recovery finishes and trim the clip.
2. **Recover onto the diverse trajectory instead of the stiff path.** Because the coordinate-shift wrapper stays anchored to the live held diverse grasp during and after the push (even across release-and-regrasp retries), the reactive expert steers mistakes back onto the active diverse trajectory and grasp—never snapping back to the stiff original path.

## Diverse + Recovery Video Examples

Each task shows the **full rollout** on the left beside the exact **recovery window included in the final dataset** on the right. Drag the colored timeline underneath either video to scrub through **Prefix** (blue), **Perturbation** (red), **Recovery** (green), and **Follow-up tail** (indigo).

### Round Peg-in-Hole

After an 18.7 mm push while aligning above the hole, the arm recovers and rejoins its active diverse branch within **1.0 mm and 0.1°** (versus 9.3 mm and 23.5° away from the stiff original path). Steps 109–128 enter the dataset.

:::video-pair assets/data/combined_round_insert.json assets/data/combined_round_insert_trimmed.json Round Peg-in-Hole Diverse + Recovery: full rollout on the left beside the kept recovery window (steps 109–128) on the right.
:::

### Planar Push-to-Zone

After a 15.6 mm off-course push triggers a retry, the arm corrects smoothly back onto its curved diverse path within **1.9 mm and 0.2°** instead of jumping 28.7 mm back to the original path. Steps 110–131 enter the dataset.

:::video-pair assets/data/combined_push_zone.json assets/data/combined_push_zone_trimmed.json Planar Push-to-Zone Diverse + Recovery: full rollout on the left beside the kept recovery window (steps 110–131) on the right.
:::

### Hex Nut Threading

After a 14.6 mm push during the second threading stroke, the arm preserves its diverse second-stroke grasp offset and rejoins its diverse twin within **2.4 mm and 0.8°** (versus 8.6 mm and 9.0° from original). Steps 199–228 enter the dataset.

:::video-pair assets/data/combined_nut_on_bolt.json assets/data/combined_nut_on_bolt_trimmed.json Hex Nut Threading Diverse + Recovery: full rollout on the left beside the kept recovery window (steps 199–228) on the right.
:::

### LEAP Dexterous Peg-in-Hole

After a 10.9 mm push triggers a retry on the 23-DoF hand, the controller preserves its rotated three-finger tripod grasp and rejoins its diverse branch within **0.9 mm and 0.8°** (versus 13.9 mm and 26.0° from original). Steps 71–90 enter the dataset.

:::video-pair assets/data/combined_leap_peg_in_hole.json assets/data/combined_leap_peg_in_hole_trimmed.json LEAP Dexterous Peg-in-Hole Diverse + Recovery: full rollout on the left beside the kept recovery window (steps 71–90) on the right.
:::
