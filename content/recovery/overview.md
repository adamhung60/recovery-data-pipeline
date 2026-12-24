---
title: Recovery Pipeline: Overview & Videos
eyebrow: Recovery Pipeline
subtitle: Push a simulated robot smoothly off course, let a reactive expert fix the mistake, and keep only the recovery for training.
---

## What It Does

A robot trained only on flawless runs freezes whenever it catches a rim or misses slightly. Our recovery pipeline creates realistic, recoverable mistakes in simulation and records clean expert corrections—with **zero task names, zero stage labels, and zero hand-tuned cap tables**.

Every recovery episode starts from an undisturbed **clean twin** of the same layout. Drag any timeline below to scrub frame by frame through the colored segments:

- **Prefix** (grey): normal motion before the push starts.
- **Perturbation** (red): short smooth push steering the robot off course.
- **Recovery** (green): reactive expert fixing the mistake after handoff.
- **Follow-up tail** (indigo): one 8-step action chunk kept for smooth continuation.
- **Dropped suffix** (light grey): routine finish discarded before training.

## Video Examples Across All Four Tasks

### Round Peg-in-Hole

The perturbation shifts the peg onto the hole rim. At handoff, the expert lifts clear, re-centers above the hole, and finishes the insertion.

:::video-sync assets/data/recovery_round_insert.json Round Peg-in-Hole recovery rollout. Drag the colored timeline or click 0.5x / 0.25x to inspect the rim catch and lift-and-recenter recovery.
:::

### Planar Push-to-Zone

The perturbation pushes the arm sideways while lowering toward the block. At handoff, the expert steers cleanly behind the block and slides it into the target circle.

:::video-sync assets/data/recovery_push_zone.json Planar Push-to-Zone recovery rollout. Drag the timeline to see the off-course push and smooth re-centering behind the block.
:::

### Hex Nut Threading

A compound push shifts the nut off-center while seating on the steel stud. The expert re-centers squarely on the threads and completes both torque strokes.

:::video-sync assets/data/recovery_nut_on_bolt.json Hex Nut Threading recovery rollout across seating, twisting, wrist reset, and final tightening.
:::

### LEAP Dexterous Peg-in-Hole

A palm push catches the peg on the receiver rim. The 23-DoF expert clears the rim with a single backtrack, re-aligns its three-finger grasp, and seats the peg cleanly.

:::video-sync assets/data/recovery_leap_peg_in_hole.json LEAP Dexterous Peg-in-Hole recovery rollout. Scrub through the red perturbation and green rim-clear recovery.
:::

Next: read the concise one-page walkthrough of the [Recovery Method](recovery/method.html).
