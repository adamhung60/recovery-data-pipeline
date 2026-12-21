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

Because the block is pushed rather than held, vertical nudges pause on table contact and recovery balances continuous steering with occasional repositioning.

- **No vertical nudges while pushing:** Disallowing `Z` in `push` keeps disturbances from jamming the tool into the table, while `XY` and tool-heading `yaw` continue across the boundary.
- **Steer first, back off if stuck:** During `push`, the expert steers continuously to cancel cross-track drift and triggers `reposition` only if the block stalls without closing distance to the target.
- **Yaw-invariant re-convergence:** Because the circular target accepts any block orientation, Stage 6's object-focused check ignores planar block spin so accurately placed blocks trim cleanly.

## Visual Walkthrough

A 12-step disturbance during `lower` ($k_{\text{start}} = 66$, $k_{\text{end}} = 78$) shifts the end effector 18.3 mm off the clean twin before contact begins. At handoff, the expert steers cleanly behind the block without backtracking and pushes it into the target circle.

Robot-and-object re-convergence triggers first at $t_{\text{reconv}} = 89$. Trimming at $t_{\text{trim}} = 97$ keeps 19 actions and 11 valid training windows.

:::video-sync assets/data/task_push_zone_walkthrough.json Clean twin beside the disturbed rollout: after a lowering disturbance, the expert steers behind the block without backtracking.
:::
