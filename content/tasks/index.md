---
title: Four Benchmark Tasks
eyebrow: Tasks Reference
subtitle: Four manipulation tasks show how one recovery pipeline adapts across different robots, object shapes, and contact regimes.
---

## One Pipeline, Four Tasks

Each task provides its own reactive expert, task phases, and mistake directions (Stage 1). Stages 2–6 run the same procedures across every task, using per-task safety thresholds such as contact limits, slip guards, and rotation bounds.

| Task | Robot | Geometric scale $D$ | Key adaptation |
| --- | --- | --- | --- |
| **Round Peg-in-Hole** | YAM (6-DoF + jaws) | Peg diameter | Slip guard turned off at the bore so rim contact can develop |
| **Planar Push-to-Zone** | YAM (6-DoF + jaws) | Footprint circumdiameter | Tool heading perturbed; no rigid-grasp slip guard |
| **Hex Nut Threading** | YAM (6-DoF + jaws) | Outer nut diameter | Yaw kept well below the $30^\circ$ hex half-period; wider rotation limit for torque strokes |
| **LEAP Dexterous Peg-in-Hole** | xArm7 + LEAP (23 DoF) | Peg diameter | World-frame palm and palm-frame tripod aperture perturbed separately; gentler force limits |

## Rules Shared Across Every Task

- **Geometry scaling:** Length caps scale with per-episode dimension $D$ up to a fixed ceiling, then Stage 2 validates them.
- **Phase boundaries:** When a disturbance enters a phase where one of its groups is disallowed, that group's disturbance component clamps to zero while remaining groups continue (ending if none remain).
- **Re-convergence:** Stage 6 runs both *robot-and-object* (end-effector pose + object position) and *object-focused* (object position + tilt, ignoring axial spin) checks in parallel, ending recovery on whichever triggers first.
- **Walkthroughs:** Every side-by-side video compares a disturbed rollout against its clean twin on the identical scene and geometry.

## Explore Individual Tasks

:::task-cards
