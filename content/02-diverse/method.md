---
title: Diverse Demo Pipeline: Method
eyebrow: Diverse Demo Pipeline
---

## 1. Slice by Contact Physics

We first run the expert once and classify every step as either:

- **Free motion:** no robot–object contact.
- **Mid-air carry:** grasped and lifted clear of the table and fixtures with no active in-hand motion.
- **Contact:** robot and object interacting against a surface or fixture, or actively moving relative to the palm during in-hand manipulation (such as in-hand reorientation).

We then aggregate these labels into a few phases. For example a pick and place task might start with free motion, then contact grasping phase, then mid-air carry, then contact to let go, then a final free motion retreat.

## 2. Calibrate Safe Variation Ranges

We then calibrate how much variation is safe for each phase of each task. 
- **Per-axis calibration:** We independently calibrate across many axes: grasp yaw, height, side and forward offsets, tilt, jaw width or auto-detected active fingertip spread and offsets, approach cone angle, free-space side bows and height arches, and overall speed. The true ranges are rarely symmetric, so we calibrate safe positive and negative offsets separately.
Climbing stops in each direction as soon as a test fails a physical or naturalness check.
- **Joint tightening:** Next, all variations are turned on together. Whenever a combined run fails, the tighter contact and arc limits shrink slightly until every combined test passes cleanly. /comment{what does "the tighter contact and arc limits" mean?}

## 3. Sample varied natural motions

- **Smooth motion variation:** We use smooth splines to bend the initial reach into an oblique approach cone, and one jerk-bounded smooth filter curves carry, reset, and retreat paths while staying inside camera bounds.
- **Contact variation:** For contact phases, we vary the posture of the approach, as well as the points at which contact is made.
- **Timing variation:** We vary the speeds of each phase.
- **Virtual-frame execution:** During contact phases, we pass the **inverse** grasp offset into the original expert and apply the **forward** offset back onto its command. The original expert thinks it is doing its normal task while the arm executes the diverse grasp and curve unchanged. /comment{this is confusing and strange. explain this more clearly in chat and then we should rewrite this.}

## 4. Verify with Hard Realism Gates

We require rollouts to pass the following checks:

- **Physical quality:** Task success, no backtracking, physics quality audit (no unsafe forces, penetration, or collisions).
- **Human-like motion:** Smooth jerk limits, no wandering loops, bounded duration, keep the object and active hand cleanly inside the camera view.

:::diagram assets/diverse/round_insert_fan.png Example diverse rollouts: gold shows the original expert; cyan, magenta, and green show three varied trajectories from the same start.
:::

While this pipeline broadens clean motions and grasps across the task, every kept run still succeeds without mistakes. Next, our [Recovery Pipeline](recovery/overview.html) reuses the same physics phase slicing and signed directional calibration to generate off-manifold contact error corrections.
