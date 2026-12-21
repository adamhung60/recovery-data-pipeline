---
title: 5. Physical Validation & Quality Filtering
eyebrow: Stage 5 · Admission Audit
subtitle: Stage 5 inspects every finished recording and keeps only physically believable runs and recovery clips worth imitating.
---

## Why Audit After the Run?

Real-time guards can only react *after* a control step executes, so the step that triggered a guard may still have pushed past a physical limit. Stage 5 therefore audits the entire completed trajectory from reset to finish before admitting anything into a dataset.

## Rollout Outcomes

Every rollout falls into one of four outcomes:

| Outcome | Condition | Dataset Use |
| --- | --- | --- |
| **Onset skipped** | No disturbance was applied | Excluded from recovery splits |
| **Filtered out** | Failed a physical audit or hit a hard safety stop, even if the task succeeded | Excluded from all splits |
| **Recovered** | Passed the audit and completed the task with at most one backtrack | Candidate for imitation clips and optional world-model data |
| **Failed (valid)** | Passed the audit but did not recover | Diagnostics or optional world-model data only |

## Contact-Load Rules

Real manipulation naturally produces brief bumps when making contact or brushing a fixture. Sustained heavy pushing, however, signals a jam or simulator abuse.

For each body pair, the auditor compares the mean contact force per control step against limits calibrated to the robot's morphology:

- **Single-step hard ceiling:** Any single control step above the hard limit fails the audit.
- **Sustained loading:** Brief spikes above the warning threshold stay eligible, but continuous loading above it on the same body pair fails the audit.

:::diagram assets/diagrams/stage5-contact-rules.svg Brief contact impulses remain eligible, whereas sustained heavy loading or a single extreme spike rejects the rollout. Plotted numbers show benchmark-robot examples.
:::

## Physical & Numerical Invariants

Alongside contact loads, every trajectory must obey five basic physical rules:

1. **Interpenetration:** Peak overlap stays within the task's permitted depth.
2. **Forbidden collisions:** Repeated forbidden contacts, a single severe forbidden contact, or any non-end-effector robot contact with the object fail the audit.
3. **Workspace bounds:** Tool and object stay inside a safe region anchored to the initial scene.
4. **Kinematic smoothness:** Motion stays within smooth acceleration and joint-step limits (with extra allowance around the disturbance), rejecting violent recovery swings, excessive non-backtrack rotation, and robot-driven object flings.
5. **Deterministic replay:** Replaying the executed commands from the initial state reproduces the recorded trajectory with numerically valid values throughout.

## Post-Trim Clip Quality

Even a physically valid recovery can teach little if the robot barely drifted or sat frozen before moving. Immediately after Stage 6 computes the re-convergence step $t_{\text{reconv}}$ and trim interval $[k_{\text{end}}, t_{\text{trim}})$, five checks discard a clip if:

- Entering a disallowed phase (or phase rewind) cut the disturbance down to a tiny stub.
- Too few valid training windows remain.
- The first control step after handoff already falls in a terminal phase.
- Robot and object sit effectively motionless for an extended stretch during active recovery.
- Active recovery takes too long, measured by $t_{\text{reconv}} - k_{\text{end}}$.

Rejected clips are discarded outright rather than re-trimmed, since cutting them shorter could chop off an unfinished backtrack.

## Example: Round Peg-in-Hole

The accepted recovery below bumps the bore rim at 27.8 N—well within normal contact limits. The rejected rollout peaks at only 16.9 N, but that contact is a single severe forbidden collision. Which bodies collide matters as much as how hard they push.

:::video-gallery assets/data/stage5_round_insert_gallery.json Accepted rim-contact recovery beside a rollout rejected for a single severe forbidden collision.
:::
