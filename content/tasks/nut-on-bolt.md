---
title: Hex Nut Threading
eyebrow: Benchmark Task
subtitle: Seat a six-sided nut onto a steel bolt, turn it one stroke, release and unwind the wrist, regrip, and thread it all the way down.
---

## Task Overview

Hex Nut Threading is our hardest benchmark task. The 6-joint YAM arm picks up a hex nut, seats it squarely onto a steel threaded stud, twists one stroke, opens its jaws, lifts clear, unwinds its wrist, regrips the hex flats, and finishes the second torque stroke.

| Property | Details |
| --- | --- |
| **Robot** | YAM 6-DoF arm with parallel jaws |
| **Main failure mode** | Misaligned seating on the threads or slipping during grasp and regrip |
| **How recovery helps** | Clean Demos **47.5%** → Policy-Guided Recovery **51.8%** (+4.3 pp) |
| **Diverse demo yield** | **32 / 32 (100%)** clean pass across 2 detected contact epochs and 2 free-space segments |

## Recovery Example

When a compound push nudges the nut off-center while seating it on the bolt, the expert re-centers squarely on the threads and finishes both torque strokes.

:::video-sync assets/data/task_nut_on_bolt_walkthrough.json Clean twin beside the disturbed rollout from seating misalignment through both torque strokes.
:::

## Diverse Demo Branching Overlay

Purely from contact forces, Black-Box v4 automatically discovers both contact epochs and the empty wrist-reset gap between strokes, bending every free-space arc without hitting the steel stud.

:::video assets/diverse/nut_on_bolt_fan.mp4
poster: assets/diverse/nut_on_bolt_fan.png
Gold path is the original expert; cyan, magenta, and green show three farthest-apart diverse demonstrations on the same layout.
:::
