---
title: In-Distribution Success Rate
eyebrow: Experiment 1 · With vs. Without Recovery Data
subtitle: Replacing half of the clean training windows with recovery clips lifts average policy success from 70.1% to 84.4% at the exact same data budget.
---

## Bottom Line

Training a World-Action Model on a **50/50 mix of clean demos and recovery clips** beats training on **100% clean demos** on every single task, using the **exact same total number of training windows**.

- **Policy-Guided recovery** raises 4-task average success from **70.1% to 84.4%** (+14.3 pp), with the biggest jumps on LEAP Dexterous Peg-in-Hole (**+29.3 pp**) and Round Peg-in-Hole (**+18.0 pp**).
- **No-Policy recovery** already matches or closely trails Policy-Guided recovery on 3 of 4 tasks (even at half the training steps), while Hex Nut Threading still benefits strongly from knowing the baseline policy's exact failure moments.

## Setup

- **Single-scene in-distribution eval:** Four manipulation tasks with fixed camera and studio lighting, tested on **200 unseen layouts per seed**.
- **Strictly matched budget:** Every method trains on the exact same total window budget (1,000 clean demos worth of windows per task). Recovery methods swap 50% of those windows for trimmed recovery clips.
- **Training budgets shown:** Clean Demos (3 seeds; 2 on matched Hex Nut) and Policy-Guided recovery (2 seeds) are full-budget confirmed on all four tasks. No-Policy recovery (2 seeds) is currently shown at the 60k-step screen while full-budget runs are pending.

## Headline Results

:::diagram assets/plots/in_dist_sr_bars.png Closed-loop success rate across 200 unseen layouts per seed (dots show individual seeds). Clean Demos and Policy Method are full-budget confirmed; No-Policy Method is currently shown at the 60k screen.
:::

| Task | Clean Demos (Full) | No-Policy (60k Screen) | Policy-Guided (Full) | Policy Gain vs. Clean |
| --- | --- | --- | --- | --- |
| **Round Peg-in-Hole** | 71.2% | 86.0% | **89.2%** | **+18.0 pp** |
| **Planar Push-to-Zone** | 92.2% | **97.8%** | **97.8%** | **+5.6 pp** |
| **LEAP Dexterous Peg-in-Hole** | 69.5% | 98.5% | **98.8%** | **+29.3 pp** |
| **Hex Nut Threading** | 47.5% | 37.2% | **51.8%** | **+4.3 pp** |
| **4-Task Average** | **70.1%** | 79.9% *(60k)* | **84.4%** | **+14.3 pp** |

## Learning Curves

Recovery-trained models pull ahead early in training and keep climbing cleanly through full-budget decay.

:::diagram assets/plots/in_dist_sr_curves.png Success rate over training steps. Circles mark warm intermediate checkpoints; diamonds mark cooled final checkpoints on 200 unseen resets per seed.
:::

## Side-by-Side Closed-Loop Rollouts

Left: **Clean-Only** policy. Right: **Recovery-Trained** policy on the exact same unseen test layout.

:::video assets/videos/vid_why_recovery_round.mp4
fps: 8
steps: 76
Round Peg-in-Hole: Clean-Only catches the rim and stalls, while Recovery-Trained lifts clear, re-centers, and inserts.
:::

:::video assets/videos/vid_rollout_nut_paired.mp4
fps: 10
steps: 155
Hex Nut Threading: Clean-Only fails after slipping on the stud, while Recovery-Trained adjusts its grip and threads the nut all the way down.
:::
