---
title: Round Peg-in-Hole
eyebrow: Task Reference
subtitle: A robot arm picks up a cylindrical peg and inserts it into a circular hole, with mistakes sized to the peg's diameter.
---

## Task Card

A 6-DoF arm grabs a round peg, carries it above a matching hole, lines it up, and slides it in. Every stage page uses this task as its running example.

| Property | Specification |
| --- | --- |
| **Robot** | YAM 6-DoF arm with parallel-jaw gripper |
| **Contact limits** | 35 N warning (sustained 0.25 s), 70 N single-step hard ceiling |
| **Geometric scale** | Per-episode peg diameter $D$; length caps scale with $D$ up to 60 mm |
| **Active phases** | `approach_above_part`, `descend_to_grasp`, `close_grasp`, `lift_part`, `transfer_above_bore`, `align_above_bore`, `insert_into_bore` |
| **Control groups** | `XY`: all active phases · `Z`: all except `close_grasp` · `tilt`: `align_above_bore`, `insert_into_bore` (`yaw` and jaw opening omitted) |
| **Backtrack phases** | `retract_for_regrasp` (missed grasp), `lift_for_realign` (rim catch) |
| **Terminal phases** | `release`, `withdraw`, `released_stability` |
| **Slip guard** | 3.5 mm during `lift_part` and `transfer_above_bore`; off during `align_above_bore` and `insert_into_bore` |

:::diagram assets/diagrams/task-round-insert-phases.svg Control coverage across active phases: `Z` pauses only during grasp closure, and `tilt` turns on at bore alignment.
:::

## Key Adaptations

Each mistake direction turns on only where it makes physical sense, and the grip-slip guard turns off near the hole so rim contact is not cut short.

- **Pause vertical nudges during grasping:** Excluding `Z` during `close_grasp` prevents driving fingers into the table; `Z` resumes in `lift_part`.
- **Carry slip vs. rim contact:** Keeping the 3.5 mm slip guard active during transport hands control back early if the peg slips in the jaws, while turning it off at the bore lets realistic rim catches develop.
- **Two calibrated bottlenecks:** Stage 3 focuses sampling on grasp descent/closure and bore-rim alignment, while the 20% uniform floor keeps open-air transit in play.

## Visual Walkthrough

A disturbance during `align_above_bore` ($k_{\text{start}} = 75$, $k_{\text{end}} = 87$) shifts the peg onto the bore rim (11.5 mm end-effector and 9.5 mm peg offset at handoff). At handoff, the expert runs one `lift_for_realign` backtrack and re-centers over the hole.

Object-focused re-convergence triggers first at $t_{\text{reconv}} = 97$, after exiting the `lift_for_realign` handoff phase and re-centering in `align_above_bore`. Trimming at $t_{\text{trim}} = 105$ keeps 18 actions (19 frames) and yields 10 valid training windows.

:::video-sync assets/data/task_round_insert_walkthrough.json Clean twin beside the disturbed rollout showing the rim catch, single `lift_for_realign` backtrack, and recovery.
:::
