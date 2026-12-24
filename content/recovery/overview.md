---
title: Recovery Pipeline: Overview & Videos
eyebrow: Recovery Pipeline
subtitle: Push a simulated robot smoothly off course, let a reactive expert fix the mistake, and keep only the recovery for training.
---

## What It Does

Flawless demonstrations cover a small fraction of the states and contact interactions that happen in the real world, where mistakes are inevitable. As shown by method like Dagger, policies benefit greatly from exposure to common error states and the actions that can fix them. Our recovery pipeline perturbs contact-rich interactions towards failure, and then generates recoveries trajectories from those states. For maximum generality and scalability, the pipeline avoids task-phase labels and also doesn't require an already-trained policy to generate rollouts.

For each task below, the **left video** shows the full simulated rollout and the **right video** shows only the trimmed recovery clip included in the final training dataset.

## Video Examples Across All Four Tasks

### Round Peg-in-Hole

:::video-pair assets/data/recovery_round_insert.json assets/data/recovery_round_insert_trimmed.json Round Peg-in-Hole: full rollout on the left beside the kept recovery window (steps 81–96) on the right.
:::

### Planar Push-to-Zone

:::video-pair assets/data/recovery_push_zone.json assets/data/recovery_push_zone_trimmed.json Planar Push-to-Zone: full rollout on the left beside the kept recovery window (steps 116–142) on the right.
:::

### Hex Nut Threading

:::video-pair assets/data/recovery_nut_on_bolt.json assets/data/recovery_nut_on_bolt_trimmed.json Hex Nut Threading: full rollout on the left beside the kept recovery window (steps 167–185) on the right.
:::

### LEAP Dexterous Peg-in-Hole

:::video-pair assets/data/recovery_leap_peg_in_hole.json assets/data/recovery_leap_peg_in_hole_trimmed.json LEAP Dexterous Peg-in-Hole: full rollout on the left beside the kept recovery window (steps 118–134) on the right.
:::

Next: read the concise one-page walkthrough of the [Recovery Method](recovery/method.html).
