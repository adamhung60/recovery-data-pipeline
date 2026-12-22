---
title: 5. Validation, Filtering & Pre-Collection Gate
eyebrow: Stage 5 · Admission Audit
subtitle: Stage 5 keeps only physically believable runs and concise recoveries, and requires a pilot batch to pass an automated gate before large-scale collection begins.
---

## Why Audit After the Run?

Online guards react only *after* a control step finishes, so the step that triggered a guard may still have crossed a physical limit. Stage 5 audits every completed trajectory from reset to finish before admitting anything into a dataset.

## Rollout Outcomes

Every rollout receives the first matching outcome below, determining how it can be used:

| Outcome | Condition | Dataset Use |
| --- | --- | --- |
| **Onset skipped** | No disturbance was applied | Excluded from recovery splits |
| **Filtered out** | Failed a physical audit or hit a hard safety stop, even if the task succeeded | Excluded from all splits |
| **Recovered** | Passed the audit and completed the task with at most one backtrack | Candidate for imitation clips and optional world-model data |
| **Failed (valid)** | Passed the audit but did not recover | Diagnostics or optional world-model data only |

## Contact-Load Rules

Real manipulation naturally produces brief bumps when making contact or brushing a fixture. Sustained heavy pushing, however, signals a jam or simulator abuse.

For each touching body pair, the auditor compares mean contact force per control step against limits calibrated to the robot's morphology:

- **Single-step hard ceiling:** Any single control step above the hard limit fails the audit.
- **Sustained loading:** Brief spikes above the warning threshold stay eligible, but continuous loading above it on the same body pair fails the audit.

:::diagram assets/diagrams/stage5-contact-rules.svg Brief contact impulses remain eligible, whereas sustained heavy loading or a single extreme spike rejects the rollout. Plotted numbers show benchmark-robot examples.
:::

## Physical & Numerical Invariants

Every trajectory must also satisfy five physical and numerical rules:

1. **Interpenetration:** Peak overlap stays within the task's permitted depth.
2. **Forbidden collisions:** Repeated forbidden contacts, one severe forbidden contact, or any non-end-effector robot contact with the object fail the audit.
3. **Workspace bounds:** Tool and object remain inside a safe region anchored to the initial scene.
4. **Kinematic smoothness:** Acceleration and joint motion stay within limits (with extra allowance around the disturbance), rejecting violent swings, excessive non-backtrack rotation, and robot-driven object flings.
5. **Numerical validity & deterministic replay:** Every control step must stay numerically valid, and the calibration and verification harness checks that replaying executed commands from the initial state reproduces the recorded trajectory.

## Post-Trim Clip Quality

Even a safe recovery teaches little if the robot sits still or drags on endlessly. Immediately after Stage 6 computes the trim interval $[t_{\text{handoff}}, t_{\text{trim}})$, a clip is discarded if any of four issues occurs:

- Too few valid training windows remain.
- Handoff already lands in a terminal phase.
- Robot and object sit effectively motionless for an extended stretch during active recovery.
- Active recovery ($t_{\text{reconv}} - t_{\text{handoff}}$) exceeds **48 control steps**.

Rejected clips are discarded outright rather than re-trimmed, since shortening a clip could chop off an unfinished backtrack.

## Pre-Collection Verification Gate

Before spending compute collecting thousands of clips, a mandatory **pilot verification gate** audits a small batch to confirm the data matches what you intended to teach:

- **Visual storyboards:** One contact sheet per phase showing key frames from disturbance start through handoff to clip end.
- **Phase-alignment check:** Compares targeted phases, actual handoff phases, and actual kept recovery frames—alongside real baseline policy failure stages when available.
- **Automated pass/fail red flags:** Flags phase spillover between target and handoff, terminal-phase tails, bloated near-nominal clips, and—for parallel-jaw tasks—abnormal shifts in gripper opening/closing rates or direct state-action conflicts against clean demonstrations.

Full data collection launches only after the pilot batch passes the gate.

:::callout note Lesson for Contact-Rich Tasks
On insertion and tight-contact tasks, also inspect pilot handoff contact forces and recovery backtrack rates—confirming that disturbances actually create real contact jams to recover from rather than ending in mid-air.
:::

## Example: Round Peg-in-Hole

The accepted recovery below bumps the bore rim at 27.8 N—well within normal contact limits. The rejected rollout peaks at only 16.9 N, but that contact is a single severe forbidden collision. Which bodies collide matters as much as how hard they push.

:::video-gallery assets/data/stage5_round_insert_gallery.json Accepted rim-contact recovery beside a rollout rejected for a single severe forbidden collision.
:::
