---
title: Four Benchmark Tasks
eyebrow: Tasks Reference
subtitle: How the same recovery generation methodology generalizes across four distinct manipulation regimes, robot morphologies, and contact geometries.
---

## Why Four Distinct Tasks?

Each benchmark task exercises a different part of the recovery methodology: rigid-grasp clearance insertion, non-prehensile sliding contact, cyclic multi-stroke threading with tight symmetry, and high-DoF dexterous in-hand manipulation.

| Task | Robot Morphology | Contact Regime | Geometric Scale Reference | Distinctive Recovery Behavior |
| --- | --- | --- | --- | --- |
| **Round Peg-in-Hole** | YAM 6-DoF + Parallel Gripper | Rigid grasp + tight bore clearance | Peg diameter $D$ | Rim-catch lift-and-realign backtrack |
| **Planar Push-to-Zone** | YAM 6-DoF + Parallel Gripper | Non-prehensile sliding contact | Object footprint diameter $D$ | Cross-track re-approach and heading correction |
| **Hex Nut Threading** | YAM 6-DoF + Parallel Gripper | Tight thread engagement + cyclic regrip | Outer nut diameter $D$ ($60^\circ$ symmetry) | Multi-stroke wrist reset and reseating |
| **LEAP Peg-in-Hole** | xArm7 + 23-DoF LEAP Hand | Dexterous tripod grasp + bore insertion | Peg diameter $D$ (palm vs. fingertip aperture) | Coupled fingertip stabilization and rim clearing |

## Explore Individual Tasks

:::task-cards
