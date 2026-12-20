---
title: 1. Reactive Expert & Control Groups
eyebrow: Stage 1 · Task Design
subtitle: Structuring a single phase-driven expert that handles both nominal execution and recovery, and defining geometry-relative control groups for physically meaningful mistakes.
---

## One Reactive Expert for Nominal and Recovery Behavior

Many recovery pipelines pair a nominal scripted policy with separate hand-crafted recovery routines. That split creates an artificial boundary between nominal and recovery behavior and breaks whenever a disturbance spans a phase transition.

Here, every task uses **one state-reactive scripted expert** running at 16 Hz in MuJoCo. At each step, the expert observes live physical state (end-effector pose, object pose, grasp geometry, contact progress) and outputs a pre-inverse-kinematics (pre-IK) Cartesian or hand command tagged with its active phase $\phi$. Although individual tasks combine reactive state sensing with short timed motion-interpolation segments, phase selection and correction respond to live physical state—so the same expert adapts whenever handed a disturbed state within the calibrated regime, either correcting smoothly forward or executing a structured backtrack maneuver.

### Phase Structure & Single-Backtrack Policy

Each expert declares four phase-metadata sets used by the shared rollout engine:

- **Ordered forward phases:** the nominal progression from initial approach through contact execution to terminal withdrawal (including terminal phases at the end of the sequence).
- **Explicit backtrack phases:** named recovery maneuvers such as lifting off a fixture rim to realign or reopening a missed grasp.
- **Rigid-grasp phases:** phases during which the object should move rigidly with the gripper (used by Stage 4's grasp-slip guard).
- **Descending phases:** vertical approach or insertion phases monitored for large upward reversals.

Separately, shared calibration and trimming code maintains the **terminal phase set**—the union across all supported tasks of post-task phases (`release`, `withdraw`, `settle`, `observe`, `released_stability`, `open_release`, `unload`, `done`) that are never disturbed and mark the end of active manipulation.

Every rollout is allowed **at most one backtrack**. Nominal demonstrations must succeed with zero backtracks. The rollout engine counts a backtrack objectively whenever any of three triggers fires:

1. The expert enters an **explicit backtrack phase** (entering a different explicit backtrack phase starts a new count).
2. The active phase jumps **backward in forward phase rank** below the highest forward rank previously reached (or retreats further backward before regaining that rank).
3. After handoff in a **declared descending phase**, the end-effector rises vertically by more than **32 mm** above its lowest tracked height since descending (descending more than 6 mm from the reversal peak resets that tracked minimum, while leaving the upward-reversal condition clears the active reversal flag).

Continuous evidence belonging to one maneuver merges into a single backtrack event. If a second backtrack begins, the rollout aborts (appending up to eight stationary hold actions within the step budget) so training data captures decisive recoveries rather than repeated thrashing.

:::diagram assets/diagrams/stage1-phase-graph.svg Phase state machine for Round Peg-in-Hole showing forward progression, enabled control groups per phase, terminal phases, and the two single-backtrack paths.
:::

## Control Groups as Disjoint Error Subspaces

Adding isotropic noise to raw joint angles creates unnatural twitching and unpredictable task-space motion. Instead, mistakes are defined through task-relevant **control groups**. Each control group specifies:

- **Physical target channels:** world-frame tool or palm translation (`XY`, `Z`), world-frame rotation (`tilt` or `yaw`), jaw opening, or palm-frame coupled fingertip displacements (such as radial tripod aperture on a dexterous hand).
- **Phase eligibility:** which phases allow this group. Disallowing vertical `Z` during grasp closure, for example, prevents commanded vertical offsets from driving fingers into the tabletop while lateral misalignment can still occur.
- **Disjoint composability:** multiple control groups can activate together on the same robot only when they share the same command family and target strictly disjoint physical axes. Coupled multi-finger motions live inside one group so finger coordination remains coherent.

:::callout insight Pre-IK Setpoint Perturbations
Control groups perturb **pre-IK setpoints**, not raw joint actuator targets. The robot adapter solves inverse kinematics from the live configuration at each step, targeting kinematic consistency while Stage 5 independently audits joint-step limits, accelerations, and contact physics afterward.
:::

## Geometry-Relative Scaling

Hard-coding disturbance limits in millimeters breaks as soon as part geometry changes: during grasp descent, a 15 mm lateral error is mild for a 45 mm peg but causes a complete miss on a 13 mm nut.

For **length- and aperture-based control groups**, each nominal upper bound is a per-phase multiple $\alpha_{g,\phi}$ of a live scene geometric reference $S_g(\mathcal{Q})$ (such as peg diameter, outer nut diameter, or object footprint diameter), capped by the group's configured ceiling $c_{g,\phi}$ (the per-phase cap falling back to the group maximum, itself bounded by shared physical ceilings of 60 mm for translation, $25^\circ$ for rotation, and 10 mm for fingertips or jaw). For **fixed rotational or jaw groups**, $\Delta_{\text{nom}}$ is directly the configured bound $c_{g,\phi}$:

:::equation Geometry-Relative Nominal Cap
\Delta_{\text{nom}}(g, \phi; \mathcal{Q}) =
\begin{cases}
\min\!\big(c_{g,\phi},\; \alpha_{g,\phi} \cdot S_g(\mathcal{Q})\big), & \text{geometry-scaled group} \\[4pt]
c_{g,\phi}, & \text{fixed angular or jaw group}
\end{cases}
chips:
$g$ | control group
$\phi$ | task phase
$\mathcal{Q}$ | live scene geometry
$S_g(\mathcal{Q})$ | geometric reference scale from $\mathcal{Q}$
$\alpha_{g,\phi}$ | group- and phase-specific multiplier
$c_{g,\phi}$ | configured group/phase ceiling (within shared physical limits)
:::

For multi-axis groups such as `XY` or `tilt`, the cap bounds the group's **vector norm**; because ceilings apply per group, combining `XY` and `Z` simultaneously can produce a larger 3D norm.

Because $S_g(\mathcal{Q})$ is evaluated from live scene geometry at each reset, length and aperture bounds scale proportionally with part size up to $c_{g,\phi}$ across geometric variation. Visual appearance (textures, colors, lighting) has no effect on control groups or scaling.

## Running Example: Round Peg-in-Hole

In **Round Peg-in-Hole**, the geometric reference is the peg diameter $D$. Three control groups capture plausible mistakes: planar `XY` across all seven active phases, vertical `Z` everywhere except `close_grasp`, and `tilt` exclusively near the bore (`align_above_bore` and `insert_into_bore`). Axial twist is omitted due to circular peg symmetry, and jaw opening is untouched. Free-space phases use larger multiples of $D$, while tight contact phases use smaller fractions of $D$.

| Phase | Macro Regime | Eligible Groups | Role |
| --- | --- | --- | --- |
| `clear_start` | Grasp | None | Initial clearance lift |
| `approach_above_part` | Grasp | `XY`, `Z` | Active (free space) |
| `descend_to_grasp` | Grasp | `XY`, `Z` | Active (descending) |
| `close_grasp` | Grasp | `XY` | Active (tight contact) |
| `lift_part` | Transport | `XY`, `Z` | Active (rigid grasp) |
| `transfer_above_bore` | Transport | `XY`, `Z` | Active (rigid grasp) |
| `align_above_bore` | Align & Insert | `XY`, `Z`, `tilt` | Active (descending) |
| `insert_into_bore` | Align & Insert | `XY`, `Z`, `tilt` | Active (descending) |
| `release`, `withdraw`, `released_stability` | Release & Withdraw | None | Terminal phases |
| `retract_for_regrasp`, `lift_for_realign` | Recovery | None | Explicit backtracks |

:::video-sync assets/data/stage1_round_insert_nominal.json Clean nominal Round Peg-in-Hole rollout showing the four macro regimes executed by the reactive expert with zero backtracks.
:::
