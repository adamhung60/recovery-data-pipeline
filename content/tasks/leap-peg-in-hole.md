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

Separating arm transport from coordinated finger spread keeps high-DoF disturbances smooth and exposes non-translational bottlenecks like palm tilt.

- **World-frame palm transport:** Palm `XY` and `Z` act in world coordinates across all active phases (with raised seating multipliers of $0.40D$ and $0.25D$), paired with bore-region palm `tilt`.
- **Palm-frame tripod aperture:** During `approach` and `close`, one coupled aperture command spreads or closes all three fingertips radially in the palm frame; from `lift` onward, direct aperture disturbances stop while palm perturbations still challenge grasp stability.
- **Multi-axis tilt sensitivity:** Multi-axis simulator probes catch critical palm-tilt fragility during `seat` without training a policy first, whereas policy calibration waits until about 58% of full training before its failure distribution stabilizes.
- **Full-state dexterous trimming:** Requiring finger joint positions, palm pose, and peg position and tilt to match the clean twin prevents premature trimming when the peg sits crookedly inside the tripod grasp.
- **v4 empirical outcome (97.5% new high):** Because LEAP grouped `refine` and `seat` together in failure classification, policy calibration preserved real rim-contact recovery and reached **97.5%** across 400 unseen resets (beating v4 Multi-Axis Sim at **95.0%**, v2 at **96.2%**, and clean nominal at **73.2%**).

## Visual Walkthrough

A 10-step disturbance ramps from $t_{\text{start}} = 113$ to handoff during `seat` at $t_{\text{handoff}} = 123$, shifting the palm by 11.6 mm and the peg by 7.1 mm onto the receiver rim. At handoff, the expert executes one `clear_rim` backtrack and seats the peg cleanly.

Re-convergence occurs at $t_{\text{reconv}} = 139$ after re-entering `seat`. Trimming at $t_{\text{trim}} = 147$ keeps 24 actions and 16 valid training windows.

:::video-sync assets/data/task_leap_walkthrough.json Clean twin beside the disturbed rollout showing a single `clear_rim` backtrack and recovery back into `seat`.
:::
