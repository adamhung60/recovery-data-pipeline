---
title: Recovery Data Pipeline
eyebrow: Method Reference
subtitle: Recovery data shows a robot how to get back on track after a mistake.
---

## Why Recovery Data Is Hard

A robot trained only on flawless demonstrations never learns what to do when something goes slightly wrong. Once it drifts off track at test time, small errors snowball into failure.

Generating recovery examples in simulation seems easy until you try adding random noise:

- **The expert fights back (Stage 4).** A smart controller immediately corrects live nudges, creating jitter instead of a real mistake.
- **Unchecked nudges break physics (Stages 2, 4, and 5).** Blindly pushing commands off course causes jammed contacts, interpenetration, or impossible grips.
- **Random timing wastes budget (Stage 3).** Most of a task is forgiving open motion, while small errors matter most during brief contact bottlenecks.
- **Full rollouts dilute training (Stage 6).** Keeping the whole recording buries the brief recovery inside ordinary motion—and includes the bad actions that caused the mistake.

## How the Six Stages Work

First, we measure how far we can push the robot safely and find where small mistakes matter most. Then we inject one clean mistake per trial, let the expert recover, and keep only the moments worth copying.

1. **Expert & Control Groups:** Build one state-aware expert that handles both normal runs and recoveries, and define which movements can be disturbed.
2. **Cap Validation:** Test disturbance limits alone and together in simulation, shrinking limits when repeated violations or combined stress tests warrant it.
3. **Sensitivity Calibration:** Focus collection on fragile moments while keeping every eligible phase in the sampling pool.
4. **Disturbance Injection:** Freeze a short clean plan, smoothly bend it off course under safety guards, and hand control right back.
5. **Validation & Filtering:** Audit finished runs for unrealistic contact, erratic motion, stalls, and overly slow recoveries.
6. **Trimming & Packing:** Keep only the active recovery plus a short follow-up tail, and mix clips fairly by usable training windows.

:::callout note Anatomy of One Trial
Every trial runs two attempts from the exact same starting scene:

- **Clean twin:** The expert completes the task undisturbed with zero backtracking.
- **Disturbance $[k_{\text{start}}, k_{\text{end}})$:** The robot follows a frozen plan with a smooth growing offset. This is **open-loop**—the expert cannot fight the error as it develops.
- **Handoff $k_{\text{end}}$:** Control returns immediately to the live expert from wherever the robot ended up.
- **Trimmed clip $[k_{\text{end}}, t_{\text{trim}})$:** Training starts at handoff, keeping the recovery while dropping every disturbed action.
:::

:::diagram assets/diagrams/pipeline-overview.svg Three offline per-task stages set up the expert and calibrations; the final stages collect trials, filter them, and pack training splits.
:::

## Example: Round Peg-in-Hole

Stages 1–6 follow one running example—**Round Peg-in-Hole**—on a fixed scene (Stage 1 shows how limits scale when object geometry changes). Watch the peg catch on the hole rim, lift, re-center, and finish the insertion.

:::video-triptych assets/data/overview_triptych.json Left to right: the clean twin, the full disturbed rollout with a rim catch and recovery, and the trimmed recovery clip kept for training.
:::

## Pipeline Stages

:::stage-cards

## Benchmark Tasks

See how the [four benchmark tasks](tasks/index.html) adapt the same six-stage method across different robots and contact regimes.

:::task-cards
