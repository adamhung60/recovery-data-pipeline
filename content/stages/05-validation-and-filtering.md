---
title: 5. Physical Validation & Quality Filtering
eyebrow: Stage 5 · Admission Audit
subtitle: Separating real-time injection guards from full-rollout contact-load, kinematic, replay, stall, and recovery-speed admission checks.
---

## Online Guards vs. Offline Admission Audits

- Placeholder outline: why an early handoff triggered by a real-time guard (such as a brief 25 N contact spike) leaves the episode eligible if the expert recovers cleanly, whereas the full-trajectory audit enforces hard physical admissibility.

## Contact-Load Rules

- Placeholder outline: distinguishing brief, recoverable contact impulses from sustained jamming.
- Per-pair mean contact load over each control interval is evaluated against two robot-specific levels: a single-action hard rejection ceiling and a lower warning threshold that rejects sustained continuous runs (0.25 s / four consecutive actions at 16 Hz).

:::diagram assets/diagrams/stage5-contact-rules.svg Illustration of brief admissible contact spikes versus sustained warning runs and hard peak-load rejections.
:::

## Physical, Kinematic & Deterministic Replay Checks

- Placeholder outline: penetration ceiling, unintended collisions, workspace and joint-step limits, nonfinite checks, and exact deterministic replay verification.

## Clip-Level Recovery Quality Guards

- Placeholder outline: filtering out degenerate recovery clips rather than artificially truncating unfinished backtracks:
  - Short disallowed stubs (disturbance cut off immediately by a disallowed phase)
  - Terminal-phase handoffs (disturbance ends only after entering post-task release/withdraw phases)
  - Long motionless stalls (robot, object, and joints frozen during active recovery)
  - Excessively slow recoveries (exceeding the active-recovery step budget)

## Accepted vs. Rejected Examples (Round Peg-in-Hole)

:::video-gallery assets/data/stage5_round_insert_gallery.json Real Round Peg-in-Hole rollouts contrasting clean recoveries (including brief contact spikes) against rejected sustained-load or stalled attempts.
:::
