---
title: Four Benchmark Tasks
eyebrow: Tasks Reference
subtitle: Four manipulation tasks show how the same six-stage pipeline adapts across different robots, object shapes, and contact regimes.
---

## One Pipeline, Four Tasks

Each task provides its own reactive expert, phase list, and eligible mistake directions in Stage 1. Stages 2 through 6 run the exact same procedures on every task, using robot-appropriate contact force limits.

Stage 2 starts every task from the same shared global ceilings and tightens limits only where tight contact requires it. Across all four tasks, every enabled phase-and-group pair stays enabled:

| Task | Robot | Stage 2 caps tightened | Key physical adaptation |
| --- | --- | --- | --- |
| **Round Peg-in-Hole** | YAM 6-DoF + parallel jaws | 0 of 15 | All axes keep full global ceilings through grasping, alignment, and insertion; rim catches trigger lift-and-realign recovery. |
| **Planar Push-to-Zone** | YAM 6-DoF + parallel jaws | 0 of 8 | Non-prehensile tabletop pushing with `XY` and tool-heading `yaw`; 88.0% of budget focuses on `push`. |
| **Hex Nut Threading** | YAM 6-DoF + parallel jaws | 8 of 39 | Tighter limits apply strictly in `close`, `seat`, and `drive`; both torque strokes and wrist resets share one physical stage. |
| **LEAP Dexterous Peg-in-Hole** | xArm7 + 16-DoF LEAP Hand (23 DoF) | 9 of 21 | Separates world-frame palm motion from palm-frame tripod aperture; tighter limits apply strictly in `close`, `refine`, and `seat`. |

## Rules Shared Across Every Task

Every benchmark task uses the exact same pipeline mechanics from setup through final packing:

- **Shared global ceilings and physics tightening:** Every task starts from 20 mm `XY`, 15 mm `Z`, 9° `tilt`, 10° `yaw`, and 9 mm aperture, and Stage 2 lowers limits only where single-axis or joint physics checks require it.
- **Stage-first blind agent budget:** Gemini and GPT independently read clean-run physics tables and expert code, budget across major physical stages first, and average their phase shares with zero policy rollouts.
- **Handoff-anchored ramp-and-hold:** Stage 4 picks the target handoff first, steps backward 6 to 12 control steps, ramps smoothly over 55% of each group's allowed suffix, and holds peak error for the remaining 45% into handoff.
- **Headless pilot gate:** Stage 5 audits a pilot batch before RGB rendering, enforcing terminal-frame, clip-length, contact, and parallel-jaw action-consistency checks.
- **Full-state trimming and direct 50/50 packing:** Stage 6 trims against the clean twin across object position and tilt, end-effector pose, and gripper or finger joints (capped at 48 active recovery steps), then packs whole clean demonstrations and trimmed clips directly to a 50/50 window split.

## Explore Individual Tasks

Choose a task below to inspect its disturbance limits, stage-first phase budget, and recovery walkthrough.

:::task-cards
