---
title: Planar Push-to-Zone
eyebrow: Task Reference
subtitle: A robot arm pushes a block into a target circle and recovers when the block rotates or slips off the tool.
---

## Task Card

The arm slides a polygonal block across a table into a target circle without grasping it. Pushing slightly off-center spins the block or slides the tool off its rear edge, decoupling tool motion from object motion.

| Property | Specification |
| --- | --- |
| **Robot** | YAM 6-DoF arm (closed parallel jaws act as a rigid pusher) |
| **Contact limits** | 35 N warning (sustained 0.25 s), 70 N hard ceiling, 2.0 mm penetration ceiling (stricter than default) |
| **Geometric scale** | Footprint circumdiameter $D = 2R_{\text{footprint}}$; length caps scale with $D$ up to 60 mm |
| **Active phases** | `approach`, `lower`, `push` (`clear` runs first, undisturbed) |
| **Control groups** | `XY` and tool-heading `yaw`: all active phases · `Z`: `approach`, `lower` |
| **Backtrack phases** | `reposition` (back off and re-approach behind the block) |
| **Terminal phases** | `withdraw`, `settle` |
| **Slip guard** | Omitted (sliding contact is intentional throughout `push`) |

:::diagram assets/diagrams/task-push-zone-phases.svg Phase progression and single `reposition` backtrack loop for Planar Push-to-Zone.
:::

## Key Adaptations

Because the block is pushed rather than held, vertical nudges pause before table contact and recovery balances continuous steering with occasional repositioning.

- **No vertical nudges while pushing:** Excluding `Z` during `push` prevents jamming the tool into the table, while `XY` and tool-heading `yaw` remain active.
- **Steer first, back off if stuck:** During `push`, the expert steers continuously to cancel cross-track drift and triggers `reposition` only if the block stalls without closing distance to the target.
- **Fast v4 policy calibration:** Because baseline success is already high on the first evaluation checkpoint, v4 policy calibration stopped early at about 21% of full training.
- **v4 empirical outcome:** Across 400 unseen resets per arm, Multi-Axis Sim matched the **99.0%** v2 ceiling (396/400) and Policy-Calibrated finished just below it at **98.5%** (394/400)—both well above **91.5%** clean nominal.

## Visual Walkthrough

A 12-step disturbance ramps from $t_{\text{start}} = 66$ to handoff in `lower` at $t_{\text{handoff}} = 78$, shifting the end effector 18.3 mm off the clean twin before contact begins. At handoff, the expert steers cleanly behind the block without backtracking and pushes it into the target circle.

Full-state re-convergence triggers at $t_{\text{reconv}} = 89$. Trimming at $t_{\text{trim}} = 97$ keeps 19 actions and 11 valid training windows.

:::video-sync assets/data/task_push_zone_walkthrough.json Clean twin beside the disturbed rollout: after a lowering disturbance, the expert steers behind the block without backtracking.
:::
