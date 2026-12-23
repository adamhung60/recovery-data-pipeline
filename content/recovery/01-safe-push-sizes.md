---
title: 1. Safe Push Sizes
eyebrow: Recovery Pipeline · Step 1 of 5
subtitle: Split the active task into 10 equal time slices with no stage labels, and climb one shared 4-step push ladder in every direction to find safe limits automatically.
---

## Bottom Line

A 20-millimeter nudge is completely fine while carrying a peg in open air, but the same 20-millimeter nudge will jam violently once the peg is inside a hole. Instead of hand-writing push limits for every task and stage, Step 1 measures safe push sizes directly in the simulator.

## Split the Task into 10 Equal Time Slices

We never give the pipeline stage names like reach, grasp, carry, or insert.

First, we find the active part of each clean demonstration: from the start of the episode until the object settles within 2 millimeters and 2 degrees of its final resting pose. Everything after settlement is just the arm pulling away, so we ignore it.

Then we divide that active stretch into **10 equal time slices**, from 0% to 100% progress. Using normalized progress means faster and slower demonstrations line up cleanly across layouts.

## Climb One Shared 4-Step Ladder

Across roughly 64 clean scenes per task, we test each of the 7 robot directions independently inside each time slice:

- **Position directions:** left-right, forward-back, and up-down (2 mm, 5 mm, 10 mm, 20 mm).
- **Rotation directions:** roll, pitch, and yaw (1.4°, 3.4°, 6.9°, 13.8°).
- **Gripper direction:** jaw width or tripod finger spread (1 mm, 2 mm, 4 mm, 8 mm).

For every slice and every direction, the simulator climbs the four rungs from smallest to largest. It stops climbing as soon as either of two things happens:

1. **Clean recovery drops below 80%.** The push is too large for the expert to fix reliably.
2. **Fake prying exceeds 20%.** The robot is wedged against a rigid object and pushing harder only builds force without actually moving the part.

:::diagram assets/figures/step1_ladder.png Real examples discovered automatically across the 10 slices: open-air carry allows 20 mm pushes, tight insertion stops at 5 mm, a locked nut switches sideways pushes off completely, and spinning a round peg switches off because it has no effect.
:::

## Dead and Dangerous Directions Turn Off Automatically

Because every direction must both move something meaningfully and recover cleanly, useless or harmful pushes vanish on their own.

- **No-effect directions turn off.** Spinning a round peg around its own axis changes nothing about insertion, so yaw is automatically disabled there.
- **Locked contact directions turn off.** Once a hex nut is seated on steel threads, pushing it sideways only pries against the bolt without moving the nut, so sideways pushes turn off automatically in that slice.

:::callout insight Why 10 Equal Slices Beat Stage Lists
Skipping stage names removes a whole layer of fragile task-specific glue. Any new task or robot uses the exact same 10-slice ladder with zero edits.
:::
