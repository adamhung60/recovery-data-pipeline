---
title: Round Peg-in-Hole
eyebrow: Benchmark Task
subtitle: Pick up a round peg, carry it above a matching hole, and insert it straight down without catching the rim.
---

## Task Overview

A 6-joint YAM arm with parallel jaws grasps a cylindrical peg, carries it over a matching socket, aligns it, and seats it to depth. Even a 2-millimeter error near the hole catches the rim and stalls a policy that has never seen a lift-and-recenter recovery.

| Property | Details |
| --- | --- |
| **Robot** | YAM 6-DoF arm with parallel jaws |
| **Main failure mode** | Catching the hole rim during alignment or insertion |
| **How recovery helps** | Clean Demos **71.2%** → Policy-Guided Recovery **89.2%** (+18.0 pp) |
| **Diverse demo yield** | **32 / 32 (100%)** clean pass, grasp yaw -72° to +12°, approach cone 21.5° |

## Recovery Example

When a push catches the peg on the hole rim, the reactive expert lifts the peg clear, re-centers above the bore, and finishes the insertion cleanly.

:::video-sync assets/data/task_round_insert_walkthrough.json Clean twin beside the disturbed rollout showing a rim catch, lift-and-realign recovery, and insertion.
:::

## Diverse Demo Branching Overlay

From the exact same starting layout, Black-Box v4 fans out across curved reaches, carry arcs, grip angles, and speeds without any task-specific code.

:::video assets/diverse/round_insert_fan.mp4
poster: assets/diverse/round_insert_fan.png
Gold path is the original expert; cyan, magenta, and green show three farthest-apart diverse demonstrations on the same layout.
:::
