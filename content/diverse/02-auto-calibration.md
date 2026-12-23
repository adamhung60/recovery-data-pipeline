---
title: 2. Auto-Calibrating Safe Ranges
eyebrow: Diverse Demo Pipeline · Step 2 of 4
subtitle: Climb separate plus and minus ladders on every discovered segment so asymmetric obstacles are capped automatically, then tighten jointly across combined moves.
---

## Bottom Line

How far can a robot bow sideways, lift higher, twist its wrist, or speed up without dropping the part or clipping an obstacle? Step 2 finds those safe bounds automatically by climbing simple test ladders in the simulator.

## Separate Plus and Minus Ladders

Obstacles are rarely symmetric. During Hex Nut Threading, arching upward over the steel stud is completely safe, while dipping downward hits the bolt right away.

For every segment discovered in Step 1, the calibrator tests **positive and negative directions separately**, climbing from small to large values and stopping as soon as a single rollout fails any physical or naturalness check:

- **Grasp and contact pose:** Wrist yaw around the object, grasp height, side and forward offsets, pitch, and roll.
- **Gripper opening:** Slightly tighter or wider pre-grasp jaw width on parallel jaws, or wider fingertip spread and finger height/angle offsets on the four-finger LEAP hand.
- **Approach cone and initial arc:** Tilted oblique entry cone into contact, sideways bow, and upward or downward arch from the fixed home pose.
- **Interior and retreat arcs:** Independent sideways bow and height arch for every carry segment, empty re-grasp gap, and final retreat.
- **Speed and rhythm:** Faster and slower overall tempo bounds.

## Joint Multi-Axis Tightening

Individual variations that pass on their own can occasionally collide or drop an object when combined all at once.

After the single-axis ladders finish, the calibrator runs up to five quick joint-sampling rounds with all variations turned on together. Whenever any combined rollout fails, it gently shrinks the tighter contact and arc limits by a small factor until every combined test passes cleanly, then applies a final safety margin.

## Calibrated Ranges Found Automatically

The table below shows real working ranges discovered automatically by the exact same calibrator across our four benchmark tasks:

| Task | Detected Contact Epochs | Interior Free Segments | Calibrated Grasp Yaw Range | Approach Cone | Initial Side Bow | Tempo Range |
| --- | --- | --- | --- | --- | --- | --- |
| **Round Peg-in-Hole** | 1 | 1 (carry) | -72° to +12° | 21.5° | ±10.6 cm | 0.65× to 1.44× |
| **Planar Push-to-Zone** | 1 | 0 (sliding) | -12° to +12° | 21.5° | ±10.6 cm | 0.65× to 1.44× |
| **Hex Nut Threading** | 2 | 2 (carry + reset gap) | -12° to +12° | 19.4° | ±10.6 cm | 0.65× to 1.44× |
| **LEAP Dexterous Hand** | 1 | 1 (carry) | -72° to +72° | 21.5° | ±10.6 cm | 0.65× to 1.44× |
