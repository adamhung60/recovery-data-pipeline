---
title: LEAP Dexterous Peg-in-Hole
eyebrow: Task Reference
subtitle: A 23-DoF arm-and-hand system pinches a peg with three fingers and inserts it into a hole while perturbing palm motion and finger grip separately.
---

## Task Card

A 7-DoF arm carries a 16-DoF LEAP Hand that pinches a cylindrical peg with its thumb, index, and middle fingers, carries it above a receiver bore, aligns it, and seats it to depth.

| Property | Specification |
| --- | --- |
| **Robot** | 7-DoF xArm7 + 16-DoF LEAP Hand (23 DoF total) |
| **Contact limits** | Gentler dexterous limits: 20 N warning (sustained 0.25 s), 40 N single-step hard ceiling |
| **Shared global ceilings** | 20 mm palm `XY`, 15 mm palm `Z`, 9° palm `tilt`, 9 mm tripod aperture |
| **Active phases (8)** | `reach`, `approach`, `close`, `lift`, `transfer`, `align`, `refine`, `seat` |
| **Control groups** | Palm `XY`, `Z`: all active phases · palm `tilt`: `align`, `refine`, `seat` · tripod aperture: `approach`, `close` |
| **Backtrack phases** | `clear_rim` (receiver rim catch), `reopen` (missed grasp or slip) |
| **Terminal phases** | `unload`, `release`, `withdraw`, `observe` |

:::diagram assets/diagrams/task-leap-phases.svg Phase progression and control groups separating world-frame palm transport from palm-frame coupled tripod aperture.
:::

## Key Adaptations

Separating arm transport from coordinated finger spread keeps high-DoF disturbances smooth while testing both grasp formation and rim alignment.

- **World-frame palm transport:** Palm `XY` and `Z` act in world coordinates across all active phases, paired with bore-region palm `tilt`.
- **Palm-frame tripod aperture:** During `approach` and `close`, one coupled aperture command spreads or closes all three fingertips radially in the palm frame. From `lift` onward, direct aperture nudges stop while palm disturbances still challenge grasp stability.
- **Full-state dexterous trimming:** Requiring finger joint positions, palm pose, and peg position and tilt to match the clean twin prevents stopping a clip early while the peg still sits crookedly inside the tripod grasp.

## Automated Cap Tightening

Stage 2 kept all 21 enabled `(phase, group)` pairs active and tightened **9 pairs**, strictly in the three tight-contact phases (`close`, `refine`, and `seat`). The remaining 12 pairs keep 100% of the shared global ceilings:

| Phase | Control group | Global ceiling | Effective cap |
| --- | --- | ---: | ---: |
| `close` | Palm `XY` | 20 mm | 6.4 mm |
| `close` | Palm `Z` | 15 mm | 6.6 mm |
| `close` | Tripod aperture | 9 mm | 7.2 mm |
| `refine` | Palm `XY` | 20 mm | 12.8 mm |
| `refine` | Palm `Z` | 15 mm | 9.6 mm |
| `refine` | Palm `tilt` | 9° | 5.8° |
| `seat` | Palm `XY` | 20 mm | 8.8 mm |
| `seat` | Palm `Z` | 15 mm | 12.0 mm |
| `seat` | Palm `tilt` | 9° | 2.3° |

## Phase Budget

Bore alignment, refinement, and seating together receive **58.0%** of recovery practice, while grasp closure and lifting receive **30.5%**. Gemini and GPT independently budgeted across physical stages first using clean-run statistics (130.5 median frames total) and the expert controller code:

| Phase | Median frames | Gemini | GPT | Consensus $P(\phi)$ |
| --- | ---: | ---: | ---: | ---: |
| `reach` | 23.5 | 2.0% | 1.5% | 1.75% |
| `approach` | 16.0 | 7.0% | 3.5% | 5.25% |
| `close` | 11.0 | 17.5% | 18.0% | 17.75% |
| `lift` | 16.0 | 13.5% | 12.0% | 12.75% |
| `transfer` | 21.0 | 5.0% | 4.0% | 4.5% |
| `align` | 15.0 | 9.0% | 12.0% | 10.5% |
| `refine` | 6.0 | 11.0% | 15.0% | 13.0% |
| `seat` | 22.0 | 35.0% | 34.0% | 34.5% |
| **Total** | **130.5** | **100%** | **100%** | **100%** |

## Visual Walkthrough

A 10-step disturbance builds from $t_{\text{start}} = 113$ to handoff during `seat` at $t_{\text{handoff}} = 123$, shifting the palm by 11.6 mm and the peg by 7.1 mm onto the receiver rim. At handoff, the expert runs one `clear_rim` backtrack and seats the peg cleanly.

The recovery rejoins the clean twin at $t_{\text{reconv}} = 139$ after re-entering `seat`. Trimming at $t_{\text{trim}} = 147$ keeps 24 actions and yields 16 valid training windows.

:::video-sync assets/data/task_leap_walkthrough.json Clean twin beside the disturbed rollout showing a single `clear_rim` backtrack and recovery back into `seat`.
:::
