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
| **Slip guard** | 3.5 mm during `lift_part` and `transfer_above_bore` in Stage 2 cap validation; off during `align_above_bore` and `insert_into_bore` |

:::diagram assets/diagrams/task-round-insert-phases.svg Control coverage across active phases: `Z` pauses only during grasp closure, and `tilt` turns on at bore alignment.
:::

## Key Adaptations

Each mistake direction turns on only where it makes physical sense, and the grip-slip guard turns off near the hole so rim catches can develop naturally.

- **Pause vertical nudges during grasping:** Excluding `Z` during `close_grasp` prevents driving fingers into the table; `Z` resumes in `lift_part`.
- **Carry slip vs. rim contact:** During Stage 2 cap validation, keeping the 3.5 mm slip guard active on carry phases catches excessive grasp slip while leaving it off at the bore lets realistic rim catches occur.
- **v4 calibration comparison:** In the v4 study, multi-axis simulator probes highlighted `close_grasp` (32%), `align_above_bore` (31%), and `insert_into_bore` (23%), while policy calibration concentrated 83% on `align_above_bore` (stopping early at about 23% of full training), each keeping a 2.9% uniform floor on other phases.
- **v4 empirical lesson (88.2% Sim / 77.8% Policy vs. 92.5% v2, 72.0% nominal):** Backward handoffs inside the short 8-step open-air hover (`align_above_bore`) often finished before the peg touched the rim, dropping 90th-percentile handoff force from 12.3 N (v2) to 5.6 N (Sim) and 4.6 N (Policy) and collapsing realign backtracks from 21.9% to 1.1% (Sim) and 0.16% (Policy). Excluding `insert_into_bore` from the alignment failure stage also starved insertion (2.9%) and grasping in policy calibration (21 vs. 6 grasp failures). Future insertion runs should anchor handoffs directly inside rim contact (`insert_into_bore`), group `align_above_bore` + `insert_into_bore` + `lift_for_realign` together, and enforce a minimum effective grasp mix ($\ge 0.85\times$ nominal).

## Visual Walkthrough

A disturbance ramps over $[75, 87)$ into `align_above_bore` ($t_{\text{start}} = 75$, $t_{\text{handoff}} = 87$), shifting the peg onto the bore rim (11.5 mm end-effector and 9.5 mm peg offset at handoff). At handoff, the expert runs one `lift_for_realign` backtrack and re-centers over the hole.

The rollout rejoins the clean twin at $t_{\text{reconv}} = 97$ after re-centering in `align_above_bore`. Trimming at $t_{\text{trim}} = 105$ keeps 18 actions (19 frames) and yields 10 valid training windows.

:::video-sync assets/data/task_round_insert_walkthrough.json Clean twin beside the disturbed rollout showing the rim catch, single `lift_for_realign` backtrack, and recovery.
:::
