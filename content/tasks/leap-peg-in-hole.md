---
title: LEAP Dexterous Peg-in-Hole
eyebrow: Benchmark Task
subtitle: Pinch a peg with three robotic fingers on a 23-DoF arm-and-hand system, carry it over a socket, and insert it cleanly.
---

## Task Overview

A 7-joint xArm7 carries a 16-joint four-finger LEAP Hand (23 joints total). The thumb, index, and middle fingers pinch a cylindrical peg, carry it over a receiver hole, align it, and push it in. Both pipelines keep world-frame palm motion separate from palm-frame fingertip grip width so the fingers never fight the arm.

| Property | Details |
| --- | --- |
| **Robot** | 7-DoF xArm7 + 16-DoF LEAP Hand (23 DoF total) |
| **Main failure mode** | Catching the socket rim or holding the peg crookedly inside the three-finger tripod |
| **How recovery helps** | Clean Demos **69.5%** → Policy-Guided Recovery **98.8%** (+29.3 pp) and No-Policy **98.5%** (+29.0 pp) |
| **Diverse demo yield** | **31 / 32 (96.9%)** clean pass, grasp yaw ±72°, plus 7-DoF elbow-swivel variation |

## Recovery Example

When a push catches the peg on the receiver rim, the expert clears the rim with a single backtrack, re-aligns the three-finger grasp, and seats the peg cleanly.

:::video-sync assets/data/task_leap_walkthrough.json Clean twin beside the disturbed rollout showing a rim catch, single rim-clear backtrack, and clean insertion.
:::

## Diverse Demo Branching Overlay

On the 23-joint system, Black-Box v4 combines curved palm trajectories, rotated tripod grasps up to ±72 degrees, varied fingertip spreads, and natural elbow-swivel redundancy while staying cleanly inside the camera view.

:::video assets/diverse/leap_peg_in_hole_fan.mp4
poster: assets/diverse/leap_peg_in_hole_fan.png
Gold path is the original expert; cyan, magenta, and green show three farthest-apart diverse demonstrations on the same layout.
:::
