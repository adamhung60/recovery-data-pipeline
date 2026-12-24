---
title: Diverse Demo Pipeline: Method
eyebrow: Diverse Demo Pipeline
subtitle: Four physics-driven steps that discover a task's structure, calibrate safe variation limits, execute smooth branches in a virtual frame, and verify realism.
---

## 1. Read the Task from Physics Alone

Before varying a layout, we take an exact snapshot of the simulator and expert, run the original expert once silently, and restore back to step zero.

Using only contact forces and object motion—never phase names—we automatically slice the episode into an alternating chain of segments:

- **Initial free reach** from the fixed robot home pose to first contact.
- **Contact epochs** where the robot grasps, slides, threads, or inserts the object (multi-stroke tasks like Hex Nut Threading split into two contact epochs automatically).
- **Interior free segments** such as carrying a lifted part in mid-air or moving empty-handed between strokes.
- **Final retreat tail** after contact ends and the object settles.

Checking whether the object lifts off the table automatically distinguishes sliding tasks from pick-and-place tasks, while contact wrenches locate the physical grasp pivot and scene bounds set safe camera margins.

## 2. Auto-Calibrate Safe Ranges

Obstacles are rarely symmetric—for example, arching upward over a steel bolt is safe while dipping downward hits it.

- **Separate plus and minus ladders:** On every discovered segment, the calibrator tests positive and negative directions independently across grasp yaw, height, side and forward offsets, tilt, jaw width or fingertip spread, approach cone angle, free-space side bows and height arches, and overall speed. Climbing stops as soon as any test fails a physical or naturalness check.
- **Joint tightening:** Next, all variations are turned on together in quick multi-axis test rounds. Whenever a combined run fails, the tighter contact and arc limits shrink slightly until every combined test passes cleanly.

## 3. Sample and Execute in a Virtual Frame

When generating multiple runs on the same layout, stratified sampling spreads branches evenly instead of letting them clump together. Each branch varies four natural ingredients from the same fixed home pose:

- **Curved free-space paths:** Smooth splines bend the initial reach into an oblique approach cone, and one jerk-bounded smooth filter curves carry, reset, and retreat paths while staying inside camera bounds.
- **Object-frame grasp and posture shifts:** Varied wrist yaw around symmetric parts, small grasp position and tilt shifts, varied pre-grasp jaw width or fingertip spread, and natural elbow swivel on the 7-DoF arm.
- **Decoupled timing:** Faster or slower speed, with wrist rotation and gripper opening allowed to finish earlier or later than arm translation.
- **Virtual-frame execution:** During contact, we pass the **inverse** grasp offset into the original expert and apply the **forward** offset back onto its command. The original expert thinks it is doing its normal task while the arm executes the diverse grasp and curve unchanged. Setting diversity amplitude to zero reproduces the original expert bit-for-bit.

## 4. Verify with Hard Realism Gates

Every rollout must finish in one clean forward pass with zero silent filtering before scoring. It must pass nine hard gates:

- **Physical quality:** Task success, zero backtracks, all task physical checks, and full physics quality audit (no unsafe forces, penetration, or collisions).
- **Human-like motion:** Smooth jerk limits (no robotic wiggle), efficient single arcs (no wandering loops), bounded duration, exact fixed home pose, and keeping the object and active hand cleanly inside the camera view.

:::diagram assets/diverse/round_insert_fan.png Example branching map on Round Peg-in-Hole: gold shows the original expert spine; cyan, magenta, and green show three farthest-apart trajectories fanning out cleanly from the shared home pose.
:::
