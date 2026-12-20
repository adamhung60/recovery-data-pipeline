---
title: Four Benchmark Tasks
eyebrow: Tasks Reference
subtitle: How the six-stage recovery methodology adapts across four manipulation regimes, two robot morphologies, and distinct contact geometries.
---

## One Pipeline Across Four Manipulation Regimes

A recovery data pipeline is only useful if it does not depend on task-specific hacks. These four benchmark tasks span four very different physical regimes while sharing the same calibration, injection, auditing, trimming, and packing machinery:

| Task | Robot | Contact Regime | Geometric Scale $S_g(\mathcal{Q})$ | Distinctive Methodological Feature |
| --- | --- | --- | --- | --- |
| **Round Peg-in-Hole** | YAM 6-DoF + Parallel Jaw | Rigid grasp + tight bore clearance | Peg diameter $D$ | Slip guard disabled at bore alignment and insertion so rim contact proceeds without prematurely ending injection |
| **Planar Push-to-Zone** | YAM 6-DoF + Parallel Jaw | Non-prehensile sliding contact | $D = 2 R_{\text{footprint}}$ | Tool and object diverge under sliding; heading yaw errors; no rigid-grasp slip guard |
| **Hex Nut Threading** | YAM 6-DoF + Parallel Jaw | Tight thread engagement + cyclic regrip | Outer nut diameter $D$ ($60^\circ$ symmetry) | Disturbances span every active phase including cyclic wrist resets and torque strokes |
| **LEAP Peg-in-Hole** | xArm7 + 16-DoF LEAP Hand (23 DoF total) | Dexterous tripod grasp + bore insertion | Peg diameter $D$ | Separates world-frame palm transport from palm-frame coupled tripod aperture; gentler contact limits |

Each task page's visual walkthrough uses a single fixed geometry and visual scene for side-by-side comparison, while documenting where geometric variation enters through $S_g(\mathcal{Q})$ (up to robot physical ceilings).

## Explore Individual Tasks

:::task-cards
