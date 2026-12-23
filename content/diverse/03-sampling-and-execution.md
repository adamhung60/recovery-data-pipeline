---
title: 3. Smooth Branches & Gates
eyebrow: Diverse Demo Pipeline · Step 3 of 4
subtitle: Sample well-spread motion plans, guide the original expert through a virtual frame with one smooth filter, and check every rollout against nine realism gates.
---

## Bottom Line

Once safe bounds are calibrated, generating a diverse demonstration takes three clean pieces: sample a well-spread motion plan, run the original expert inside a shifted **virtual frame** so its logic still works unchanged, and verify every rollout against nine strict quality gates.

## Four Ingredients of Human-Like Diversity

When we generate multiple demonstrations for the same scene, we use stratified sampling so the branches spread out evenly instead of clumping together. Each branch varies four natural dimensions while always starting from the exact same real-world home pose:

1. **Curved free-space arcs.** Smooth cubic splines bend the initial reach sideways and upward, enter contact along an oblique approach cone, and curve interior carry, reset, and retreat paths through one jerk-bounded smooth filter.
2. **Object-frame grasp and contact offsets.** Rotate wrist yaw around symmetric parts, shift grip height or contact offset slightly, vary pre-grasp jaw width or fingertip spread, and swivel the 7-joint arm's redundant elbow naturally on the dexterous hand task.
3. **Decoupled timing and rhythm.** Vary overall speed and let wrist rotation and gripper opening finish slightly earlier or later than arm translation, just like a human operator.
4. **Live kinematic and camera checks.** Every sampled grasp offset is verified against joint limits and table collisions before execution, and every waypoint is clamped to stay cleanly inside the camera view.

## Virtual-Frame Execution (Keeping the Original Expert Intact)

We never rewrite the expert's task logic. Instead, during contact segments we apply the **inverse** of the sampled grasp offset to the observation before handing it to the original expert, then apply the **forward** offset back onto the expert's output command.

From the original expert's point of view, everything looks completely normal. In the real simulator, the arm smoothly executes the rotated grasp, curved carry arc, and new tempo.

:::callout note Exact Zero-Amplitude Parity
Setting the diversity amplitude to 0.0 bypasses all offsets and reproduces the original expert bit-for-bit.
:::

## Static Branching Maps Across All Four Tasks

The stills below show the full 3D-to-2D projected end-effector ribbons at interaction onset for each task. Gold is the original expert; cyan, magenta, and green are the three farthest-apart branches out of eight sampled on the same layout.

:::diagram assets/diverse/round_insert_fan.png Round Peg-in-Hole branching map: varied curved reaches, approach heights, carry arcs, and grip angles from the same shared home pose.
:::

:::diagram assets/diverse/push_zone_fan.png Planar Push-to-Zone branching map: wide sweeping arcs from both sides before lining up cleanly behind the block.
:::

:::diagram assets/diverse/nut_on_bolt_fan.png Hex Nut Threading branching map: varied initial approach, carry arc, intermediate wrist-reset arc, and final retreat.
:::

:::diagram assets/diverse/leap_peg_in_hole_fan.png LEAP Dexterous Peg-in-Hole branching map: curved palm trajectories, rotated tripod grasps, and varied finger configurations.
:::

## Nine Hard Quality & Realism Gates

Every rollout must execute cleanly in one forward pass and pass all nine automated gates:

1. **Task success** with no safety violations.
2. **Zero backtracks** (nominal demonstrations must succeed cleanly without accidental retries).
3. **All physical checks** (insertion depth, containment, threading, stability, and clean release).
4. **Physics quality audit** (penetration, contact forces, forbidden collisions, joint steps, and acceleration limits).
5. **Camera visibility** (manipulated object and active hand stay strictly inside the camera frame).
6. **Smoothness and jerk ceilings** (prevents robotic jitter while permitting brisk curved arcs).
7. **Path efficiency** (allows bold single arcs while rejecting pointless loops or wandering).
8. **Bounded duration** (within 0.5× to 2.0× of the original expert's time, and at most 32 seconds).
9. **Fixed home pose** (exact match to the real-world starting joint pose at step zero).
