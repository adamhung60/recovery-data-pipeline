---
title: Recovery Pipeline: Method
eyebrow: Recovery Pipeline
# subtitle: Four physics-driven steps that focus recovery practice directly on contact moments—with zero task rules and no baseline policy required.
---

## 1. Slice by Contact Physics

Manipulation tasks often involve free-space motions like moving towards or carrying an object, which are not contact-rich or failure-dense. We reuse the exact same per-step physics classifier from the [Diverse Demo Pipeline](diverse/method.html#1-slice-by-contact-physics) (**free motion** vs. **active contact**) and keep only the contact-rich portions:

- **Skip free motion.** Empty-hand movement and rigid mid-air carry are excluded so recovery focuses on active contact interactions.
- **Slice contact spans into ordered phases.** We aggregate the remaining active contact steps into ordered contact phases (splitting long continuous spans evenly) and prepend short **0.5 s pre-contact phases**. Pre-contact phases capture approach mistakes right before contact starts—such as arriving off-center, tilted, or with the wrong grip opening.

:::diagram assets/figures/step1_contact_chunks.png Pure-physics contact phases discovered automatically with zero task labels. Free motion (including rigid carry) is skipped, each active contact span gets a 0.5 s pre-contact approach phase, and long contacts split evenly.
:::

## 2. Calibrate Perturbation Magnitudes

Like the [Diverse Demo Pipeline](diverse/method.html#2-calibrate-safe-variation-ranges), we probe nominal trajectories one axis and one direction (`+` or `-`) at a time per phase to find safe limits. The difference is the goal: instead of staying error-free, we want the largest mistakes the reactive expert can still recover from.

- **Recovery-specific axes and stop rules:** Only on pre-contact and active contact phases, we run a coarse-to-fine binary search on 7-D end-effector pose perturbations (X, Y, Z, roll, pitch, yaw, and gripper) up to workspace ceilings (50 mm translation, 30° rotation, 20 mm grip). Backtracking is allowed here; search stops when clean recovery drops below 80% or **jamming**[\*](#fn-jamming) exceeds 20%, and we disable any direction that produces no meaningful recoverable displacement (for example, spinning a round peg or pushing sideways on a seated nut). Unlike diverse calibration, we skip joint tightening because sampling normalizes multi-axis pushes to unit length.
- **Extending to dexterous hands.** For dexterous hands, position and rotation apply to the **palm**, while active fingers are detected automatically from the expert's fingertip commands (leaving idle fingers untouched). Alongside the 6 palm axes and shared symmetric grip opening, each active finger gets its own local 3D palm-frame basis—**radial** (open or pinch), **axial** (slide up or down along the object), and **tangential** (sideways around the object)—calibrated independently.
- **Uniform coverage across enabled phases.** Every enabled pre-contact and contact phase receives equal sampling weight, keeping coverage balanced across all contact moments without extra weighting heuristics (weighting can help but is difficult to keep simple and task-general).

## 3. Sampling Perturbations

- **Sample phase and perturbation.** First, we pick an enabled phase uniformly at random. Next, we sample a random direction across all enabled axes and normalize it to a unit vector. 
The normalization helps keep joint perturbations small enough to avoid re-calibrating.
We rescale that vector to a random length between 35% and 100%—the 35% floor prevents uselessly small perturbations—and multiply each axis by its calibrated `+` or `-` limit. 
Dexterous hands do the same, just with some additional per-finger axes.

## 4. Executing Perturbations

- **Open-loop perturbation.** We pick a target handoff frame inside the chosen phase and start the ramp 0.25 to 0.75 seconds earlier. We replay the pre-recorded expert actions open-loop from that start frame, and smoothly ease the perturbation from 0% to 100%. If we didn't pre-record and play open-loop actions, the expert controller would fight back and override the mistake.
<!-- During this ramp, the live expert watches real frames to keep its internal state updated while its corrective commands are ignored. -->
- **Handoff.** At the target handoff frame, we immediately return full control to the reactive expert. Force, penetration, and collision guards stop the push early and hand control back right away if contact gets unsafe.

:::diagram assets/figures/step3_ramp.png The artificial push eases smoothly forward over 0.25 to 0.75 seconds, then stops abruptly at peak error so the reactive expert must recover on its own.
:::

## 5. Filter and Trim

- **Filter bad clips:** Drop failures, physics glitches, stalls, and **jamming**[\*](#fn-jamming). Although we filter jams, we keep **genuine high-force contact escapes**—cases where a part catches or wedges against a surface and spikes force, but the expert can detect the block, backtrack to free it, and recover cleanly.
- **Keep only the recovery:** Remove the state-action pairs that include perturbed actions, and also discard the rest of the trajectory after the expert recovers. We detect recovery by comparing every step after handoff against the undisturbed clean twin, marking recovery complete once both robot hand and object stay closely aligned with the clean twin for several consecutive steps. We also keep one short action chunk afterward for smooth follow-through.

Next: see how we [combine Diverse Demos + Recovery](combined/index.html) so the robot recovers onto its active diverse trajectory and grasp rather than snapping back to one rigid nominal path.

:::footnote fn-jamming
\* **Jamming:** sustained high force against a locked object with minimal movement and zero post-handoff backtracking.
:::
