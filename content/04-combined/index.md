---
title: Combining Diverse Demos + Recovery
eyebrow: Combining Both Pipelines
subtitle: Running recovery directly on top of diverse demonstrations so the robot fixes mistakes onto its active diverse grasp instead of snapping back to the stiff original path.
---

## Why Naive Combination Breaks

Our [Diverse Demo Pipeline](diverse/overview.html) broadens clean, on-manifold motions and grasps, while our [Recovery Pipeline](recovery/overview.html) adds off-manifold contact error corrections. Putting them together gives the pretrained model both behavioral variety and mistake recovery across the full diverse motion distribution—not just around one stiff path.

However, if you inject a recovery push onto a diverse demonstration and hand control back naively, the expert tries to snap the arm straight back to the stiff original path. While holding an object at a rotated grasp or carrying it along a wide arc, snapping back twists the part, drops it, or creates unnatural jumps.

## Three Simple Rules That Make Composition Clean

Because both pipelines share the same physics-based contact-phase slicing and reactive expert interface, we run our contact-phase recovery pipeline directly on top of diverse rollouts using three rules:

1. **Use the diverse demo as the clean twin.** Snapshot the full simulator, adapter, 7-DoF elbow solver, arc smoother, and expert before every step of the diverse rollout. Every contact phase, push, guard, and re-convergence trim is measured against that **diverse clean twin**—never the stiff original path.
2. **Freeze extra bending during the push, keep the grasp offset locked.** While the open-loop push runs, pause the free-space arc filter so it does not wind up against the push, and keep the sampled grasp offset intact so the fingers never twist the held object. If a pre-contact push crosses from the diverse free-space approach directly into contact, handoff transitions cleanly into the contact controller rather than replanning a free-space arc.
3. **Repair back onto the active diverse branch at handoff.** When control returns, smoothly re-anchor any remaining approach spline from the live pose toward the sampled diverse grasp target, gently decay extra outward free-space bending without jumps, and apply the virtual frame (including equivariant fingertip and joint offsets on dexterous hands) so recovery steers right back onto the active diverse grasp. The grasp offset only relaxes smoothly in mid-air if the expert explicitly lets go to re-grasp.

## Verification Summary (4-Task Benchmark)

| Suite | Clean Recovery Rate | Stays on Diverse Branch (No Snapback) | Jamming | Long Stalls |
| --- | --- | --- | --- | --- |
| **Single-Scene (128 rollouts)** | **93.0%** (119 / 128) | **100%** (48 / 48) | 0.0% | 0 |
| **Full Domain Randomization (64 rollouts)** | **93.8%** (60 / 64) | **100%** (24 / 24) | 0.0% | 0 |

## Diverse + Recovery Video Examples

Each task shows the **full rollout** on the left beside the exact **recovery window included in the final dataset** on the right. Drag the colored timeline underneath either video to scrub through **Prefix** (blue), **Perturbation** (red), **Recovery** (green), and **Follow-up tail** (indigo).

### Round Peg-in-Hole

After a 17.1 mm push during approach and grasp, the arm lifts, recovers, and rejoins its active diverse branch within **0.8 mm** (versus 27.1 mm away from the stiff original path). Steps 43–63 enter the dataset.

:::video-pair assets/data/combined_round_insert.json assets/data/combined_round_insert_trimmed.json Round Peg-in-Hole Diverse + Recovery: full rollout on the left beside the kept recovery window (steps 43–63) on the right.
:::

### Planar Push-to-Zone

After a 13.1 mm off-course push, the arm corrects smoothly onto its curved diverse path within **3.2 mm** instead of jumping 35.0 mm back to the original path. Steps 43–73 enter the dataset.

:::video-pair assets/data/combined_push_zone.json assets/data/combined_push_zone_trimmed.json Planar Push-to-Zone Diverse + Recovery: full rollout on the left beside the kept recovery window (steps 43–73) on the right.
:::

### Hex Nut Threading

Even after a 13.5 mm push and a full retry during nut alignment, the arm preserves its diverse grasp offset and rejoins its diverse twin within **0.6 mm** (versus 7.0 mm from original). Steps 74–96 enter the dataset.

:::video-pair assets/data/combined_nut_on_bolt.json assets/data/combined_nut_on_bolt_trimmed.json Hex Nut Threading Diverse + Recovery: full rollout on the left beside the kept recovery window (steps 74–96) on the right.
:::

### LEAP Dexterous Peg-in-Hole

After a 15.6 mm palm push on the 23-DoF hand, the controller preserves its rotated three-finger tripod grasp and rejoins its diverse branch within **3.8 mm** (versus 30.9 mm from original). Steps 20–55 enter the dataset.

:::video-pair assets/data/combined_leap_peg_in_hole.json assets/data/combined_leap_peg_in_hole_trimmed.json LEAP Dexterous Peg-in-Hole Diverse + Recovery: full rollout on the left beside the kept recovery window (steps 20–55) on the right.
:::
