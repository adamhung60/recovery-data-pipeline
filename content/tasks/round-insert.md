---
title: Round Peg-in-Hole
eyebrow: Task Reference · round_insert
subtitle: Rigid-grasp circular insertion on a 6-DoF arm with peg-diameter-scaled disturbances and rim-catch lift-and-realign recovery.
---

## Task & Robot Overview

- Placeholder outline: YAM 6-DoF arm with parallel gripper picking a cylindrical peg and inserting it into a tight circular bore.
- Fixed single-scene visual reference paired with explanation of how peg diameter $D$ and bore clearance govern disturbance scaling under geometric variation.

:::diagram assets/diagrams/task-round-insert-phases.svg Phase graph and eligible control groups across free travel, grasp closure, alignment, and insertion for Round Peg-in-Hole.
:::

## Control Groups & What Mistakes Look Like

- Placeholder outline: planar XY, vertical Z, and tilt near the bore; why axial twist is omitted for circular symmetry and jaw opening is left untouched.
- Why relaxing the rigid-grasp slip guard during bore alignment and insertion lets rim contact happen naturally so the expert demonstrates lift-and-realign recovery.

## Recovery Walkthrough

:::video-sync assets/data/task_round_insert_walkthrough.json Clean vs. disturbed Round Peg-in-Hole episode illustrating a bore-alignment error, rim contact, lift-and-realign recovery, and clean-twin trim boundaries.
:::
