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
| **Contact limits** | 35 N warning (sustained 0.25 s), 70 N hard ceiling, 2.0 mm penetration ceiling |
| **Shared global ceilings** | 20 mm `XY`, 15 mm `Z`, 10° tool-heading `yaw` |
| **Active phases (3)** | `approach`, `lower`, `push` (`clear` runs first, undisturbed) |
| **Control groups** | `XY` and tool-heading `yaw`: all active phases · `Z`: `approach`, `lower` |
| **Backtrack phases** | `reposition` (back off and re-approach behind the block) |
| **Terminal phases** | `withdraw`, `settle` |

:::diagram assets/diagrams/task-push-zone-phases.svg Phase progression, single `reposition` backtrack loop, and global ceilings for Planar Push-to-Zone.
:::

## Key Adaptations

Because the block is pushed rather than gripped, vertical nudges pause before table contact and recovery prioritizes continuous steering over backing off.

- **No vertical nudges while pushing:** Excluding `Z` during `push` prevents pressing the tool into the table, while `XY` and tool-heading `yaw` remain active.
- **Steer first, back off if stuck:** During `push`, the expert steers continuously to cancel cross-track drift and enters `reposition` only if the block stalls without closing distance to the target.
- **Full global ceilings retained:** Stage 2 kept all 8 of 8 enabled `(phase, group)` pairs at 100% of their global ceilings—20 mm `XY`, 15 mm `Z`, and 10° `yaw`—with zero pairs tightened and zero disabled.

## Phase Budget

Because Planar Push-to-Zone has one main contact stage preceded by brief free-space setup, Stage 3 focuses **88.0%** of recovery practice directly on `push`. Gemini and GPT independently arrived at the exact same allocation across the three active phases (168 median frames total):

| Phase | Median frames | Gemini | GPT | Consensus $P(\phi)$ |
| --- | ---: | ---: | ---: | ---: |
| `approach` | 34 | 4.0% | 4.0% | 4.0% |
| `lower` | 24 | 8.0% | 8.0% | 8.0% |
| `push` | 110 | 88.0% | 88.0% | 88.0% |
| **Total** | **168** | **100%** | **100%** | **100%** |

## Visual Walkthrough

A 12-step disturbance builds from $t_{\text{start}} = 66$ to handoff during `lower` at $t_{\text{handoff}} = 78$, shifting the end effector 18.3 mm off the clean twin before contact begins. At handoff, the expert steers cleanly behind the block without backtracking and pushes it into the target circle.

Full-state re-convergence triggers at $t_{\text{reconv}} = 89$. Trimming at $t_{\text{trim}} = 97$ keeps 19 actions and yields 11 valid training windows.

:::video-sync assets/data/task_push_zone_walkthrough.json Clean twin beside the disturbed rollout: after a lowering disturbance, the expert steers behind the block without backtracking.
:::
