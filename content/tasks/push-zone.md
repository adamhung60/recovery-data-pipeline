---
title: Planar Push-to-Zone
eyebrow: Task Reference · push_zone
subtitle: Non-prehensile planar pushing where sliding contact decouples tool motion from object motion, requiring cross-track re-approach and heading corrections.
---

## Task & Robot Overview

- Placeholder outline: YAM arm pushing a polygonal block across a tabletop into a target zone without grasping it.
- Geometric scaling relative to twice the object's footprint circumradius $D$, plus how target allowance relates to sensitivity.

:::diagram assets/diagrams/task-push-zone-phases.svg Phase graph and eligible control groups across approach, lowering, and active pushing for Planar Push-to-Zone.
:::

## Control Groups & What Mistakes Look Like

- Placeholder outline: planar XY, heading yaw (affecting the contact edge), and height only before pushing; why rigid-grasp slip guards do not apply during intentional sliding contact.

## Recovery Walkthrough

:::video-sync assets/data/task_push_zone_walkthrough.json Clean vs. disturbed Planar Push-to-Zone episode showing cross-track drift, re-alignment behind the block, and recovery into the target circle.
:::
