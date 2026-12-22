---
title: Recovery Data Pipeline
eyebrow: Method Reference
subtitle: Recovery data shows a robot how to get back on track after a mistake.
---

## Why Recovery Data Is Hard

A robot trained only on flawless runs never learns what to do when something goes slightly wrong. Creating useful mistakes in simulation takes careful control.

A live controller fights back against random nudges right away, while unchecked pushes jam the physics. Picking disturbance times at random misses brief, delicate contact moments, and keeping whole episodes buries the short correction inside ordinary motion.

## How the Six Stages Work

First, we decide how far each movement can safely stray and which parts of the task need the most practice. Then we inject controlled mistakes backward from the target moment, audit the recoveries, and pack them evenly with normal demonstrations.

1. **Reactive Expert & Control Groups:** One state-aware expert handles both normal motion and single-backtrack recovery under six design rules, while disjoint control groups start from shared realistic ceilings per axis.
2. **Physics Cap Tightening:** Simulation tests each control group alone and in realistic combinations, tightening ceilings downward only where tight contact genuinely requires it.
3. **Stage-First Phase Budget:** Gemini and GPT independently read clean-run physics statistics and the expert code, divide 100% across major physical stages first, and average their phase budgets with zero policy rollouts.
4. **Handoff-Anchored Ramp-and-Hold:** Sample a target phase and handoff step, step backward 6 to 12 control steps, ramp the offset smoothly over 55% of the allowed stretch, and hold peak error into handoff.
5. **Validation & Pilot Gate:** Audit contact forces, physical validity, and a 48-step active recovery ceiling, and require a headless pilot batch to pass automated checks before full collection and rendering.
6. **Trimming & 50/50 Packing:** Trim each clip using full-state clean-twin re-convergence plus one action chunk, then pack whole clean demonstrations and trimmed clips directly to a 50/50 window split.

:::callout note Anatomy of One Trial
Every trial replays part of a clean run with one deliberate mistake so we can isolate the correction:

- **Clean twin:** One undisturbed run per scene with zero backtracks, saving simulator state and pre-IK commands at every step.
- **Ramp and hold $[t_{\text{start}}, t_{\text{handoff}})$:** Pick $t_{\text{handoff}}$ inside the target phase, count backward 6 to 12 steps to $t_{\text{start}} = \max(0, t_{\text{handoff}} - h)$, ramp smoothly over the first 55% of each group's allowed stretch, and hold peak error for the remaining 45%.
- **Handoff $t_{\text{handoff}}$:** Control returns immediately to the live expert with no ramp-back.
- **Trimmed clip $[t_{\text{handoff}}, t_{\text{trim}})$:** Training keeps only the recovery and a short follow-up tail, excluding the entire artificial push.
:::

:::diagram assets/diagrams/pipeline-overview.svg The first three stages set up the expert, tighten disturbance limits where physics requires it, and allocate practice by stage. The final three inject ramp-and-hold mistakes, gate and filter recoveries, and pack 50/50 training windows.
:::

## Example: Round Peg-in-Hole

Stages 1 through 6 follow one running example, **Round Peg-in-Hole**. Watch the peg catch on the hole rim, lift clear, re-center, and finish the insertion.

The stage-first phase budget assigns 22.5% of trials to alignment and 40.0% to insertion, focusing 62.5% of recovery practice right around the hole.

:::video-triptych assets/data/overview_triptych.json Left to right: the clean twin, the full disturbed rollout with a rim catch and recovery, and the trimmed recovery clip kept for training.
:::

## Pipeline Stages

Explore each stage to see how a clean run becomes a verified recovery clip.

:::stage-cards

## Benchmark Tasks

See how the [four benchmark tasks](tasks/index.html) apply the same six stages across different robots, object shapes, and contact regimes.
