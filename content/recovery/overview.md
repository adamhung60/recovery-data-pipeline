---
title: Recovery Pipeline: Overview & Videos
eyebrow: Recovery Pipeline
subtitle: Push a simulated robot smoothly off course, let a reactive expert fix the mistake, and keep only the recovery for training.
---

## What It Does

A robot trained only on flawless runs freezes whenever it catches a rim or misses slightly. Our recovery pipeline creates realistic, recoverable mistakes in simulation and records clean expert corrections—with **zero task names, zero stage labels, and zero hand-tuned cap tables**.

For each task below, the **left video** shows the full simulated rollout and the **right video** shows only the trimmed recovery window included in the final training dataset (playing at 0.5x by default so the fix is easy to see). Drag either timeline to scrub frame by frame:

- **Prefix** (grey): normal motion before the push starts (excluded).
- **Perturbation** (red): short smooth push steering the robot off course (excluded).
- **Recovery** (green): reactive expert fixing the mistake after handoff (kept).
- **Follow-up tail** (indigo): one 8-step action chunk for smooth continuation (kept).
- **Dropped suffix** (light grey): routine finish after re-convergence (excluded).

## Video Examples Across All Four Tasks

### Round Peg-in-Hole

The perturbation shifts the peg onto the hole rim. At handoff (step 87), the expert lifts clear, re-centers above the hole, and finishes the insertion. Only steps 87–105 enter the dataset.

:::video-pair assets/data/recovery_round_insert.json assets/data/recovery_round_insert_trimmed.json Round Peg-in-Hole: full disturbed rollout on the left beside the kept recovery window (steps 87–105) on the right.
:::

### Planar Push-to-Zone

The perturbation pushes the arm sideways while lowering toward the block. At handoff (step 78), the expert steers cleanly behind the block. Only steps 78–97 enter the dataset.

:::video-pair assets/data/recovery_push_zone.json assets/data/recovery_push_zone_trimmed.json Planar Push-to-Zone: full disturbed rollout on the left beside the kept recovery window (steps 78–97) on the right.
:::

### Hex Nut Threading

A compound push shifts the nut off-center while seating on the steel stud. At handoff (step 99), the expert re-centers squarely on the threads. Only steps 99–113 enter the dataset.

:::video-pair assets/data/recovery_nut_on_bolt.json assets/data/recovery_nut_on_bolt_trimmed.json Hex Nut Threading: full disturbed rollout on the left beside the kept recovery window (steps 99–113) on the right.
:::

### LEAP Dexterous Peg-in-Hole

A palm push catches the peg on the receiver rim. At handoff (step 123), the 23-DoF expert clears the rim with a single backtrack and re-aligns its three-finger grasp. Only steps 123–147 enter the dataset.

:::video-pair assets/data/recovery_leap_peg_in_hole.json assets/data/recovery_leap_peg_in_hole_trimmed.json LEAP Dexterous Peg-in-Hole: full disturbed rollout on the left beside the kept recovery window (steps 123–147) on the right.
:::

Next: read the concise one-page walkthrough of the [Recovery Method](recovery/method.html).
