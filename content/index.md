---
title: Project Summary
eyebrow: Overview
subtitle: Generating realistic recovery clips and diverse human-like demonstrations in simulation so robots handle tight contact tasks reliably.
---

## Bottom Line

Robots trained only on perfect, repetitive scripted demonstrations fail easily on tight contact tasks. We solve both halves of this problem with two task-agnostic simulation pipelines:

1. **[Recovery Pipeline](recovery/overview.html):** Gently push a simulated robot off course, let a reactive expert fix the mistake, and train only on the recovery.
2. **[Diverse Demo Pipeline](diverse/overview.html):** Turn one stiff scripted expert into a wide fan of smooth, human-like paths, grips, and rhythms.
3. **[Combining Both](combined/index.html):** Run recovery directly on top of diverse demos so the robot fixes mistakes without snapping back to one rigid path.

In our first controlled experiment across four tasks, swapping half of the clean data for recovery clips raised average success from **70.1% to 84.4%** at the exact same data budget.

:::video assets/videos/vid_why_recovery_round.mp4
fps: 8
steps: 76
Same unseen test layout: a clean-only policy gets stuck on the hole rim forever, while a recovery-trained policy lifts clear, re-centers, and inserts cleanly.
:::

## Motivation

- **Perfect demos teach no recovery.** When a peg catches a rim or a nut slips by two millimeters, a robot trained only on flawless runs has never seen how to back up and try again.
- **Scripted demos are too repetitive.** A standard expert approaches every layout along one identical line, angle, and speed. Real human demonstrations vary smoothly across arcs, wrist angles, grip widths, and timing.

## Objectives

- **Zero task-specific rules.** Both pipelines discover safe limits directly from simulator physics, with no hand-tuned cap tables or hardcoded stage lists.
- **Clean, honest data.** Artificial pushes are hidden from policy training, physics glitches and fake prying are filtered out, and camera lighting matches clean demos identically.
- **Fair evaluation.** Clean-only and recovery-trained models always train on the exact same total number of training windows and are tested on identical unseen layouts.

## Four Benchmark Tasks

Everything on this site is evaluated across four contact-rich MuJoCo tasks spanning two robots:

- **Round Peg-in-Hole** (YAM 6-DoF arm + parallel jaws): pick up a round peg and insert it straight into a tight hole.
- **Planar Push-to-Zone** (YAM 6-DoF arm + closed pusher): slide a block across the table into a target circle without grasping it.
- **Hex Nut Threading** (YAM 6-DoF arm + parallel jaws): seat a hex nut on a threaded steel bolt, turn one stroke, release and unwind the wrist, regrip, and thread it down.
- **LEAP Dexterous Peg-in-Hole** (xArm7 + 16-DoF four-finger LEAP Hand): pinch a peg with three fingers and seat it into a hole.
