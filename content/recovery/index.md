---
title: Recovery Data Pipeline
eyebrow: Part 2 · Method
subtitle: Five plain physical steps that push a simulated robot off course, record a clean expert recovery, filter out glitches, and build a balanced training set.
---

## Bottom Line

To teach a robot how to recover from mistakes, we replay a clean demonstration, smoothly nudge the robot off course for about half a second, and hand full control back to a reactive expert. We keep only the recovery after the nudge ends, verify it with strict physical checks, and mix it evenly with clean demonstrations.

The entire pipeline uses **zero task names, zero phase labels, and zero hand-tuned cap tables**. The same five steps run unchanged across all four benchmark tasks.

## How One Recovery Clip Is Made

Every recovery episode starts from an undisturbed **clean twin** of the same scene.

- **Clean prefix:** Play the scene normally up to the push start time.
- **Smooth open-loop nudge:** Over 4 to 12 control steps (0.25 to 0.75 seconds at 16 Hz), ease the robot smoothly away from the clean path without letting the expert fight back during the push.
- **Instant handoff:** Drop the artificial offset immediately with no pull-back. Full control returns to the live expert, which must fix the mistake on its own.
- **Trimmed training clip:** Keep only the recovery from handoff until the robot and object rejoin the clean path, plus one short action chunk of follow-through.

:::video-triptych assets/data/overview_triptych.json Left to right on Round Peg-in-Hole: the clean twin, the full disturbed rollout with a rim catch and lift-and-realign recovery, and the short trimmed recovery clip kept for training.
:::

## Five Steps at a Glance

:::section-cards Recovery Pipeline

## Real Recovery Clips Across All Four Tasks

Below are real trimmed recovery clips from our four benchmark tasks played in slow motion. Watch the robot lift off a caught rim, re-center a drifting block, clear a dexterous hand jam, and re-grip a slipped hex nut.

:::video assets/videos/vid_4task_recoveries.mp4
Four real trimmed recovery clips played in 4x slow motion: Round Peg-in-Hole rim-catch escape, Planar Push-to-Zone off-center correction, LEAP Dexterous Peg-in-Hole rim clearance, and Hex Nut Threading re-grip recovery.
:::
