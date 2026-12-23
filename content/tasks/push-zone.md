---
title: Planar Push-to-Zone
eyebrow: Benchmark Task
subtitle: Slide a block across the table into a target circle without grasping it, correcting its heading whenever it drifts off-center.
---

## Task Overview

A 6-joint YAM arm uses its closed parallel jaws as a rigid pusher to slide a block across the table into a target circle. Because the robot never grips the block, pushing slightly off-center spins the block or lets it slip off the pusher edge.

| Property | Details |
| --- | --- |
| **Robot** | YAM 6-DoF arm with closed parallel jaws |
| **Main failure mode** | Block rotating off-center or slipping off the pusher tip |
| **How recovery helps** | Clean Demos **92.2%** → Policy-Guided & No-Policy Recovery **97.8%** (+5.6 pp) |
| **Diverse demo yield** | **31 / 32 (96.9%)** clean pass, wide sweeping approaches up to ±10.6 cm |

## Recovery Example

After a push shifts the arm sideways while lowering toward the block, the reactive expert steers smoothly behind the block's center and pushes it cleanly into the target zone.

:::video-sync assets/data/task_push_zone_walkthrough.json Clean twin beside the disturbed rollout: the expert recovers cleanly behind the block and finishes the push.
:::

## Diverse Demo Branching Overlay

The pipeline automatically detects that this is a sliding task (the block never lifts) and generates wide sweeping approaches and varied pushing speeds from the fixed home pose.

:::video assets/diverse/push_zone_fan.mp4
poster: assets/diverse/push_zone_fan.png
Gold path is the original expert; cyan, magenta, and green show three farthest-apart diverse demonstrations on the same layout.
:::
