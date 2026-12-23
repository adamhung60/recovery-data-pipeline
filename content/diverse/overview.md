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

Each video plays the exact same starting layout. The **gold line** is the original scripted expert. The **cyan, magenta, and green ghosts** are the three farthest-apart diverse runs (out of 8 sampled) fanning out in sync from the same fixed home pose.

:::video-gallery assets/data/diverse_fan_gallery.json Four-task branching overlays: gold is the original stiff expert, while cyan, magenta, and green show smooth Black-Box v4 variations fanning out in path, grip angle, and speed.
:::

Next: read the concise one-page walkthrough of the [Diverse Demo Method](diverse/method.html).
