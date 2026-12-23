---
title: Project Summary
eyebrow: Overview
subtitle: Teaching robots to manipulate tightly fitting objects reliably by generating realistic recovery clips and diverse human-like demonstrations in simulation.
---

## Bottom Line

Robots trained only on perfect, repetitive demonstrations break down as soon as reality is slightly off. We build two simple, physics-driven simulation pipelines that fix both halves of the problem without hand-tuned task rules:

1. A **Recovery Pipeline** that pushes a simulated robot smoothly off course and records how an expert fixes the mistake.
2. A **Diverse Demo Pipeline** that turns one stiff scripted expert into a wide fan of smooth, human-like approaches, grips, and rhythms.

In our first controlled experiment across four contact-rich tasks, swapping half of the clean training data for recovery clips lifted average policy success from **70.1% to 84.4%** at the exact same total data budget.

:::video assets/videos/vid_why_recovery_round.mp4
On the exact same unseen test layout, a robot trained only on perfect demonstrations gets stuck on the hole rim forever. A robot trained with our recovery data lifts clear, re-centers the peg, and inserts it cleanly.
:::

## Why Perfect Scripted Demos Fall Short

Training a vision-based robot policy on clean simulation data runs into two everyday failure modes.

- **No practice fixing small errors.** During tight contact tasks like peg insertion or nut threading, being off by two millimeters catches the rim or jams the threads. A policy trained only on flawless runs has never seen how to back up, re-align, and try again.
- **One stiff path every time.** A normal scripted expert approaches every object from the exact same height, angle, grip orientation, and speed. Real human demonstrations naturally vary across smooth curved paths, different wrist angles, and different speeds, which makes learned policies much less brittle.

## Project Objectives

Our goal is to generate high-quality manipulation training data for World-Action Models using plain physical rules that transfer cleanly to any new task or robot.

- **Keep both pipelines task-agnostic.** Neither pipeline relies on hand-written task rules, phase-name lists, or extra helper models. Both discover safe physical limits directly in the simulator.
- **Make recoveries honest and clean.** Every recovery clip hides the artificial push from training, rejects fake prying or physics glitches, and matches the exact camera and lighting of clean demonstrations.
- **Combine diversity and recovery seamlessly.** When a diverse demonstration gets pushed off course, the recovery repairs back onto that active diverse grasp and path instead of snapping back to one rigid default path.
- **Verify gains fairly at matched data budgets.** When we test policies, clean-only models and recovery-trained models always receive the exact same total number of training windows and identical test layouts.

## How This Site Is Organized

| Section | What It Covers | Current Status |
| --- | --- | --- |
| **[Recovery Pipeline](recovery/index.html)** | Five-step method for generating, filtering, and packing recovery clips, with slow-motion videos. | Complete |
| **[Diverse Demo Pipeline](diverse/index.html)** | Four-step method for generating varied human-like demonstrations and combining them with recovery, with branching overlay videos. | Complete |
| **[Experiment Results](results/index.html)** | First controlled experiment comparing in-distribution success rate with versus without recovery data. | Experiment 1 ready; larger campaigns in progress |
| **[Benchmark Tasks](tasks/index.html)** | Overview of the four contact-rich MuJoCo tasks used across both pipelines and all experiments. | Complete |

## Four Contact-Rich Benchmark Tasks

Everything on this site is tested across four tasks spanning two different robots: a 6-joint arm with parallel jaws and a 23-joint arm with a four-finger dexterous hand.

:::task-cards
