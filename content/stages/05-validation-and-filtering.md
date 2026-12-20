---
title: 5. Physical Validation & Quality Filtering
eyebrow: Stage 5 · Admission Audit
subtitle: Separating real-time injection guards from full-rollout physical audits, canonical rollout outcomes, and post-trim clip quality checks.
---

## Soft Online Guards vs. Full-Rollout Audits

The pipeline separates real-time exposure limiting from full-rollout admission:

- **Soft online guards (Stage 4)** evaluate immediately *after* each stepped physics action to limit further open-loop exposure once contact or slip spikes. Because a single action can still cross an audit limit—and because individual tasks can configure tighter audit ceilings (for example, Planar Push-to-Zone sets a 2.0 mm penetration audit ceiling below the 2.5 mm soft guard, while LEAP's 25 N single-step guard sits above its 20 N sustained-warning level since a one-step 25 N impulse remains below LEAP's 40 N hard ceiling and below the four-step sustained run rule)—soft guards complement rather than replace the full-rollout audit.
- **Full-rollout audits (Stage 5)** evaluate the entire completed trajectory from reset to finish, assigning one of four canonical rollout outcomes. `Onset skipped` is evaluated first whenever no disturbance was applied (taking precedence even over an earlier safety violation):

| Rollout Outcome | Condition | Dataset Eligibility |
| --- | --- | --- |
| **Onset skipped** | Disturbance was never applied (target phase not reached, ended before onset, or zero retained lookahead) | Discarded from recovery splits |
| **Filtered out** | Applied rollout violated $\ge 1$ physical/kinematic audit check or hard safety termination (even if task succeeded) | Discarded from all training splits |
| **Recovered** | Applied rollout passed full physical audit + task succeeded with $\le 1$ backtrack and no abort | Candidate for trimmed imitation clips (subject to clip guards below) and optional world-model data |
| **Failed (valid)** | Remaining physically valid applied rollouts that did not satisfy the recovered condition | Excluded from imitation clips; optionally usable for world-model training |

*(Note: the window-matched training packer in Stage 6 consumes only nominal episodes and accepted trimmed recovery clips; physically valid failures are retained only in diagnostic studies or optional world-model splits.)*

## Contact-Load Admission Rules

Brief contact impulses are an unavoidable—and informative—feature of contact-rich manipulation: grazing a bore rim or engaging a nut thread naturally generates short force spikes. Sustained heavy loading, however, signals unnatural wedging or solver abuse.

For every audited contact category (object contacts, allowed environment contacts, forbidden robot-environment contacts, and non-ignored self-collisions—excluding ignored finger self-pairs and pure environment-environment pairs), the auditor tracks each body pair's **mean contact force over each 16 Hz control interval**:

- **Hard single-action ceiling** (70 N for YAM parallel-jaw tasks; 40 N for xArm7 + LEAP hand): any single control interval above this ceiling causes the rollout to be rejected during the audit.
- **Sustained warning run** (35 N for YAM; 20 N for LEAP): a brief one- to three-step spike above the warning level leaves a successful recovery eligible, but the **same body pair** staying above the warning threshold continuously for **at least 0.25 s (4 consecutive steps at 16 Hz)** rejects the rollout. Any nonfinite contact load on an audited pair also fails the audit.

:::diagram assets/diagrams/stage5-contact-rules.svg Contact-load decision zones at 16 Hz. Brief recoverable contact impulses stay eligible, whereas sustained continuous loading (≥ 4 consecutive steps) or single-action extreme spikes reject the trajectory.
:::

## Five Physical & Numerical Sanity Invariants

Alongside contact loads, the task-global audit verifies **five** physical and numerical invariants over the full rollout:

