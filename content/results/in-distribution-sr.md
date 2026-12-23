---
title: In-Distribution Success Rate
eyebrow: Experiment 1 · With vs. Without Recovery Data
subtitle: Replacing half of the clean training windows with recovery clips raises average closed-loop success from 70.1% to 84.4% at the exact same data budget.
---

## Bottom Line

Training a World-Action Model on a **50/50 mix of clean demonstrations and recovery clips** beats training on **100% clean demonstrations** on every single task, using the **exact same total number of training windows**.

- **Policy-Guided recovery** lifts 4-task average success from **70.1% to 84.4%** (+14.3 percentage points), with huge gains on LEAP Dexterous Peg-in-Hole (**+29.3 pp**) and Round Peg-in-Hole (**+18.0 pp**).
- **No-Policy recovery** already matches or closely trails Policy-Guided recovery on 3 of 4 tasks (even at half the training steps), though Hex Nut Threading still benefits strongly from targeting the baseline policy's exact failure moments.

## Experimental Setup

Every method is compared fairly under identical simulator, lighting, and budget rules:

- **Tasks and layouts:** Four single-scene manipulation tasks with fixed camera and fixed studio lighting, evaluated on **200 unseen object layouts** per random seed.
- **Strictly matched data budget:** Every model trains on the exact same total training-window budget (equivalent to **1,000 full clean demonstrations** per task). Recovery methods swap 50% of those windows for trimmed recovery clips — never adding extra data.
- **Methods compared:**
  - **Nominal Demos (Clean Only):** 100% clean demonstrations trained to full budget (3 seeds on Round Insert, Push Zone, and LEAP; 2 seeds on matched Hex Nut expert).
  - **No-Policy Method:** 50% clean + 50% Step-1-weighted recovery clips (currently evaluated at the 60k-step fast screen, 2 seeds; full-budget confirmation pending).
  - **Policy Method:** 50% clean + 50% failure-targeted recovery clips trained to full budget (2 seeds on every task: 130k steps on Round Insert and Nut on Bolt, 115k on Push Zone, 100k on LEAP).

## Headline Success Rates

:::diagram assets/plots/in_dist_sr_bars.png Closed-loop success rate across 200 unseen layouts per seed (black dots show individual random seeds). Clean Demos and Policy Method are full-budget confirmed on all four tasks; No-Policy Method is currently shown at the 60k screen.
:::

| Task | Clean Demos Only (Full Budget) | No-Policy Recovery (60k Screen) | Policy-Guided Recovery (Full Budget) | Policy Gain vs. Clean |
| --- | --- | --- | --- | --- |
| **Round Peg-in-Hole** | 71.2% (3 seeds) | 86.0% (2 seeds) | **89.2%** (2 seeds) | **+18.0 pp** |
| **Planar Push-to-Zone** | 92.2% (3 seeds) | **97.8%** (2 seeds) | **97.8%** (2 seeds) | **+5.6 pp** |
| **LEAP Dexterous Peg-in-Hole** | 69.5% (3 seeds) | 98.5% (2 seeds) | **98.8%** (2 seeds) | **+29.3 pp** |
| **Hex Nut Threading** | 47.5% (2 seeds) | 37.2% (2 seeds) | **51.8%** (2 seeds) | **+4.3 pp** |
| **4-Task Average** | **70.1%** | 79.9% *(at 60k)* | **84.4%** | **+14.3 pp** |

## Learning Curves Over Training Steps

Recovery-trained models jump far ahead of clean-only models early in training and keep climbing smoothly through the end of full-budget training.

:::diagram assets/plots/in_dist_sr_curves.png Success rate versus training steps. Circles mark warm intermediate checkpoints; diamonds mark cooled final checkpoints evaluated on 200 unseen resets per seed.
:::

## Side-by-Side Closed-Loop Rollouts

Both videos below compare a **Clean-Only** policy on the left against a **Recovery-Trained** policy on the right on the exact same unseen test layout.

:::video assets/videos/vid_why_recovery_round.mp4
Round Peg-in-Hole (unseen test layout): the Clean-Only robot catches the hole rim and stalls forever, while the Recovery-Trained robot lifts off the rim, re-centers, and finishes the insertion.
:::

:::video assets/videos/vid_rollout_nut_paired.mp4
Hex Nut Threading (unseen test layout): when alignment slips on the steel stud, the Clean-Only robot fails to recover, while the Recovery-Trained robot adjusts its grip and threads the nut all the way down.
:::

## Honest Takeaways and What Comes Next

- **Recovery data clearly pays for itself.** Giving up half of the clean demonstrations to make room for recovery clips produces a large net gain across every task when evaluated in distribution.
- **No-Policy is strong on 3 of 4 tasks, with one clear gap.** On Round Insert, Push Zone, and LEAP, No-Policy recovery already delivers most or all of the gain without training a baseline policy first. On Hex Nut Threading, where failures cluster tightly around seating and regripping the threads, knowing the baseline policy's slip points still matters.
- **Still to come:** Full-budget multi-seed runs for the final No-Policy recipe, full domain randomization tests across varied object shapes and rooms, and policy training on our diverse demonstration pipeline.
