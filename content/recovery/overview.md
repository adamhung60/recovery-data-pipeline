---
title: Recovery Pipeline: Overview & Videos
eyebrow: Recovery Pipeline
subtitle: Push a simulated robot smoothly off course, let a reactive expert fix the mistake, and keep only the recovery for training.
---

## What It Does

A robot trained only on flawless runs freezes whenever it catches a rim or misses slightly. Our recovery pipeline creates realistic, recoverable mistakes in simulation and records clean expert corrections—with **zero task names, zero stage labels, and zero hand-tuned cap tables**.

For each task below, the **left video** shows the full simulated rollout with progressive path traces, and the **right video** shows the raw un-overlaid recovery clip included in the final training dataset (playing at 0.5x by default). Drag either colored timeline to scrub frame by frame:

- **Solid blue:** nominal path before the push and after recovery rejoins it.
- **Dotted blue:** the nominal segment that would have happened without the push.
- **Red:** short smooth perturbation pushing the robot off course (excluded).
- **Green:** reactive expert recovering back onto the blue path (kept).
- **Indigo (timeline):** 8-step follow-up tail after rejoining nominal (kept).

## Video Examples Across All Four Tasks

### Round Peg-in-Hole

An 18.4 mm perturbation shifts the peg while aligning above the hole (steps 73–81). At handoff, the expert corrects back onto the blue path and inserts cleanly. Only steps 81–96 enter the dataset.

:::video-pair assets/data/recovery_round_insert.json assets/data/recovery_round_insert_trimmed.json Round Peg-in-Hole: full rollout with progressive path traces on the left beside the raw kept training clip (steps 81–96) on the right.
:::

### Planar Push-to-Zone

A 12.6 mm perturbation nudges the pusher off-center while sliding the block (steps 104–116). At handoff, the expert steers back behind the block along the green recovery trace. Only steps 116–142 enter the dataset.

:::video-pair assets/data/recovery_push_zone.json assets/data/recovery_push_zone_trimmed.json Planar Push-to-Zone: full rollout with progressive path traces on the left beside the raw kept training clip (steps 116–142) on the right.
:::

### Hex Nut Threading

A 16.3 mm perturbation shifts the arm while resetting its wrist between torque strokes (steps 162–167). The expert smoothly rejoins the blue path and finishes threading the nut. Only steps 167–185 enter the dataset.

:::video-pair assets/data/recovery_nut_on_bolt.json assets/data/recovery_nut_on_bolt_trimmed.json Hex Nut Threading: full rollout with progressive path traces on the left beside the raw kept training clip (steps 167–185) on the right.
:::

### LEAP Dexterous Peg-in-Hole

A 14.7 mm palm perturbation pushes the three-finger grasp off course while refining alignment over the socket (steps 111–118). The 23-DoF expert re-centers onto the blue path and seats the peg cleanly. Only steps 118–134 enter the dataset.

:::video-pair assets/data/recovery_leap_peg_in_hole.json assets/data/recovery_leap_peg_in_hole_trimmed.json LEAP Dexterous Peg-in-Hole: full rollout with progressive path traces on the left beside the raw kept training clip (steps 118–134) on the right.
:::

Next: read the concise one-page walkthrough of the [Recovery Method](recovery/method.html).
