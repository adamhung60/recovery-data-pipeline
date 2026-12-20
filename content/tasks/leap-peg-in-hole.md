---
title: LEAP Dexterous Peg-in-Hole
eyebrow: Task Reference · leap_peg_in_hole
subtitle: High-DoF anthropomorphic manipulation separating whole-hand palm transport from coupled tripod fingertip aperture and in-hand pose recovery.
---

## Task & Robot Overview

- Placeholder outline: xArm7 arm mounted with a 23-DoF LEAP anthropomorphic hand grasping a cylindrical peg in a tripod grip and inserting it into a receiver.
- Lower contact-load thresholds reflecting dexterous fingertip interaction, and peg-diameter $D$ scaling across palm and fingertip spaces.

:::diagram assets/diagrams/task-leap-phases.svg Phase graph and palm vs. coupled tripod fingertip control groups for LEAP Dexterous Peg-in-Hole.
:::

## Control Groups & What Mistakes Look Like

- Placeholder outline: separating world-frame palm translation/tilt from palm-frame coupled tripod fingertip aperture during approach and closure, then keeping fingers coupled in their load-bearing grasp after pickup.

## Recovery Walkthrough

:::video-sync assets/data/task_leap_walkthrough.json Clean vs. disturbed LEAP Peg-in-Hole episode illustrating coupled hand-arm error, rim clearing, and re-convergence to the clean twin.
:::
