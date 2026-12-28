---
title: Diverse Demo Pipeline: Method
eyebrow: Diverse Demo Pipeline
---

## 1. Slice by Contact Physics

We first run the expert once and classify every step as either:

- **Free motion:** moving freely through open space—either empty-handed or carrying a rigidly held object clear of the table and fixtures with no active in-hand motion.
- **Active contact:** robot and object interacting against a surface or fixture, or actively moving relative to the palm during in-hand manipulation (such as in-hand reorientation).

We then aggregate these labels into a few phases. For example, a pick-and-place task starts with free motion, then an active contact grasping phase, then free motion while carrying the object, then active contact to place and release it, then a final free motion retreat.

## 2. Calibrate Safe Variation Ranges

Different tasks, phases, and directions have very different safe ranges, and obstacle clearances are rarely symmetric. Before collecting data, we automatically probe nominal trajectories in simulation one axis at a time—running a **continuous signed (`+` and `-`) binary search** per phase so even tight-tolerance tasks discover real non-zero margins without arbitrary clamps:

- **Per-axis calibration:** Across every free and contact phase (including additional contact phases on multi-stroke tasks like Hex Nut Threading), we independently calibrate grasp yaw, height, side and forward offsets, tilt, jaw width or auto-detected active fingertip spread and offsets, approach cone angle, free-space side bows, height arches, mid-air orientation sway, retreat poses, and per-phase speeds. Each signed direction stops at the largest magnitude that still passes task success with zero backtracks and clears all physics and human-motion checks.
- **Joint tightening:** Next, all variations are turned on together. Whenever a combined run fails, we shrink the ranges tied to the failing check slightly and retest until every combined run passes cleanly.

## 3. Sample varied natural motions

- **Smooth motion variation:** We use smooth splines to bend the initial reach into an oblique approach cone, and one jerk-bounded smooth filter curves carry, reset, and retreat paths in both position and orientation—covering low-skimming to high-lifting arches, gentle mid-air orientation sway, gradual yaw drift on symmetric grasps, and broad retreat end poses while staying inside camera bounds.
- **Contact variation:** For each contact phase, we vary the approach posture as well as the points at which contact is made; on multi-stroke tasks, each contact phase samples its own calibrated offset and blends smoothly across the free motion in between.
- **Timing variation:** We sample an independent speed multiplier for each phase (smoothly blended across boundaries) alongside relative timing between arm translation, wrist rotation, and gripper opening.
- **Keeping the expert from fighting back:** Because the original expert is closed-loop, simply adding a grasp or path offset to its commands would cause it to steer back and undo the variation. Instead, before each step we subtract our chosen grasp offset from the hand pose shown to the expert (and subtract any mid-air curve offset from both the hand and held object), let the expert compute its normal action, and add the exact same offset back onto its output command. The expert runs unmodified while the robot smoothly executes the varied grasp and curved path.

## 4. Verify with Hard Realism Gates

We require rollouts to pass the following checks:

- **Physical quality:** Task success, no backtracking, physics quality audit (no unsafe forces, penetration, or collisions).
- **Human-like motion:** Smooth jerk limits, no wandering loops, bounded duration, keep the object and active hand cleanly inside the camera view.

:::diagram assets/diverse/round_insert_fan.png Example diverse rollouts: gold shows the original expert; cyan, magenta, and green show three varied trajectories from the same start.
:::

While this pipeline broadens clean motions and grasps across the task, every kept run still succeeds without mistakes. Next, our [Recovery Pipeline](recovery/overview.html) reuses the same physics phase slicing and signed directional calibration to generate off-manifold contact error corrections.
