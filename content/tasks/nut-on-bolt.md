---
title: Hex Nut Threading
eyebrow: Task Reference · nut_on_bolt
subtitle: Cyclic multi-stroke threading with tight clearance, wrist resets, and hex-symmetry orientation coupling across every active phase.
---

## Task & Robot Overview

- Placeholder outline: YAM arm picking a hex nut, seating it onto a threaded stud, and executing repeated torque strokes with intermediate open-and-regrip wrist resets.
- Geometric scaling relative to outer nut diameter $D$ and $60^\circ$ hexagonal flat symmetry.

:::diagram assets/diagrams/task-nut-on-bolt-phases.svg Cyclic phase graph covering grasp, seating, drive strokes, regrip wrist resets, and finishing for Hex Nut Threading.
:::

## Control Groups & What Mistakes Look Like

- Placeholder outline: covering every non-terminal phase including threading strokes and wrist resets; per-group phase-boundary clamping allowing XY and yaw disturbances to cross cleanly from descent into closure without vertical crushing.

## Recovery Walkthrough

:::video-sync assets/data/task_nut_on_bolt_walkthrough.json Clean vs. disturbed Hex Nut Threading episode illustrating thread-seating misalignment, recovery, and clean-twin trimming.
:::
