---
title: Recovery Data Pipeline
eyebrow: Method Reference
subtitle: Recovery data shows a robot how to get back on track after a mistake.
---

## Why Recovery Data Is Hard

A robot trained only on flawless examples never learns what to do when something goes slightly wrong. Adding random noise in simulation breaks down quickly: a smart controller fights back immediately, and unchecked nudges jam the physics. Uniform timing also misses brief contact bottlenecks, while untrimmed rollouts bury the short correction inside ordinary motion.

## How the Six Stages Work

First, we measure how far we can safely push each movement and locate the phases where mistakes matter most. Then we plan each mistake backward from its target handoff, verify a pilot batch before scaling up, and keep only clean recoveries balanced fairly against normal demonstrations.

1. **Expert & Control Groups:** Build one state-aware expert following six general recovery rules, and define disjoint mistake directions scaled to the object.
2. **Cap Validation:** Test limits alone and together in simulation, shrinking them when repeated violations or combined stress tests warrant it.
3. **Phase Weighting & Calibration:** Weight enabled phases with an 80/20 blend using either closed-loop policy failures or multi-axis simulator sensitivity.
4. **Handoff-Anchored Injection:** Pick the exact handoff step inside the target phase, count backward to ramp smoothly to peak error there, and drop ramp windows during training.
5. **Validation & Pilot Gate:** Audit completed runs for contact safety, motion quality, and a 48-step recovery ceiling, and require a pilot batch to pass the pre-collection gate.
6. **Trimming & Packing:** Trim via full-state clean-twin re-convergence with a short follow-up tail, targeting a 50/50 split by valid training windows.

:::callout note Anatomy of One Trial
Every trial replays part of a clean run with one deliberate mistake so we can isolate the correction:

- **Clean twin:** An undisturbed run from the identical reset that succeeds with zero backtracking, saving per-step snapshots and commands.
- **Handoff-anchored ramp $[t_{\text{start}}, t_{\text{handoff}})$:** Pick $t_{\text{handoff}}$ inside the target phase, step backward to $t_{\text{start}} = \max(0, t_{\text{handoff}} - h)$, and smoothly bend the recorded commands off course open-loop.
- **Handoff $t_{\text{handoff}}$:** Control returns immediately to the live expert with no ramp-back.
- **Trimmed clip $[t_{\text{handoff}}, t_{\text{trim}})$:** Training keeps only post-handoff recovery and drops every window overlapping the synthetic ramp.
:::

:::diagram assets/diagrams/pipeline-overview.svg Three offline per-task stages set up the expert, caps, and phase weights; the final stages inject handoff-anchored disturbances, gate and filter clips, and pack 50/50 training splits.
:::

## Example: Round Peg-in-Hole

Stages 1–6 follow one running example—**Round Peg-in-Hole**—on a fixed scene. Watch the peg catch on the hole rim, lift, re-center, and finish the insertion.

:::video-triptych assets/data/overview_triptych.json Left to right: the clean twin, the full disturbed rollout with a rim catch and recovery, and the trimmed recovery clip kept for training.
:::

## Pipeline Stages

:::stage-cards

## Benchmark Tasks

See how the [four benchmark tasks](tasks/index.html) adapt the same six-stage pipeline across different robots, object shapes, and contact regimes—along with a summary of the 18-run v4 study and its key lessons.

:::task-cards
