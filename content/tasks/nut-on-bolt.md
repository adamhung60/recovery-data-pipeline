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
| **Shared global ceilings** | 20 mm `XY`, 15 mm `Z`, 9° `tilt`, 10° `yaw` |
| **Active phases (13)** | `approach`, `lower`, `close`, `lift`, `transfer`, `seat`, `drive`, `open_reset`, `clear_reset`, `rotate_reset`, `approach_hex`, `regrip`, `finish` |
| **Control groups** | `XY`: all active · `Z`: all except `close`, `regrip` · `tilt`: `transfer`, `seat`, `drive`, `approach_hex`, `finish` · `yaw`: all except `lift`, `transfer`, `seat` |
| **Backtrack phases** | `reopen` (missed pickup), `clear_thread` (misaligned seating), `reopen_hex` (misaligned regrip) |
| **Terminal phases** | `release`, `withdraw`, `observe` |
| **Success check** | `thread_progress` verifies threading depth on the bolt |

:::diagram assets/diagrams/task-nut-on-bolt-phases.svg Multi-stroke phase graph covering pickup, seating, both torque strokes, intermediate wrist reset and regrip, and Stage 2 cap tightening summary.
:::

## Key Adaptations

Six-fold symmetry, wide deliberate wrist turns, and tight thread contact shaped both the expert rules and the physical limits.

- **Hex symmetry and wrist turns:** Equivalent grips repeat every 60°, so the 10° global `yaw` ceiling stays well inside one hex flat. Because each planned stroke turns the wrist 120°, Stage 5 raises the non-backtrack rotation limit from 105° to 155°.
- **Continuous mid-stroke recovery:** Following Stage 1's recovery rules keeps mid-stroke corrections smooth without freezing a disturbed grip offset or restarting a 120° turn from zero speed.

## Automated Cap Tightening

Stage 2 kept all 39 enabled `(phase, group)` pairs active and tightened only **8 pairs**, strictly during tight contact (`close`, `seat`, and `drive`). The remaining 31 pairs stay at 100% of the global ceilings:

| Phase | Control group | Global ceiling | Effective cap |
| --- | --- | ---: | ---: |
| `close` | `XY` | 20 mm | 15.0 mm |
| `seat` | `XY` | 20 mm | 16.0 mm |
| `seat` | `Z` | 15 mm | 12.0 mm |
| `seat` | `tilt` | 9° | 5.4° |
| `drive` | `XY` | 20 mm | 8.8 mm |
| `drive` | `Z` | 15 mm | 12.0 mm |
| `drive` | `tilt` | 9° | 7.2° |
| `drive` | `yaw` | 10° | 8.0° |

## Phase Budget

Seating the nut and driving both torque strokes receive **64.25%** of recovery practice, while all five intermediate reset and regrip helper phases share just **6.25%** combined. Grouping the two repeated torque strokes and their wrist reset into **one** physical stage prevents the extra helper phases from inflating threading's budget (235.5 median frames total):

| Phase | Median frames | Gemini | GPT | Consensus $P(\phi)$ |
| --- | ---: | ---: | ---: | ---: |
| `approach` | 27.5 | 1.5% | 1.0% | 1.25% |
| `lower` | 10.0 | 4.5% | 2.5% | 3.5% |
| `close` | 8.0 | 11.0% | 12.0% | 11.5% |
| `lift` | 15.0 | 8.0% | 9.5% | 8.75% |
| `transfer` | 19.0 | 5.0% | 4.0% | 4.5% |
| `seat` | 21.0 | 30.0% | 26.0% | 28.0% |
| `drive` | 34.0 | 16.5% | 18.0% | 17.25% |
| `open_reset` | 8.0 | 1.1% | 1.0% | 1.05% |
| `clear_reset` | 9.0 | 0.8% | 0.8% | 0.8% |
| `rotate_reset` | 35.0 | 0.8% | 0.8% | 0.8% |
| `approach_hex` | 7.0 | 1.1% | 1.4% | 1.25% |
| `regrip` | 8.0 | 2.2% | 2.5% | 2.35% |
| `finish` | 34.0 | 17.5% | 20.5% | 19.0% |
| **Total** | **235.5** | **100%** | **100%** | **100%** |

## Visual Walkthrough

A compound disturbance (`XY`, `Z`, and `tilt`) builds from $t_{\text{start}} = 91$ to handoff during `seat` at $t_{\text{handoff}} = 99$, offsetting the end effector by 13.4 mm and the nut by 16.7 mm. The expert re-centers the nut without backtracking and completes both torque strokes.

Full-state re-convergence triggers at $t_{\text{reconv}} = 105$. Trimming at $t_{\text{trim}} = 113$ keeps 14 actions and yields 6 valid training windows.

:::video-sync assets/data/task_nut_on_bolt_walkthrough.json Clean twin beside the disturbed rollout from seating misalignment through both cyclic torque strokes.
:::
