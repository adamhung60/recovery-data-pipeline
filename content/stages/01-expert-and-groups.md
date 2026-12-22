---
title: 1. Reactive Expert & Control Groups
eyebrow: Stage 1 · Task Design
subtitle: One state-aware expert handles both normal runs and recoveries under six general rules, while every task starts from shared realistic limits per axis.
---

## One Reactive Expert

The robot checks how the task is going before every move. If an object shifts or catches, it immediately adjusts its next command to match what is actually happening.

At each control step, this **reactive expert** observes the live physical state of the robot and object, picks the active task phase $\phi$, and outputs a motion command before inverse kinematics. When handed back control after a disturbance, it uses live state to correct smoothly forward or pull back for a retry.

## Phases and Backtracking

Sometimes a robot cannot fix a mistake by pushing forward and must pull back to try again. We call that a **backtrack**.

Each task divides motion into ordered **forward phases** ending in **terminal phases** that wrap up the task and never receive disturbances. The task also marks descending phases so unexpected upward retreats are easy to detect.

A backtrack counts whenever the expert enters a named corrective phase, returns to an earlier forward phase, or rises sharply during a descending phase after handoff. One continuous correction counts as a single backtrack. A second backtrack aborts the rollout so data captures decisive recoveries instead of thrashing, and clean demonstrations must succeed with zero backtracks.

## Rules for Writing Recovery Experts

When the expert regains control halfway through a movement, it should finish interrupted work smoothly instead of jumping ahead or fighting stale state. Six general rules prevent common recovery bugs:

1. **Never skip unfinished contact actions.** At handoff, verify that each required contact or grasp action actually finished before advancing to the next phase.
2. **Never freeze a disturbed hand-to-object offset mid-stroke.** Save the clean relative reference once when a stroke begins, and keep it through handoff so the robot corrects drift instead of holding a crooked offset.
3. **Do not brake to zero and restart mid-stroke.** Keep motion continuous while correcting sideways or angular error rather than rebuilding a zero-speed acceleration ramp at handoff.
4. **Lock each stroke's target once.** Fix the stroke's goal when the stroke starts so a mid-stroke recovery finishes only the remaining progress instead of restarting from scratch.
5. **Only backtrack for a real physical failure.** Correct mild drift smoothly in place, and pull back only when motion is physically blocked, displaced beyond in-place correction, or out of reliable control.
6. **Verify every edit through the pilot gate.** After changing an expert, run Stage 5's pre-collection pilot gate before launching large-scale collection.

## Control Groups

Random joint noise makes a robot twitch unnaturally. Instead, we group mistakes into recognizable physical errors like drifting sideways, aiming too high, or tilting slightly.

Each **control group** targets a specific command subspace and lists which phases allow it. Multiple groups can act together because they control strictly separate axes, while coupled end-effector motions stay inside one group. Disturbances modify commands **before inverse kinematics**, so the robot solves joint targets from its live posture at every control step.

## Shared Realistic Global Ceilings

Every task starts from the same realistic upper limit for each physical axis, with no hand-typed per-phase tables or object-size multipliers.

The **global ceiling** $\Delta_{\text{global}}(g)$ bounds the combined offset length for control group $g$, so diagonal offsets obey the same limit as single-axis moves:

| Physical axis | Global ceiling $\Delta_{\text{global}}(g)$ |
| --- | --- |
| Lateral translation (`XY`) | 20 mm |
| Vertical translation (`Z`) | 15 mm |
| Tilt | 9° |
| Yaw | 10° |
| Gripper or finger aperture | 9 mm |

:::equation Shared Global Ceiling
\lVert \boldsymbol{\delta}_g \rVert_2 \leq \Delta_{\text{global}}(g)
chips:
$g$ | control group
$\boldsymbol{\delta}_g$ | applied offset vector across group $g$'s axes
$\Delta_{\text{global}}(g)$ | shared realistic maximum offset for group $g$
:::

Task authors specify only which control groups are eligible in each phase. Stage 2 automatically tests those combinations in simulation and tightens limits downward only where tight contact physics requires it.

## Example: Round Peg-in-Hole

The robot picks up a round peg, carries it above the hole, and slides it in. Every active phase allows `XY`, vertical `Z` pauses during grasp closure so fingers do not press into the table, and `tilt` turns on only near the bore. Axial twist is omitted because a round peg is symmetric.

All 15 eligible phase-and-group pairs start from the shared ceilings of 20 mm for `XY`, 15 mm for `Z`, and 9° for `tilt`, and every pair keeps 100% of its ceiling after Stage 2 testing.

:::diagram assets/diagrams/stage1-phase-graph.svg Round Peg-in-Hole phase graph showing forward progression, eligible control groups, and the two single-backtrack paths.
:::

| Phase | Eligible Groups | Role |
| --- | --- | --- |
| `clear_start` | — | Initial clearance |
| `approach_above_part`, `descend_to_grasp` | `XY`, `Z` | Approach and descent |
| `close_grasp` | `XY` | Grasp closure |
| `lift_part`, `transfer_above_bore` | `XY`, `Z` | Lift and transport |
| `align_above_bore`, `insert_into_bore` | `XY`, `Z`, `tilt` | Alignment and insertion |
| `release`, `withdraw`, `released_stability` | — | Terminal phases |
| `retract_for_regrasp`, `lift_for_realign` | — | Explicit backtracks |

:::video-sync assets/data/stage1_round_insert_nominal.json Clean nominal Round Peg-in-Hole rollout from approach through release with zero backtracks.
:::
