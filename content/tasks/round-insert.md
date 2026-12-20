---
title: Round Peg-in-Hole
eyebrow: Task Reference
subtitle: Rigid-grasp circular insertion on a 6-DoF parallel-jaw arm with peg-diameter-scaled disturbances and rim-catch lift-and-realign recovery.
---

## Task Card & Physical Regime

**Round Peg-in-Hole** is the running example traced throughout Stages 1–6. A 6-DoF YAM arm with a parallel jaw picks a cylindrical peg, transfers it above a circular receiver bore, aligns its axis, and inserts it to full depth.

| Property | Specification |
| --- | --- |
| **Robot** | YAM 6-DoF arm + parallel gripper (35 N warning / 70 N hard load ceiling) |
| **Geometric scale** | Live peg diameter $D$ (length caps scale proportionally with $D$ up to the 60 mm physical ceiling) |
| **Active phases** | `approach_above_part`, `descend_to_grasp`, `close_grasp`, `lift_part`, `transfer_above_bore`, `align_above_bore`, `insert_into_bore` |
| **Control groups** | Planar `XY` (all 7 active phases), vertical `Z` (all except `close_grasp`), bore `tilt` (`align_above_bore`, `insert_into_bore`) |
| **Omitted controls** | Axial twist (circular symmetry) and jaw opening |
| **Backtrack phases** | `retract_for_regrasp` (missed grasp) and `lift_for_realign` (bore rim catch) |
| **Slip-guard scope** | Active on `lift_part` and `transfer_above_bore`; disabled on `align_above_bore` and `insert_into_bore` |

:::diagram assets/diagrams/task-round-insert-phases.svg Control group coverage across the seven active phases of Round Peg-in-Hole, illustrating per-group boundary clamping at grasp closure and bore-only tilt.
:::

## Methodological Highlights

- **Per-group boundary clamping:** vertical `Z` is disallowed during `close_grasp`. When a compound disturbance containing `XY` and `Z` crosses from `descend_to_grasp` into `close_grasp`, vertical error clamps to zero while lateral misalignment continues across the boundary. An isolated `Z` disturbance stops at the boundary.
- **Disabled slip guard at the bore rim:** keeping the 3.5 mm rigid-grasp slip guard active during carry (`lift_part`, `transfer_above_bore`) detects excessive carry slip after physics execution and limits further open-loop exposure, while disabling it during `align_above_bore` and `insert_into_bore` avoids prematurely ending injection before natural rim contact occurs.
- **Two calibrated bottlenecks:** Stage 3 open-loop probing identifies grasp descent/closure and bore rim alignment as the primary failure bottlenecks while maintaining diversity-floor coverage across free-space phases.

## Visual Walkthrough

This is the same flagship `align_above_bore` episode examined in Stages 4 and 6 ($k_{\text{start}} = 75$, $k_{\text{end}} = 87$, $t_{\text{reconv}} = 97$, $t_{\text{trim}} = 105$). The smoothstep disturbance shifts the peg onto the bore rim; at handoff, the expert executes a single `lift_for_realign` backtrack, re-centers over the bore, and reaches post-handoff object-only re-convergence during bore realignment at step 97 before completing insertion.

:::video-sync assets/data/task_round_insert_walkthrough.json Clean nominal twin vs. disturbed recovery rollout on Round Peg-in-Hole. Click the phase bar to inspect the rim catch and lift-and-realign recovery.
:::
