---
title: Recovery Pipeline: 4-Step Method
eyebrow: Recovery Pipeline
# subtitle: Four physics-driven steps that focus recovery practice directly on contact moments—with zero task rules and no baseline policy required.
---

## 1. Slice by Contact Physics

Manipulation tasks often involve free-space motions like moving towards or carrying an object, which are not contact-rich or failure-dense. We focus our recovery data generation pipeline on the contact-rich portions of tasks.

- **Skip free reach and mid-air carry.** At every step, simulator physics checks robot–object contact force, object–environment contact, and lift height above the table to classify the motion as **free motion** (no robot–object contact), **mid-air carry** (grasped and lifted clear of the table and fixtures), or **contact** (robot and object interacting against a surface or fixture). Free reach and mid-air carry are skipped.
- **Slice contact spans into ordered phases.** Given these per-step classifications, we aggregate into contact phases, and also prepend short **0.5 s pre-contact phases**. /fix here add one short sentence explaining why precontact is useful/interesting to include.

:::diagram assets/figures/step1_contact_chunks.png Pure-physics contact phases discovered automatically with zero task labels. Free motion and mid-air carry are skipped, each contact span gets a 0.5 s pre-contact approach phase, and long contacts split evenly.
:::

## 2. Calibrate perturbation magnitudes and phase distribution

A probe automatically sets both **where** and **how hard** to perturb:

- **Calibrate perturbation magnitudes per phase and per axis.** Different phases of different tasks can handle different magnitudes or perturbations, so we must calibrate this. For every pre-contact and contact phase, we add increasing perturbations to nominal end-effector pose trajectories **one axis at a time** across all 7 directions (X, Y, Z, roll, pitch, yaw, and gripper), stopping each axis as soon as clean recovery drops below 80% or **jamming**[\*](#fn-jamming) exceeds 20%. We also impose some hardcoded magnitude cielings. We disable any axis that produces no meaningful recoverable displacement (for example, spinning a round peg or pushing sideways on a seated nut).
- **Extending to dexterous hands.** For dexterous hands, position and rotation apply to the **palm**, while the gripper axis perturbs the **fingertip end-effector targets in the palm frame**. **update this with per-finger version.**
 <!-- radially outward or inward from the center of the active fingertips—widening or tightening the pinch as one coupled aperture—and fingertip IK converts those shifted fingertip positions into finger joint commands. -->
- **Upweight tricky phases.** Phases where ladder pushes triggered more backtracks or failures automatically receive extra sampling weight on top of a uniform base across all enabled phases.

:::diagram assets/figures/step2_contact_weights.png Real phase weights discovered without a baseline policy: an even base covers every contact phase while extra weight automatically concentrates on harder phases like insertion and nut pickup.
:::

## 3. Push the Arm Off Course

If the expert controller stays active while we perturb, it fights back and overrides the mistake. We get around this as follows:

- **Sample phase and perturbation.** We sample a phase, then independently draw a 3D translation direction, an optional 3D rotation, and an optional gripper offset within that phase's calibrated per-axis limits. 
- **Open-loop perturbation.** We pick a target handoff frame inside the chosen phase and start the ramp 0.25 to 0.75 seconds earlier. We replay the expert actions from that start frame, and smoothly ease the perturbation from 0% to 100%. 
<!-- During this ramp, the live expert watches real frames to keep its internal state updated while its corrective commands are ignored. -->
- **Handoff.** At the target handoff frame, we immediately return full control to the reactive expert. Force, penetration, and collision guards stop the push early and hand control back right away if contact gets unsafe.

:::diagram assets/figures/step3_ramp.png The artificial push eases smoothly forward over 0.25 to 0.75 seconds, then stops abruptly at peak error so the reactive expert must recover on its own.
:::

## 4. Filter and Trim

- **Filter bad clips:** Drop failures, physics glitches, stalls, and **jamming**[\*](#fn-jamming). Although we filter jams, we keep **genuine high-force contact escapes**—cases where a part catches or wedges against a surface and spikes force, but the expert can detect the block, backtrack to free it, and recover cleanly.
- **Keep only the recovery:** Remove the state-action pairs that include perturbed actions, and also discard the rest of the trajectory after the expert recovers. We detect recovery by comparing every step after handoff against the undisturbed clean twin, marking recovery complete once both robot hand and object stay closely aligned with the clean twin for several consecutive steps. We also keep one short **action chunk** afterward for smooth follow-through.

:::footnote fn-jamming
\* **Jamming:** sustained high force against a locked object with minimal movement and zero post-handoff backtracking.
:::
