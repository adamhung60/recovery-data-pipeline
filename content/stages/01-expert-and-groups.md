---
title: 1. Reactive Expert & Control Groups
eyebrow: Stage 1 · Task Design
subtitle: One state-aware expert handles both normal execution and recovery, while control groups define realistic mistakes scaled to the object.
---

## One Reactive Expert

Instead of writing separate scripts for normal execution and recovery, the robot uses one set of rules that constantly checks how the task is going. If the object shifts or catches, the robot immediately adjusts its next move.

At each control step, this **reactive expert** observes the live physical state of the robot and object, selects the active task phase $\phi$, and outputs a motion command before inverse kinematics. Because decisions react to live state, the same expert naturally corrects forward or initiates a recovery whenever handed a disturbed state.

## Phases and Backtracking

Sometimes a robot cannot fix a mistake by pushing forward—it has to pull back and try again. We call that a **backtrack**.

Each task divides motion into ordered **forward phases** ending in **terminal phases** (post-task wrap-up that is never disturbed), plus labels for **rigid-grasp phases** (used by Stage 4's slip guard) and **descending phases**. A backtrack counts whenever the expert:

- Enters a named corrective phase.
- Jumps backward to an earlier forward phase.
- Rises sharply upward during a descending phase after handoff.

One continuous corrective maneuver counts as a single backtrack. A second backtrack aborts the rollout so the dataset captures decisive recoveries rather than thrashing. Clean demonstrations must succeed with zero backtracks.

## Control Groups

Random noise on individual robot joints makes the robot twitch unnaturally. Instead, we group mistakes into meaningful motions—like drifting sideways, aiming too high, or tilting slightly off-angle.

Each **control group** targets a specific command subspace (translation, rotation, or end-effector actuation) and specifies which phases allow it. Multiple groups can activate together as long as they move strictly separate command axes (such as translation and rotation); coupled end-effector motions stay inside one group.

Disturbances perturb commands **before inverse kinematics**, so the robot solves joint targets from its live posture at every step.

## Scaling Errors to Object Size

A sideways mistake that is tiny for a large part can cause a complete miss on a small one. Rather than hard-coding fixed millimeter limits, distance and aperture limits scale with the object's size at each reset, up to a configured ceiling. Fixed-scale groups (such as rotations or fixed-range actuator commands) use their configured ceiling directly.

:::equation Geometry-Relative Nominal Cap
\Delta_{\text{nom}}(g, \phi; \mathcal{Q}) =
\begin{cases}
\min\!\big(c_{g,\phi},\; \alpha_{g,\phi} \cdot S_g(\mathcal{Q})\big), & \text{geometry-scaled group} \\[4pt]
c_{g,\phi}, & \text{fixed-scale group}
\end{cases}
chips:
$g$ | control group
$\phi$ | task phase
$\mathcal{Q}$ | current scene geometry
$S_g(\mathcal{Q})$ | object reference dimension from $\mathcal{Q}$
$\alpha_{g,\phi}$ | group- and phase-specific multiplier
$c_{g,\phi}$ | configured ceiling for that group and phase
:::

For multi-axis groups, the cap bounds the length of the combined offset vector. Caps depend strictly on live geometry, independent of visual appearance.

## Example: Round Peg-in-Hole

The robot has more room for error while carrying the peg in open air than while fitting it into the hole. Here the peg's diameter $D$ sets the scale for sideways (`XY`) and vertical (`Z`) offsets. Among disturbance-eligible phases, `XY` is always allowed, `Z` pauses during grasp closure (`close_grasp`), and `tilt` turns on only near the bore. Axial twist is omitted because a round peg is symmetric.

:::diagram assets/diagrams/stage1-phase-graph.svg Round Peg-in-Hole phase graph showing forward progression, eligible control groups, and the two single-backtrack paths.
:::

| Phase | Eligible Groups | Role |
| --- | --- | --- |
| `clear_start` | — | Initial clearance |
| `approach_above_part`, `descend_to_grasp` | `XY`, `Z` | Free space / descending |
| `close_grasp` | `XY` | Tight contact |
| `lift_part`, `transfer_above_bore` | `XY`, `Z` | Rigid grasp |
| `align_above_bore`, `insert_into_bore` | `XY`, `Z`, `tilt` | Descending near bore |
| `release`, `withdraw`, `released_stability` | — | Terminal |
| `retract_for_regrasp`, `lift_for_realign` | — | Explicit backtracks |

:::video-sync assets/data/stage1_round_insert_nominal.json Clean nominal Round Peg-in-Hole rollout from approach through release with zero backtracks.
:::
