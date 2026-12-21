---
title: Hex Nut Threading
eyebrow: Task Reference
subtitle: A robot arm threads a hex nut onto a bolt in two torque strokes, releasing and unwinding its wrist between turns.
---

## Task Card

The arm picks up a six-sided nut, seats it on a threaded bolt, and turns it one stroke. It then opens, lifts clear, unwinds its wrist, regrips the hex flats, and turns the final stroke.

| Property | Specification |
| --- | --- |
| **Robot** | YAM 6-DoF arm with parallel-jaw gripper |
| **Contact limits** | 35 N warning (sustained 0.25 s), 70 N single-step hard ceiling |
| **Geometric scale** | Per-episode outer nut diameter $D$; length caps scale with $D$ up to 60 mm |
| **Active phases (13)** | `approach`, `lower`, `close`, `lift`, `transfer`, `seat`, `drive`, `open_reset`, `clear_reset`, `rotate_reset`, `approach_hex`, `regrip`, `finish` |
| **Control groups** | `XY`: all active · `Z`: all except `close`, `regrip` · `tilt`: `transfer`, `seat`, `drive`, `approach_hex`, `finish` · `yaw`: all except `lift`, `transfer`, `seat` |
| **Backtrack phases** | `reopen` (missed pickup), `clear_thread` (misaligned seating), `reopen_hex` (misaligned regrip) |
| **Terminal phases** | `release`, `withdraw`, `observe` |
| **Success check** | `thread_progress` (verifies threading depth on the bolt) |

:::diagram assets/diagrams/task-nut-on-bolt-phases.svg Multi-stroke phase graph covering pickup, seating, both torque strokes, and the intermediate wrist reset and regrip.
:::

## Key Adaptations

Two physical features of threading—six-fold symmetry and large deliberate wrist turns—shape the task's limits.

- **Full cyclic coverage:** Disturbances span all 13 active phases, including wrist resets and regrips, with `Z` pausing automatically whenever closing or regripping on the flats.
- **Hex symmetry:** Equivalent grips repeat every $60^\circ$, so `yaw` bounds stay well below $30^\circ$ to test genuine misalignment instead of snapping onto adjacent flats.
- **Torque-stroke rotation:** Because each planned torque stroke rotates the wrist $120^\circ$, Stage 5's non-backtrack rotation allowance from handoff is raised from the default $105^\circ$ to $155^\circ$.

## Visual Walkthrough

A compound disturbance during `seat` ($k_{\text{start}} = 91$, $k_{\text{end}} = 99$, combining `XY`, `Z`, and `tilt`) offsets the end effector by 13.4 mm and the nut by 16.7 mm at handoff. The expert re-centers the nut without backtracking and completes both strokes.

Robot-and-object re-convergence triggers at $t_{\text{reconv}} = 105$. Trimming at $t_{\text{trim}} = 113$ keeps 14 actions and 6 valid training windows.

:::video-sync assets/data/task_nut_on_bolt_walkthrough.json Clean twin beside the disturbed rollout from seating misalignment through both cyclic torque strokes.
:::
