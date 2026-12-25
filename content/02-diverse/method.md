---
title: Diverse Demo Pipeline: Method
eyebrow: Diverse Demo Pipeline
---

## 1. Slice by Contact Physics

Before adding variation, we run the original expert once and use the same simulator-physics contact classifier shared with our [Recovery Pipeline](recovery/method.html)—never using task or phase labels. Checking robot–object contact force, object–environment contact, lift height above the table, and relative in-hand motion classifies every step as **free motion**, **mid-air carry**, or **contact** (treating active mid-air manipulation, such as in-hand reorientation, as contact rather than rigid carry).

Aggregating those labels slices the episode into an alternating chain of **phases**:

- **Initial free reach** from the fixed robot home pose to first contact.
- **Contact phases** where the robot grasps, slides, threads, or inserts the object (multi-stroke tasks like Hex Nut Threading split into multiple contact phases automatically).
- **Interior free phases** such as mid-air carry or moving empty-handed between strokes.
- **Final retreat tail** after contact ends and the object settles.

Checking whether the object lifts off the table automatically distinguishes sliding tasks from pick-and-place tasks, while contact wrenches (or active fingertip positions on dexterous hands) locate the physical grasp pivot and scene bounds set safe camera margins.

## 2. Calibrate Safe Variation Ranges

Obstacles are rarely symmetric—for example, arching upward over a steel bolt is safe while dipping downward hits it.

- **Directional signed (`+` and `-`) calibration per phase:** Just like our recovery calibrator, we probe positive and negative directions independently on every discovered phase across grasp yaw, height, side and forward offsets, tilt, jaw width or auto-detected active fingertip spread and offsets, approach cone angle, free-space side bows and height arches, and overall speed. Climbing stops in each direction as soon as a test fails a physical or naturalness check.
- **Joint tightening:** Next, all variations are turned on together in quick multi-axis test rounds. Whenever a combined run fails, the tighter contact and arc limits shrink slightly until every combined test passes cleanly.

## 3. Sample and Execute in a Virtual Frame

When generating multiple runs on the same layout, stratified sampling spreads branches evenly instead of letting them clump together. Each branch varies four natural ingredients from the same fixed home pose:

- **Curved free-space paths:** Smooth splines bend the initial reach into an oblique approach cone, and one jerk-bounded smooth filter curves carry, reset, and retreat paths while staying inside camera bounds.
- **Object-frame grasp and posture shifts:** Varied wrist yaw around symmetric parts, small grasp position and tilt shifts, varied pre-grasp jaw width or active fingertip offsets on dexterous hands, and natural elbow swivel on the 7-DoF arm.
- **Decoupled timing:** Faster or slower speed, with wrist rotation and gripper opening allowed to finish earlier or later than arm translation.
- **Virtual-frame execution:** During contact phases, we pass the **inverse** grasp offset into the original expert and apply the **forward** offset back onto its command. The original expert thinks it is doing its normal task while the arm executes the diverse grasp and curve unchanged. Setting diversity amplitude to zero reproduces the original expert bit-for-bit.

## 4. Verify with Hard Realism Gates

Every rollout must finish in one clean forward pass with zero silent filtering before scoring. It must pass nine hard gates:

- **Physical quality:** Task success, zero backtracks, all task physical checks, and full physics quality audit (no unsafe forces, penetration, or collisions).
- **Human-like motion:** Smooth jerk limits (no robotic wiggle), efficient single arcs (no wandering loops), bounded duration, exact fixed home pose, and keeping the object and active hand cleanly inside the camera view.

:::diagram assets/diverse/round_insert_fan.png Example branching map on Round Peg-in-Hole: gold shows the original expert spine; cyan, magenta, and green show three farthest-apart trajectories fanning out cleanly from the shared home pose.
:::

While this pipeline broadens clean motions and grasps across the task, every kept run still succeeds without mistakes. Next, our [Recovery Pipeline](recovery/overview.html) reuses the same physics phase slicing and signed directional calibration to generate off-manifold contact error corrections.
