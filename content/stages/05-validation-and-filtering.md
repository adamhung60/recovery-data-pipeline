---
title: 5. Validation & Pilot Gate
eyebrow: Stage 5 · Admission Audit
subtitle: Stage 5 keeps only physically believable runs and concise recoveries, and requires a fast headless pilot batch to pass automated checks before full collection begins.
---

## Why Audit After the Run?

Online guards react only after a control step finishes, so the step that triggered a guard may still have crossed a physical limit. Stage 5 audits every completed trajectory from reset to finish before admitting anything into a dataset.

## Rollout Outcomes

Every completed run receives the first matching outcome below, which determines how it can be used:

| Outcome | Condition | Dataset use |
| --- | --- | --- |
| **Onset skipped** | No disturbance was applied | Excluded from recovery splits |
| **Filtered out** | Failed a physical or numerical check or hit a hard safety stop, even if the task succeeded | Excluded from all splits |
| **Recovered** | Passed the audit and completed the task with at most one backtrack | Candidate for imitation clips and optional world-model data |
| **Failed (valid)** | Passed the audit but did not recover | Diagnostics or optional world-model data only |

## Contact-Load Rules

Brief bumps happen naturally when making contact or brushing a rim. Sustained heavy pushing, however, signals a jam or simulator abuse.

For each touching body pair, the auditor compares mean contact force per control step against limits calibrated to the robot's morphology:

- **Single-step hard ceiling:** Any single step above the hard limit fails the audit.
- **Sustained loading:** Brief spikes above the warning threshold stay eligible, while continuous loading above it on the same body pair fails the audit.

:::diagram assets/diagrams/stage5-contact-rules.svg Brief contact impulses remain eligible, whereas sustained heavy loading or a single extreme spike rejects the rollout.
:::

## Physical & Numerical Invariants

Every rollout must also satisfy five physical and numerical rules:

1. **Interpenetration:** Peak overlap between solid bodies stays within the task's permitted depth.
2. **Forbidden collisions:** Repeated forbidden contacts, one severe forbidden contact, or any non-end-effector robot contact with the object fail the audit.
3. **Workspace bounds:** End effector and object remain inside a safe region anchored to the initial scene.
4. **Kinematic smoothness:** Acceleration and joint motion stay within limits (with extra allowance around the disturbance), rejecting violent swings, excessive non-backtrack rotation, and movements that fling the object.
5. **Numerical validity and deterministic replay:** Every control step stays numerically valid, and the calibration and verification harness checks that replaying executed commands from the initial state reproduces the recorded trajectory.

## Post-Trim Clip Quality

Even a physically safe recovery teaches little if the robot sits still or drags on endlessly. Immediately after Stage 6 computes the trim interval $[t_{\text{handoff}}, t_{\text{trim}})$, a clip is discarded if any of four requirements fails:

- At least **5 valid training windows** must remain during data collection (Stage 2 cap calibration relaxes this check to 1 window).
- Handoff must occur before any terminal phase begins.
- Robot and object must not sit nearly motionless for an extended stretch during active recovery.
- Active recovery must take at most **48 control steps** ($t_{\text{reconv}} - t_{\text{handoff}} \le 48$).

Rejected clips are discarded outright rather than shortened, because chopping a clip early could cut off an unfinished backtrack.

## Pre-Collection Pilot Gate

Before spending compute rendering thousands of clips, a fast headless **pilot batch** must pass automated red-flag checks so bad experts or mistuned phases are caught early:

| Automated gate check | Passing requirement |
| --- | --- |
| Terminal-phase handoffs | Zero |
| Active recovery frames in terminal phases | At most 3% |
| Bloated near-nominal clips | At most 5% |
| 90th-percentile active recovery length | At most 48 control steps |
| Gripper state-action conflicts against clean runs (where applicable) | At most 1% |

Alongside these pass/fail checks, the pilot report audits per-axis handoff error distributions, contact force levels, backtrack rates, phase alignment between target and kept recovery frames, and a small sample of rendered handoff inspection frames. Full data collection and dataset-wide RGB rendering launch only after the pilot passes.

## Example: Round Peg-in-Hole

The harder bump passes inspection here because it occurs on the bore rim, while the lighter bump hits a forbidden contact pair.

The accepted recovery below peaks at 27.8 N on the rim, well within normal contact limits. The rejected rollout peaks at only 16.9 N, but that contact is a single severe forbidden collision. Which bodies collide matters as much as how hard they push.

:::video-gallery assets/data/stage5_round_insert_gallery.json Accepted rim-contact recovery beside a rollout rejected for a single severe forbidden collision.
:::
