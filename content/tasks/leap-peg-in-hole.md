---
title: LEAP Dexterous Peg-in-Hole
eyebrow: Task Reference
subtitle: High-DoF anthropomorphic manipulation separating world-frame palm transport from palm-frame coupled tripod aperture and rim clearing.
---

## Task Card & Physical Regime

**LEAP Dexterous Peg-in-Hole** applies the six-stage pipeline to a 23-DoF anthropomorphic system: a 7-DoF xArm7 arm carrying a 16-DoF LEAP hand. The hand reaches around a cylindrical peg, closes a coordinated tripod grasp, transports the peg above a receiver bore, aligns and refines its pose, and seats it to depth.

| Property | Specification |
| --- | --- |
| **Robot** | xArm7 (7-DoF) + 16-DoF LEAP Hand (23 DoF total; gentler 20 N warning / 40 N hard load ceiling) |
| **Geometric scale** | Live peg diameter $D$ (palm translation capped at 60 mm; coupled tripod aperture configured cap 8 mm per fingertip within the 10 mm shared finger limit) |
| **Active phases (8)** | `reach`, `approach`, `close`, `lift`, `transfer`, `align`, `refine`, `seat` |
| **Control groups** | Palm `XY` and palm `Z` (all 8 active phases), palm `tilt` (`align`, `refine`, `seat`), coupled tripod aperture (`approach`, `close`) |
| **Backtrack phases** | `clear_rim` (receiver rim catch) and `reopen` (missed grasp or slip) |
| **Terminal phases** | `unload`, `release`, `withdraw`, `observe` |

:::diagram assets/diagrams/task-leap-phases.svg Phase state machine and control groups for LEAP Dexterous Peg-in-Hole, separating world-frame palm motion from palm-frame coupled tripod fingertip aperture.
:::

## Methodological Highlights

- **World-frame palm + palm-frame coupled tripod aperture:** palm `XY` and palm `Z` span all eight active phases (including `approach` and `close`), with raised seating multipliers ($0.40D$ planar `XY`, $0.25D$ vertical `Z`) paired with light bore-region palm `tilt` (`align`, `refine`, `seat`). Because palm groups and the coupled tripod-aperture group belong to the same dexterous-hand command family and act on disjoint physical targets, they combine smoothly during `approach` and `close`—with tripod aperture perturbing the thumb, index, and middle fingertips radially in palm-local coordinates (gain-normalized across fingertip targets). Starting at `lift`, the tripod-aperture group is disabled so no direct finger-aperture perturbations are applied during transport or insertion (palm disturbances can still challenge grasp stability).
- **Gentler dexterous contact thresholds:** Stage 5 applies tighter contact-load rules for the anthropomorphic hand (**20 N** warning threshold for sustained 0.25 s runs and **40 N** single-action hard ceiling) than for the parallel-jaw YAM arm (35 N / 70 N).
- **Object-only re-convergence for in-hand shifts:** lifting off a receiver rim (`clear_rim`, executed by lifting and re-aligning the palm while maintaining the tripod grasp) often leaves a subtle, valid shift in how the peg rests inside the fingers. Stage 6's post-handoff object-only re-convergence criterion detects when the peg itself rejoins the clean twin's path into the bore so valid dexterous recoveries trim cleanly instead of running to episode end.

## Visual Walkthrough

The episode below injects a disturbance during `seat` ($k_{\text{start}} = 113$, $k_{\text{end}} = 123$, $L_{\text{inj}} = 10$ steps; 11.6 mm palm and 7.1 mm peg deviation at handoff). The peg catches on the receiver rim; immediately at handoff, the expert executes a single `clear_rim` backtrack, re-aligns the peg above the bore, seats it to depth, and triggers object-only re-convergence at $t_{\text{reconv}} = 139$ ($t_{\text{trim}} = 147$, 24 kept actions, 16 valid windows).

:::video-sync assets/data/task_leap_walkthrough.json Clean nominal twin vs. disturbed recovery rollout on LEAP Dexterous Peg-in-Hole, showing rim-catch clearing via a single backtrack and object-only re-convergence.
:::