1. **Interpenetration ceiling:** peak penetration across the rollout must not exceed the default 3.1 mm ceiling (or stricter per-task ceilings, such as 2.0 mm on Planar Push-to-Zone).
2. **Forbidden collisions:** rejects any rollout with at least two control steps (even nonconsecutive or across different pairs) having a forbidden contact above 3 N or 0.5 mm penetration, any single step with a forbidden contact above 12 N or 1.5 mm penetration, or any direct arm-link contact with the manipulated object.
3. **Workspace envelope:** derives a safe bounding box from initial scene anchors (end-effector, object, fixture) with horizontal/vertical margins and rejects any trajectory where the tool or object leaves it.
4. **Kinematic smoothness & anti-fling:** enforces separate tool-acceleration ceilings (3.0 m/s² on clean rollouts, 3.5 m/s² across all non-disturbance-adjacent steps of a disturbed rollout, 5.5 m/s² on disturbance-adjacent steps) and arm joint-step ceilings (0.12 rad normal, 0.18 rad disturbed); checks for excessive post-handoff path swing ($> 1.35\text{ m}$) or gratuitous end-effector orientation excursion relative to handoff ($> 105^\circ$ default, checked on zero-backtrack rollouts); and rejects robot-driven object flings ($> 25\text{ mm/step}$ whenever robot-object contact—load $> 0.1\text{ N}$ or positive penetration—occurred on the current or immediately preceding step).
5. **Deterministic actuator replay consistency:** replays the recorded executed actuator sequence from the initial state and requires maximum joint-position replay error $\le 10^{-9}$. Passing this check confirms that actuator replay matches the original rollout to within $10^{-9}$ across snapshot/restore boundaries. (Separately, Stage 6 performs deferred headless-to-visual rendering by loading the recorded full simulator joint-position vector into fresh MuJoCo state data and running `mj_forward`.)

## Five Clip-Level Recovery Quality Guards

A rollout classified as **Recovered** can still yield a degenerate imitation clip—for example, if a disallowed phase cut the disturbance off after two steps, or if the robot stalled passively before moving. Immediately after Stage 6 computes the trim interval $[k_{\text{end}}, t_{\text{trim}})$ and re-convergence step $t_{\text{reconv}}$, **five clip-level guards** filter out low-quality clips outright rather than truncating unfinished backtracks:

1. **Short disallowed stub:** rejects clips where fewer than 4 disturbance steps executed ($L_{\text{inj}} < 4$) because a live disallowed phase (or phase rewind recorded under the same stop family) terminated injection early.
2. **Insufficient valid windows:** rejects clips with fewer than the minimum required chunk windows ($W(L_{\text{clip}}) < 5$ during collection, corresponding to at least 13 kept actions at $H_{\text{chunk}} = 8$; relaxed to $\ge 1$ window during Stage 2 combined-group stress checks).
3. **Terminal-phase handoff:** rejects clips whose first post-handoff action already lies in the union terminal phase set across all supported tasks (`release`, `withdraw`, `settle`, `observe`, `released_stability`, `open_release`, `unload`, `done`).
4. **Long motionless stall:** scans active recovery from $k_{\text{end}}$ through the earlier of $t_{\text{reconv}}$ and first terminal entry, rejecting any 20-action (1.25 s, 21-state) window in which maximum displacement from the window's initial state stays frozen across end-effector translation ($< 5\text{ mm}$), object translation ($< 3\text{ mm}$), end-effector and object rotation ($< 5^\circ$), and the full simulator joint-position vector ($< 0.08$, when available).
5. **Excessively slow recovery:** rejects clips whose active recovery span exceeds 64 steps ($t_{\text{reconv}} - k_{\text{end}} > 64$, i.e., $> 4.0\text{ s}$). Such clips are discarded outright rather than truncated mid-backtrack.

## Accepted vs. Rejected Examples (Round Peg-in-Hole)

The gallery below contrasts two real **Round Peg-in-Hole** rollouts audited in Stage 5: an accepted brief rim-contact recovery (27.8 N peak load, well within YAM's 35 N / 70 N contact rules) alongside a rollout rejected for a single-step forbidden collision (16.9 N, exceeding the 12 N single-step forbidden-collision ceiling).

:::video-gallery assets/data/stage5_round_insert_gallery.json Real Round Peg-in-Hole rollouts from Stage 5 comparing an accepted brief 27.8 N rim-contact recovery against a rollout rejected for a 16.9 N single-step forbidden collision.
:::
