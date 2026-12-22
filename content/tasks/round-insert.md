---
title: Round Peg-in-Hole
eyebrow: Task Reference
subtitle: A robot arm picks up a cylindrical peg and inserts it into a matching hole, keeping 100% of the shared global ceilings across all active phases.
---

## Task Card

A 6-DoF arm grasps a round peg, carries it above a matching hole, aligns it, and slides it in. Small errors during grasping or alignment can miss the peg or catch it on the hole rim.

| Property | Specification |
| --- | --- |
| **Robot** | YAM 6-DoF arm with parallel-jaw gripper |
| **Contact limits** | 35 N warning (sustained 0.25 s), 70 N single-step hard ceiling |
| **Shared global ceilings** | 20 mm `XY`, 15 mm `Z`, 9° `tilt` |
| **Active phases (7)** | `approach_above_part`, `descend_to_grasp`, `close_grasp`, `lift_part`, `transfer_above_bore`, `align_above_bore`, `insert_into_bore` |
| **Control groups** | `XY`: all active phases · `Z`: all except `close_grasp` · `tilt`: `align_above_bore`, `insert_into_bore` (`yaw` and jaw opening omitted) |
| **Backtrack phases** | `retract_for_regrasp` (missed grasp), `lift_for_realign` (rim catch) |
| **Terminal phases** | `release`, `withdraw`, `released_stability` |

:::diagram assets/diagrams/task-round-insert-phases.svg Control coverage across active phases: `Z` pauses only during grasp closure, `tilt` turns on near the bore, and all 15 enabled pairs keep 100% of the global ceilings.
:::

## Key Adaptations

Mistakes activate only where they make physical sense, and Stage 2 confirms the robot can safely recover across the full shared ceilings.

- **Pause vertical nudges during grasping:** Excluding `Z` during `close_grasp` prevents driving the gripper fingers into the table; `Z` resumes during `lift_part`.
- **Full global ceilings retained:** Across all 15 enabled `(phase, group)` pairs, Stage 2 single-axis tightening and realistic joint checks kept 100% of the ceilings—20 mm `XY`, 15 mm `Z`, and 9° `tilt`—with zero pairs tightened and zero disabled.

## Phase Budget

Alignment and insertion take **62.5%** of recovery practice, while grasp closure and lifting take another **25.5%**. Gemini and GPT independently allocated 100% across major physical stages first using clean-run statistics (79 median frames total) and the expert controller code:

| Phase | Median frames | Gemini | GPT | Consensus $P(\phi)$ |
| --- | ---: | ---: | ---: | ---: |
| `approach_above_part` | 17 | 2.0% | 1.5% | 1.75% |
| `descend_to_grasp` | 11 | 7.0% | 3.5% | 5.25% |
| `close_grasp` | 8 | 13.0% | 18.0% | 15.5% |
| `lift_part` | 11 | 8.0% | 12.0% | 10.0% |
| `transfer_above_bore` | 12 | 5.0% | 5.0% | 5.0% |
| `align_above_bore` | 8 | 23.0% | 22.0% | 22.5% |
| `insert_into_bore` | 12 | 42.0% | 38.0% | 40.0% |
| **Total** | **79** | **100%** | **100%** | **100%** |

## Visual Walkthrough

A disturbance builds from step 75 until the expert takes over during `align_above_bore` at step 87, shifting the end effector by 11.5 mm and the peg by 9.5 mm onto the bore rim. At handoff, the expert runs one `lift_for_realign` backtrack and re-centers above the hole.

The recovery rejoins the clean twin at step 97 after re-centering in `align_above_bore`. Trimming at step 105 keeps 18 actions (19 frames) and yields 10 valid training windows.

:::video-sync assets/data/task_round_insert_walkthrough.json Clean twin beside the disturbed rollout showing the rim catch, single `lift_for_realign` backtrack, and recovery.
:::
