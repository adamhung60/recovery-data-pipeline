---
title: Four Benchmark Tasks
eyebrow: Tasks Reference
subtitle: Four manipulation tasks show how the v4 recovery pipeline adapts across different robots, object shapes, and contact regimes.
---

## One Pipeline, Four Tasks

Each task provides its own reactive expert, task phases, and mistake directions (Stage 1). Stages 2–6 run the same procedures across every task, using per-task safety thresholds such as contact force limits, slip guards, and rotation bounds.

| Task | Robot | Geometric scale $D$ | Key adaptation |
| --- | --- | --- | --- |
| **Round Peg-in-Hole** | YAM (6-DoF + jaws) | Peg diameter | Stage 2 slip guard active on carry phases and off at the bore |
| **Planar Push-to-Zone** | YAM (6-DoF + jaws) | Footprint circumdiameter | Tool heading perturbed; non-prehensile sliding contact |
| **Hex Nut Threading** | YAM (6-DoF + jaws) | Outer nut diameter | Yaw kept well below $30^\circ$ hex half-period; continuous mid-stroke recovery |
| **LEAP Dexterous Peg-in-Hole** | xArm7 + LEAP (23 DoF) | Peg diameter | World-frame palm and palm-frame tripod aperture perturbed separately; gentler force limits |

## Rules Shared Across Every Task

- **Geometry scaling:** Length caps scale with per-episode dimension $D$ up to a fixed ceiling, then Stage 2 validates them.
- **Per-phase 80/20 weighting:** Stage 3 assigns 80% weight from either closed-loop policy failures or multi-axis simulator sensitivity and splits 20% evenly across enabled phases.
- **Handoff-anchored timing:** Stage 4 picks $t_{\text{handoff}}$ inside the target phase and counts backward so each active group ramps smoothly over its contiguous allowed suffix, peaking right at handoff.
- **Pre-collection verification:** Every profile runs through Stage 5's pilot verification gate (storyboards, phase alignment, and task-applicable conflict checks) before full collection.
- **Full-state trimming & 50/50 packing:** Stage 6 requires sustained clean-twin agreement across object position and tilt, end-effector pose, and gripper or finger joint state (bounded before terminal phases, with a 48-step active ceiling) and targets a 50/50 window-matched split.

## Explore Individual Tasks

:::task-cards
