---
title: Diverse Demo Pipeline
eyebrow: Part 3 · Method
subtitle: Turn one stiff scripted expert into a wide fan of smooth, human-like demonstrations with zero task names and zero per-task code.
---

## Bottom Line

A standard scripted expert solves every layout along one rigid, predictable line. Real people reach for objects along different curved arcs, grip symmetric parts from different wrist angles, adjust jaw width, and move at varied rhythms.

Our diverse demonstration engine (**Black-Box v4**) wraps any existing reactive expert and generates smooth, human-like variations purely from simulator physics. It uses **zero task names, zero hardcoded phase lists, and zero lines of per-task glue**, achieves **98.4% clean pass yield** on single-scene layouts (126 of 128 rollouts) and **93.8%** on full domain-randomized layouts (60 of 64 rollouts), and composes directly with our recovery pipeline.

## Branching Overlays Across All Four Tasks

Each video below replays the exact same starting layout. The **gold path** is the original scripted expert. The **cyan, magenta, and green ghosts** are the three farthest-apart diverse rollouts (out of 8 sampled per layout) running in sync from the exact same fixed home pose.

:::video-gallery assets/data/diverse_fan_gallery.json Matched-scene branching overlays across all four benchmark tasks. Gold is the original expert; cyan, magenta, and green show diverse Black-Box v4 demonstrations fanning out in space, grip orientation, and timing.
:::

## How It Works in Four Steps

:::section-cards-2 Diverse Demo Pipeline

## Headline Benchmark Metrics

Every rollout is scored honestly with zero silent filtering. Failed, backtracked, or jittery rollouts are always counted in clean yield and never allowed to inflate diversity scores.

| Benchmark Mode | Clean Pass Yield | Geometry Spread Score | Trajectory Spread Score | Per-Task Code |
| --- | --- | --- | --- | --- |
| **Single-Scene (128 rollouts, 4 tasks)** | **98.4%** (126 / 128) | 63.2 / 100 | 74.8 / 100 | 0 lines |
| **Full Domain Randomization (64 rollouts, 4 tasks)** | **93.8%** (60 / 64) | 62.1 / 100 | 74.0+ / 100 | 0 lines |
| **Diverse + Recovery (128 single-scene / 64 full-DR)** | **93.0%** / **93.8%** clean recovery | 100% stay on diverse branch | 0 long stalls | 0 lines |
