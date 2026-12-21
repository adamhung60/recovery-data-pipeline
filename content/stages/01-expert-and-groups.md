---
title: 1. Reactive Expert & Control Groups
eyebrow: Stage 1 · Task Design
subtitle: One state-aware expert handles both normal execution and recovery under six general design rules, while control groups define mistakes scaled to the object.
---

## One Reactive Expert

Instead of writing separate scripts for normal execution and recovery, the robot follows one set of rules that constantly checks how the task is going. If the object shifts or catches, the robot immediately adjusts its next move.

At each control step, this **reactive expert** observes the live physical state of the robot and object, selects the active task phase $\phi$, and outputs a motion command before inverse kinematics. When handed back control after a disturbance, it uses the live state to either correct smoothly forward or initiate a backtrack.

## Phases and Backtracking

Sometimes a robot cannot fix a mistake by pushing forward—it has to pull back and try again. We call that a **backtrack**.

Each task divides motion into ordered **forward phases** ending in **terminal phases** (post-task wrap-up that is never disturbed), plus labels for **rigid-grasp phases** (used by Stage 2's slip guard) and **descending phases**. A backtrack counts whenever the expert enters a named corrective phase, jumps back to an earlier forward phase, or rises sharply during a descending phase after handoff.

One continuous correction counts as a single backtrack. A second backtrack aborts the rollout so data captures decisive recoveries rather than thrashing. Clean demonstrations must succeed with zero backtracks.

## Rules for Writing Recovery Experts

When the expert regains control halfway through a movement, it should finish interrupted work cleanly instead of jumping ahead or fighting its own past state. Six general rules prevent common recovery bugs:

1. **Never skip unfinished contact actions.** At handoff, verify that a required contact or grasp action actually finished before advancing to the next phase.
2. **Never freeze a disturbed offset mid-stroke.** Save any clean hand-to-object reference once when a stroke begins; do not overwrite it right after a disturbance, or the robot will hold a crooked offset through the rest of the stroke.
3. **Do not brake to zero and restart mid-stroke.** Keep motion continuous through handoff instead of rebuilding a fresh zero-speed ramp while correcting sideways or angular error.
4. **Lock each stroke's target once.** Fix the stroke's goal when the stroke starts so a mid-stroke recovery finishes only the remaining progress rather than restarting from scratch.
5. **Only backtrack for a real physical failure.** Correct mild drift smoothly in place; pull back to retry only when the task is physically blocked, displaced beyond in-place correction, or no longer under reliable control.
6. **Verify every edit through the pilot gate.** After changing an expert, run Stage 5's pre-collection verification gate before launching large data collection.

## Control Groups

Random noise on individual joints makes the robot twitch unnaturally. Instead, we group mistakes into recognizable motions—like drifting sideways, aiming too high, or tilting slightly.

Each **control group** targets a specific command subspace (translation, rotation, or end-effector actuation) and lists which phases allow it. Multiple groups can activate together as long as they move strictly separate command axes; coupled end-effector motions stay inside one group. Disturbances modify commands **before inverse kinematics**, so the robot solves joint targets from its live posture at every control step.

## Scaling Errors to Object Size

A sideways mistake that is tiny for a large part can cause a complete miss on a small one. Distance and aperture limits therefore scale with the object's size at each reset up to a configured ceiling, while fixed-scale groups (such as rotations or fixed-range actuator commands) use their ceiling directly.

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

The robot has more room for error while carrying the peg in open air than while fitting it into the hole. Peg diameter $D$ scales sideways (`XY`) and vertical (`Z`) offsets. Every disturbance-eligible phase allows `XY`, `Z` pauses during grasp closure (`close_grasp`), and `tilt` turns on only near the bore. Axial twist is omitted because a round peg is symmetric.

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
