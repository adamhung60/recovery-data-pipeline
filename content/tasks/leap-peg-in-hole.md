---
title: LEAP Dexterous Peg-in-Hole
eyebrow: Task Reference
subtitle: A 23-DoF arm-and-hand system pinches a peg with three fingers and inserts it into a hole while perturbing palm and grip separately.
---

## Task Card

A 7-DoF arm carries a 16-DoF LEAP hand that pinches a cylindrical peg with its thumb, index, and middle fingers, carries it above a receiver bore, aligns it, and seats it to depth.

| Property | Specification |
| --- | --- |
| **Robot** | 7-DoF xArm7 + 16-DoF LEAP Hand (23 DoF total) |
| **Contact limits** | Gentler dexterous limits: 20 N warning (sustained 0.25 s), 40 N single-step hard ceiling |
| **Geometric scale** | Per-episode peg diameter $D$; palm caps up to 60 mm, tripod fingertips up to 8 mm |
| **Active phases (8)** | `reach`, `approach`, `close`, `lift`, `transfer`, `align`, `refine`, `seat` |
| **Control groups** | Palm `XY`, `Z`: all active phases · palm `tilt`: `align`, `refine`, `seat` · tripod aperture: `approach`, `close` |
| **Backtrack phases** | `clear_rim` (receiver rim catch), `reopen` (missed grasp or slip) |
| **Terminal phases** | `unload`, `release`, `withdraw`, `observe` |

:::diagram assets/diagrams/task-leap-phases.svg Phase progression and control groups separating world-frame palm transport from palm-frame coupled tripod aperture.
:::

## Key Adaptations

Separating arm motion from coordinated finger spread keeps high-DoF disturbances smooth and physically coherent.

- **World-frame palm vs. palm-frame aperture:** Palm `XY` and `Z` act in world coordinates across all active phases (with raised seating multipliers of $0.40D$ and $0.25D$), paired with bore-region palm `tilt`. During `approach` and `close`, one coupled aperture command spreads or closes all three fingertips radially in the palm frame; from `lift` onward, direct aperture perturbations turn off while palm disturbances still challenge grasp stability.
- **Gentler contact thresholds:** Stage 5 lowers sustained warning and hard force limits to 20 N and 40 N to match the anthropomorphic hand.
- **Tolerating in-hand shifts:** Lifting off a rim (`clear_rim`) can slightly shift how the peg sits in the fingers. Stage 6's object-focused re-convergence check trims the clip as soon as the peg itself rejoins the clean twin's path, even if the palm stays slightly offset.

## Visual Walkthrough

A 10-step disturbance during `seat` ($k_{\text{start}} = 113$, $k_{\text{end}} = 123$) shifts the palm by 11.6 mm and the peg by 7.1 mm onto the receiver rim. At handoff, the expert executes one `clear_rim` backtrack and seats the peg cleanly.

Object-focused re-convergence triggers at $t_{\text{reconv}} = 139$, after exiting the `clear_rim` handoff phase and re-entering `seat`. Trimming at $t_{\text{trim}} = 147$ keeps 24 actions and 16 valid training windows.

:::video-sync assets/data/task_leap_walkthrough.json Clean twin beside the disturbed rollout showing a single `clear_rim` backtrack and object-focused re-convergence.
:::
