---
title: Diverse Demo Pipeline: Overview & Videos
eyebrow: Diverse Demo Pipeline
subtitle: Turn one stiff scripted expert into a wide fan of smooth, human-like approaches, grips, and rhythms—with zero per-task code.
---

## What It Does

A normal scripted expert solves every layout along one identical line, wrist angle, and speed. Real human demonstrations naturally arc sideways, clear obstacles at different heights, grasp symmetric parts from different angles, and move at varied rhythms.

Our diverse demonstration engine (**Black-Box v4**) wraps any reactive expert and generates smooth human-like branches purely from simulator physics, using **zero task names and zero per-task glue**.

- **98.4% clean pass yield** on single-scene layouts (126 of 128 rollouts across all four tasks).
- **93.8% clean pass yield** on full domain-randomized layouts (60 of 64 rollouts).
- **100% compatible** with our recovery pipeline.

## Branching Overlay Videos Across All Four Tasks

Each full-width video replays the exact same starting layout. The **gold line** is the original scripted expert. The **cyan, magenta, and green ghosts** are the three farthest-apart diverse runs (out of 8 sampled) fanning out in sync from the same fixed home pose.

### Round Peg-in-Hole

Curved reaches, varied carry arcs, grasp yaw rotation, and different speeds from the same starting pose (32/32 clean pass).

:::video assets/diverse/round_insert_fan.mp4
poster: assets/diverse/round_insert_fan.png
label: Round Peg-in-Hole · Branching Overlay
fps: 16
steps: 118
Gold is the original stiff expert (7.3 s); cyan, magenta, and green are three farthest-apart Black-Box v4 runs.
:::

### Planar Push-to-Zone

Wide sweeping approaches from both sides and varied heights before lining up cleanly behind the block (31/32 clean pass).

:::video assets/diverse/push_zone_fan.mp4
poster: assets/diverse/push_zone_fan.png
label: Planar Push-to-Zone · Branching Overlay
fps: 16
steps: 233
Wide sweeping reaches and varied pushing speeds from the exact same starting layout.
:::

### Hex Nut Threading

Automatically detects both contact strokes and the empty wrist-reset gap in between, bending every free-space arc without clipping the steel stud (32/32 clean pass).

:::video assets/diverse/nut_on_bolt_fan.mp4
poster: assets/diverse/nut_on_bolt_fan.png
label: Hex Nut Threading · Branching Overlay
fps: 16
steps: 259
Multi-stroke nut threading with diverse approach, carry, reset, and retreat arcs.
:::

### LEAP Dexterous Peg-in-Hole

Combines curved palm paths, rotated three-finger tripod grasps up to ±72°, varied fingertip spreads, and 7-DoF elbow swivel while staying inside the camera frame (31/32 clean pass).

:::video assets/diverse/leap_peg_in_hole_fan.mp4
poster: assets/diverse/leap_peg_in_hole_fan.png
label: LEAP Dexterous Peg-in-Hole · Branching Overlay
fps: 16
steps: 203
23-DoF dexterous hand branching overlay with rotated tripod grasps and curved palm arcs.
:::

Next: read the concise one-page walkthrough of the [Diverse Demo Method](diverse/method.html).
