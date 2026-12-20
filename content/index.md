---
title: Recovery Data Pipeline
eyebrow: Method Reference
subtitle: How to generate physically valid, sensitivity-calibrated disturbance-recovery demonstrations in MuJoCo using a single reactive expert.
---

## Why Recovery Data Is Hard to Generate Well

Standard robotic demonstrations show how a task succeeds when every step stays on track. At test time, learned policies drift by a few millimeters, graze a fixture rim, or close slightly off-center—entering states absent from nominal demonstrations where small errors compound into failure.

Generating recovery demonstrations in MuJoCo simulation sounds simple until you try the naive approach:

- **The expert fights online noise (addressed in Stage 4).** Perturbing a reactive controller's live commands causes the controller to counteract the displacement on the next step, producing jitter instead of a sustained off-nominal state.
- **Unconstrained open-loop noise breaks physics (addressed in Stages 2, 4, and 5).** Blindly pushing commands off-trajectory causes interpenetration, jammed contacts, or impossible grasps.
- **Uniform time sampling wastes budget (addressed in Stage 3).** Manipulation episodes spend most of their duration in forgiving free-space transit and only brief spans at contact bottlenecks where a few millimeters decide success.
- **Untrimmed rollouts dilute and contaminate training (addressed in Stage 6).** A full disturbed rollout consists mostly of redundant nominal prefix and suffix wrapped around perturbed actions that must never be imitated.

## The Core Mechanism

Every disturbed episode receives **at most one disturbance window**. Six stages work together to turn a single scripted expert into a high-density recovery dataset:

1. **Expert & Control Groups (Stage 1):** Build one state-reactive 16 Hz expert that handles both nominal execution and recovery within a calibrated disturbance regime, and define task-space error subspaces scaled to live part geometry.
2. **Cap Validation & Combined Stress (Stage 2):** Probe candidate error ceilings in simulation—first one group at a time, then all eligible groups together—to shrink bounds that break contact physics.
3. **Sensitivity Calibration (Stage 3):** Measure open-loop failure sensitivity across task progress so collection focuses on fragile contact bottlenecks while retaining baseline coverage elsewhere.
4. **Sampling & Disturbance Injection (Stage 4):** Freeze a short undisturbed command reference at onset, add a smooth spatial or angular displacement while real-time safety guards monitor contact, and return control to the expert immediately with no ramp-back.
5. **Physical Validation & Quality Filtering (Stage 5):** Audit every completed rollout for contact loads, penetration, collisions, smoothness, deterministic replay, stalls, and recovery speed.
6. **Trimming & Dataset Packing (Stage 6):** Isolate the active recovery segment by comparing against the undisturbed twin of the same scene, render visual observations only for kept frames, and pack window-matched training splits.

:::callout note Key Concepts & Anatomy of One Trial
Five core concepts recur across all six stages:

- **Clean twin:** An undisturbed rollout of the reactive expert from the identical scene reset (required to succeed with zero backtracks).
- **Onset ($k_{\text{start}}$) and injection window ($[k_{\text{start}}, k_{\text{end}})$):** The step where open-loop disturbance begins and the $L_{\text{inj}}$ perturbed actions executed before control returns.
- **Handoff ($k_{\text{end}} = k_{\text{start}} + L_{\text{inj}}$):** The step where the override ends and the live reactive expert resumes control from the disturbed physical state.
- **Online guard vs. full audit:** Real-time soft guards end the injection early when contact or slip spikes (leaving the rollout eligible to recover); full-rollout audits evaluate the completed trajectory to decide admission.
- **Trimmed recovery clip:** The post-handoff action segment $[k_{\text{end}}, t_{\text{trim}})$ kept after removing the nominal prefix, all disturbed actions, and the post-reconvergence nominal tail.
:::

:::diagram assets/diagrams/pipeline-overview.svg End-to-end architecture of the six-stage pipeline: three offline per-task stages (expert design and two calibrations) feed online per-episode collection and offline split packing.
:::

## One Running Example: Round Peg-in-Hole

To keep every mechanism concrete without cluttering the method with task-specific tuning tables, Stages 1 through 6 trace a single running example—**Round Peg-in-Hole**—on a single fixed geometry and visual scene while noting explicitly where geometric variation enters the formulation. All four benchmark tasks are compared side-by-side in the [Tasks Reference](tasks/index.html).

:::video-triptych assets/data/overview_triptych.json Same spatial reset on Round Peg-in-Hole: (1) the clean nominal twin, (2) the full disturbed rollout showing a bore-rim catch and lift-and-realign recovery, and (3) the final trimmed recovery clip kept for training.
:::

## Pipeline Stages

:::stage-cards

## Benchmark Tasks

:::task-cards
