---
title: Recovery Pipeline: Overview & Videos
eyebrow: Recovery Pipeline
subtitle: Push a simulated robot smoothly off course, let a reactive expert fix the mistake, and keep only the recovery for training.
---

## What It Does

A robot trained only on flawless runs freezes whenever it catches a rim or misses slightly. Our recovery pipeline creates realistic, recoverable mistakes in simulation and records clean expert corrections—with **zero task names, zero stage labels, and zero hand-tuned cap tables**.

Every recovery episode starts from an undisturbed **clean twin** of the exact same layout:

1. **Clean prefix:** Replay the normal run up to the push start.
2. **Smooth push:** Gently steer the arm off course for 0.25 to 0.75 seconds without letting the expert fight back.
3. **Instant handoff:** Drop the artificial push completely and let the live expert recover on its own.
4. **Trimmed clip:** Keep only the recovery from handoff until the robot and object rejoin the clean path, plus a short follow-through tail.

## Anatomy of One Recovery Clip

Watch how one Round Peg-in-Hole trial turns into a short, focused training clip.

:::video-triptych assets/data/overview_triptych.json Left to right: the clean twin, the full disturbed rollout with a rim catch and lift-and-realign recovery, and the short trimmed recovery clip kept for training.
:::

## Video Examples Across All Four Tasks

Below are real trimmed recovery clips from all four tasks played in slow motion. Watch the robot escape a caught rim, re-center a drifting block, clear a dexterous hand jam, and re-grip a slipped nut.

:::video assets/videos/vid_4task_recoveries.mp4
4x slow motion real recovery clips: Round Peg-in-Hole rim-catch escape, Planar Push-to-Zone off-center correction, LEAP Dexterous Peg-in-Hole rim clearance, and Hex Nut Threading re-grip recovery.
:::

Next: read the concise one-page walkthrough of the [Recovery Method](recovery/method.html).
