---
title: Diverse Demo Pipeline: Overview & Videos
eyebrow: Diverse Demo Pipeline
---

## What It Does

A typical scripted expert solves every layout along one deterministic path. Real motions are naturally much more diverse, with varied motion arcs, grasps, and tempo.

Our diverse demonstration engine wraps an existing reactive scripted policy and generates diverse smooth branches purely from simulator physics, without per-task engineering. This forms the first layer of our data stack—broadening clean, on-manifold motions and grasps before our [Recovery Pipeline](recovery/overview.html) adds off-manifold contact error corrections.

## Branching Overlay Videos Across All Four Tasks

Videos show different generated executions from the same starting state.

### Round Peg-in-Hole

:::video assets/diverse/round_insert_fan.mp4
poster: assets/diverse/round_insert_fan.png
label: Round Peg-in-Hole · Branching Overlay
fps: 16
steps: 118
Gold is the original stiff expert (7.3 s); cyan, magenta, and green are three farthest-apart diverse runs.
:::

### Planar Push-to-Zone

:::video assets/diverse/push_zone_fan.mp4
poster: assets/diverse/push_zone_fan.png
label: Planar Push-to-Zone · Branching Overlay
fps: 16
steps: 233
Wide sweeping reaches and varied pushing speeds from the exact same starting layout.
:::

### Hex Nut Threading

:::video assets/diverse/nut_on_bolt_fan.mp4
poster: assets/diverse/nut_on_bolt_fan.png
label: Hex Nut Threading · Branching Overlay
fps: 16
steps: 259
Multi-stroke nut threading with diverse approach, carry, reset, and retreat arcs.
:::

### LEAP Dexterous Peg-in-Hole

:::video assets/diverse/leap_peg_in_hole_fan.mp4
poster: assets/diverse/leap_peg_in_hole_fan.png
label: LEAP Dexterous Peg-in-Hole · Branching Overlay
fps: 16
steps: 203
23-DoF dexterous hand branching overlay with rotated tripod grasps and curved palm arcs.
:::

Next: read the concise one-page walkthrough of the [Diverse Demo Method](diverse/method.html).
