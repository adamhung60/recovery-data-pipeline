---
title: Hex Nut Threading
eyebrow: Task Reference
subtitle: Long-horizon manipulation with cyclic wrist resets, tight thread clearance, and disturbances covering every active phase.
---

## Task Card & Physical Regime

In **Hex Nut Threading**, the YAM arm picks up a hexagonal nut, transfers and seats it onto a threaded stud, executes a first torque stroke (`drive`), opens and unwinds its wrist (`open_reset`, `clear_reset`, `rotate_reset`), re-approaches and re-grips the hex flats (`approach_hex`, `regrip`), and completes the final threading stroke (`finish`).

| Property | Specification |
| --- | --- |
| **Robot** | YAM 6-DoF arm + parallel gripper (35 N warning / 70 N hard load ceiling; $155^\circ$ non-backtrack orientation excursion allowance) |
| **Geometric scale** | Live outer nut diameter $D$ (length caps scale proportionally up to the 60 mm ceiling; yaw stays well below $30^\circ$ for $60^\circ$ hex symmetry) |
| **Active phases (13)** | `approach`, `lower`, `close`, `lift`, `transfer`, `seat`, `drive`, `open_reset`, `clear_reset`, `rotate_reset`, `approach_hex`, `regrip`, `finish` |
| **Control groups** | Planar `XY` (all 13 active phases), vertical `Z` (all except `close`, `regrip`), `tilt` (`transfer`, `seat`, `drive`, `approach_hex`, `finish`), `yaw` (all except `lift`, `transfer`, `seat`) |
| **Backtrack phases** | `reopen` (missed pickup), `clear_thread` (misaligned seating), `reopen_hex` (misaligned regrip) |
| **Terminal phases** | `release`, `withdraw`, `observe` |

:::diagram assets/diagrams/task-nut-on-bolt-phases.svg Multi-stroke phase state machine for Hex Nut Threading covering initial pickup, thread seating, cyclic wrist reset, hex regrip, and final torque stroke.
:::

## Methodological Highlights

- **Coverage across cyclic phases:** disturbances span all 13 non-terminal active phases—including pickup, seating, both threading strokes (`drive`, `finish`), and the intermediate wrist-reset and hex-regrip phases—so Stage 2's pre-ladder coverage check reports zero uncovered active phases.
- **Boundary clamping at closure and regrip:** vertical `Z` is disallowed during `close` and `regrip`, and `tilt` is disallowed during `regrip`. When a compound disturbance crosses from `lower` into `close` or from `approach_hex` into `regrip`, disallowed vertical or tilt components clamp to zero while any selected `XY` and `yaw` components continue across the boundary (an isolated `Z` or `tilt` disturbance ends at the boundary).
- **Hex symmetry & torque-stroke excursion:** rotational yaw bounds stay well below $30^\circ$ so disturbances test genuine misalignment rather than snapping onto an adjacent pair of $60^\circ$ hex flats. Stage 5's non-backtrack end-effector orientation excursion allowance (relative to handoff) is raised from $105^\circ$ to **$155^\circ$** to accommodate planned $120^\circ$ torque strokes.

## Visual Walkthrough

The side-by-side rollout below injects a compound disturbance during `seat` ($k_{\text{start}} = 91$, $k_{\text{end}} = 99$, $L_{\text{inj}} = 8$ steps; 13.4 mm end-effector and 16.7 mm nut deviation at handoff). Immediately at handoff, the reactive expert re-centers the nut over the stud without needing a backtrack, achieves full-pose re-convergence at $t_{\text{reconv}} = 105$ ($t_{\text{trim}} = 113$, 14 kept actions, 6 valid windows), and completes both cyclic threading strokes.

:::video-sync assets/data/task_nut_on_bolt_walkthrough.json Clean nominal twin vs. disturbed recovery rollout on Hex Nut Threading, showing recovery from a seating misalignment through both cyclic threading strokes.
:::
