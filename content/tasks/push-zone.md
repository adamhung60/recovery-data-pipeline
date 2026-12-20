---
title: Planar Push-to-Zone
eyebrow: Task Reference
subtitle: Non-prehensile sliding manipulation where tool and object motion decouple, requiring heading corrections and rear-contact re-approach.
---

## Task Card & Physical Regime

In **Planar Push-to-Zone**, the YAM arm pushes a polygonal block across a tabletop into a target circle without grasping it. Because non-prehensile pushing is **underactuated**, pushing slightly off-center rotates the block or slides the pusher off the rear edge, decoupling tool motion from object motion.

| Property | Specification |
| --- | --- |
| **Robot** | YAM 6-DoF arm + parallel gripper (35 N warning / 70 N hard load ceiling; tighter 2.0 mm penetration ceiling) |
| **Geometric scale** | $D = 2 R_{\text{footprint}}$ (twice the object's footprint circumradius; length caps scale proportionally up to the 60 mm ceiling) |
| **Active phases** | `approach`, `lower`, `push` (`clear` precedes approach; `withdraw`, `settle` are terminal) |
| **Control groups** | Planar `XY` (`approach`, `lower`, `push`), vertical `Z` (`approach`, `lower`), heading `yaw` (`approach`, `lower`, `push`) |
| **Backtrack phases** | `reposition` (triggered after 55 push steps without improving best remaining distance by $> 0.5\text{ mm}$) |
| **Slip-guard scope** | Omitted (sliding contact is intentional throughout `push`) |

:::diagram assets/diagrams/task-push-zone-phases.svg Phase state machine and single-backtrack reposition loop for Planar Push-to-Zone.
:::

## Methodological Highlights

- **Planar `XY` and heading `yaw`:** active across `approach`, `lower`, and `push`. Heading errors rotate the pusher face against the block's rear edge, creating glancing contact and cross-track drift.
- **Vertical `Z` before contact:** enabled during `approach` and `lower` only. When a compound disturbance (such as `XY` + `Z` + `yaw`) crosses from `lower` into `push`, vertical displacement clamps to zero while `XY` and `yaw` continue (an isolated `Z` disturbance stops at the boundary). Removing commanded vertical error reduces downward table jamming, while IK and Stage 5's 2.0 mm penetration check enforce contact limits.
- **Steering vs. backtrack:** during `push`, continuous steering activates whenever absolute cross-track error exceeds 4 mm after more than 20 mm of forward progress; the explicit `reposition` backtrack triggers only if 55 push steps pass without improving the best remaining distance to the target by more than 0.5 mm.
- **Re-convergence with yaw variation:** Stage 6's post-handoff object-only re-convergence checks object position and local Z-axis tilt—invariant to planar block yaw—so a block pushed accurately into the target circle with a benign planar rotation still trims cleanly.

## Visual Walkthrough

The episode below is a **zero-backtrack forward correction**. A disturbance during `lower` ($k_{\text{start}} = 66$, $k_{\text{end}} = 78$, $L_{\text{inj}} = 12$ steps) shifts the end-effector by 18.3 mm (3D distance) relative to the clean twin before contact begins. Immediately at handoff, the reactive expert steers smoothly behind the block without backtracking, pushes it into the target circle, and reaches full-pose re-convergence at $t_{\text{reconv}} = 89$ ($t_{\text{trim}} = 97$, 19 kept actions, 11 valid windows).

:::video-sync assets/data/task_push_zone_walkthrough.json Clean nominal twin vs. disturbed recovery rollout on Planar Push-to-Zone, illustrating a zero-backtrack forward correction after misalignment during lowering.
:::
