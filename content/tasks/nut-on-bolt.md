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

Six-fold symmetry, wide deliberate wrist turns, and tight contact threading shaped both the task limits and the Stage 1 expert rules.

- **Hex symmetry & torque strokes:** Equivalent grips repeat every $60^\circ$, so `yaw` bounds stay well below $30^\circ$. Because each planned stroke turns the wrist $120^\circ$, Stage 5 raises the non-backtrack rotation limit from $105^\circ$ to $155^\circ$.
- **Continuous mid-stroke recovery:** Applying the Stage 1 recovery rules keeps mid-stroke recovery smooth without freezing a disturbed grip offset or restarting a $120^\circ$ stroke from zero speed.
- **Policy vs. simulator calibration:** Policy calibration stops early at about 23% of full training and assigns **34.6%** target phase weight to `seat`, whereas open-loop multi-axis simulator probes allocate only **2.9%** there—highlighting how closed-loop failures can differ from open-loop sensitivity.

## Visual Walkthrough

A compound disturbance (`XY`, `Z`, and `tilt`) ramps from $t_{\text{start}} = 91$ to handoff during `seat` at $t_{\text{handoff}} = 99$, offsetting the end effector by 13.4 mm and the nut by 16.7 mm. The expert re-centers the nut without backtracking and completes both strokes.

Full-state re-convergence triggers at $t_{\text{reconv}} = 105$. Trimming at $t_{\text{trim}} = 113$ keeps 14 actions and 6 valid training windows.

:::video-sync assets/data/task_nut_on_bolt_walkthrough.json Clean twin beside the disturbed rollout from seating misalignment through both cyclic torque strokes.
:::
