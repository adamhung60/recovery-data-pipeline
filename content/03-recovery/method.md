---
title: Recovery Pipeline: 4-Step Method
eyebrow: Recovery Pipeline
# subtitle: Four physics-driven steps that focus recovery practice directly on contact moments—with zero task rules and no baseline policy required.
---

## 1. Slice by Contact Physics

Manipulation tasks often involve free-space motions like moving towards or carrying an object, which are not contact-rich or failure-dense. Using the same simulator-physics contact classifier as our [Diverse Demo Pipeline](diverse/method.html), we focus recovery data generation directly on the contact-rich portions of tasks.

- **Skip free reach and mid-air carry.** At every step, simulator physics checks robot–object contact force, object–environment contact, lift height above the table, and relative in-hand motion to classify the step as **free motion** (no robot–object contact), **mid-air carry** (grasped and lifted clear of the table and fixtures with no active in-hand motion), or **contact** (robot and object interacting against a surface, fixture, or actively moving relative to the palm during in-hand manipulation). Free reach and mid-air carry are skipped.
- **Slice contact spans into ordered phases.** Given these per-step classifications, we aggregate into contact phases (splitting long continuous spans evenly) and also prepend short **0.5 s pre-contact phases**. Pre-contact phases capture approach mistakes right before contact starts—such as arriving off-center, tilted, or with the wrong grip opening—while keeping wide approach ranges separate from tight in-contact limits.

:::diagram assets/figures/step1_contact_chunks.png Pure-physics contact phases discovered automatically with zero task labels. Free motion and mid-air carry are skipped, each contact span gets a 0.5 s pre-contact approach phase, and long contacts split evenly.
:::

## 2. Calibrate Perturbation Magnitudes

A probe automatically sets **how hard** to perturb each direction before data collection:

- **Calibrate perturbation magnitudes independently per phase and per signed direction.** Different phases and directions of a task can handle very different perturbation magnitudes, so we calibrate positive and negative directions separately—matching the directional calibration used in our [Diverse Demo Pipeline](diverse/method.html). For every pre-contact and contact phase, we run a coarse-to-fine binary search on nominal end-effector pose trajectories **one axis and one sign (`+` or `-`) at a time** across all 7 directions (X, Y, Z, roll, pitch, yaw, and gripper) up to hardcoded workspace ceilings (50 mm translation, 30° rotation, 20 mm grip). Search stops as soon as clean recovery drops below 80% or **jamming**[\*](#fn-jamming) exceeds 20%. We disable any direction that produces no meaningful recoverable displacement (for example, spinning a round peg or pushing sideways on a seated nut).
- **Extending to dexterous hands.** For dexterous hands, position and rotation apply to the **palm**, while active fingers are detected automatically from the expert's fingertip commands (leaving idle fingers untouched). Alongside the 6 palm axes and shared symmetric grip opening, each active finger gets its own local 3D palm-frame basis—**radial** (open or pinch), **axial** (slide up or down along the object), and **tangential** (sideways around the object)—calibrated independently with the same signed `+`/`-` caps before fingertip IK converts shifted fingertip targets into finger joint commands.
- **Uniform coverage across enabled phases.** Every enabled pre-contact and contact phase receives equal sampling weight, keeping coverage balanced across all contact moments without extra weighting heuristics.

## 3. Push the Arm Off Course

If the expert controller stays active while we perturb, it fights back and overrides the mistake. We get around this as follows:

- **Sample phase and perturbation.** We sample an enabled phase uniformly, then draw one random direction across all enabled axes simultaneously inside that phase's independently calibrated signed ellipsoid—scaling each axis by its `+` or `-` cap with a minimum radius floor and no ad hoc drop probabilities or tilt clamps. On dexterous hands with per-finger axes, we draw a balanced mix of finger-only, palm-only, and combined pushes scaled by axis count so multi-axis errors stay recoverable.
- **Open-loop perturbation.** We pick a target handoff frame inside the chosen phase and start the ramp 0.25 to 0.75 seconds earlier. We replay the expert actions from that start frame, and smoothly ease the perturbation from 0% to 100%.
<!-- During this ramp, the live expert watches real frames to keep its internal state updated while its corrective commands are ignored. -->
- **Handoff.** At the target handoff frame, we immediately return full control to the reactive expert. Force, penetration, and collision guards stop the push early and hand control back right away if contact gets unsafe.

:::diagram assets/figures/step3_ramp.png The artificial push eases smoothly forward over 0.25 to 0.75 seconds, then stops abruptly at peak error so the reactive expert must recover on its own.
:::

## 4. Filter and Trim

- **Filter bad clips:** Drop failures, physics glitches, stalls, and **jamming**[\*](#fn-jamming). Although we filter jams, we keep **genuine high-force contact escapes**—cases where a part catches or wedges against a surface and spikes force, but the expert can detect the block, backtrack to free it, and recover cleanly.
- **Keep only the recovery:** Remove the state-action pairs that include perturbed actions, and also discard the rest of the trajectory after the expert recovers. We detect recovery by comparing every step after handoff against the undisturbed clean twin, marking recovery complete once both robot hand and object stay closely aligned with the clean twin for several consecutive steps. We also keep one short **action chunk** afterward for smooth follow-through.

Next: see how we [combine Diverse Demos + Recovery](combined/index.html) so the robot recovers onto its active diverse trajectory and grasp rather than snapping back to one rigid nominal path.

:::footnote fn-jamming
\* **Jamming:** sustained high force against a locked object with minimal movement and zero post-handoff backtracking.
:::
