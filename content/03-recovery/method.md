---
title: Recovery Pipeline: 4-Step Method
eyebrow: Recovery Pipeline
# subtitle: Four physics-driven steps that focus recovery practice directly on contact moments—with zero task rules and no baseline policy required.
---

## 1. Slice by Contact Physics

Manipulation tasks often involve free-space motions like moving towards or carrying an object, which are not contact-rich or failure-dense. We focus our recovery data generation pipeline on the contact-rich portions of tasks.

- **Skip free reach and mid-air carry.** At every step, simulator physics checks robot–object contact force, object–environment contact, and lift height above the table to classify the motion as **free motion** (no robot–object contact), **mid-air carry** (grasped and lifted clear of the table and fixtures), or **contact** (robot and object interacting against a surface or fixture). Free reach and mid-air carry are skipped.
- **Slice contact spans into ordered phases.** Stopping just before the object settles (excluding post-settle release), we bridge brief contact flicker, split long continuous contact spans evenly, and prepend a short **0.5 s pre-contact phase** before each contact span so wide approach limits stay separate from tight in-contact limits.

:::diagram assets/figures/step1_contact_chunks.png Pure-physics contact phases discovered automatically with zero task labels. Free motion and mid-air carry are skipped, each contact span gets a 0.5 s pre-contact approach phase, and long contacts split evenly.
:::

## 2. Measure Safe Push Sizes and Focus on Tricky Phases

A probe automatically sets both **where** and **how hard** to perturb:

- **Calibrate perturbation magnitudes per phase and per axis.** Safe push sizes vary sharply across a task: a 20 mm nudge is harmless during approach, whereas the same push inside a tight hole or on threads breaks physics or leaves the expert unable to recover. Inside every pre-contact and contact phase, we perturb nominal trajectories from small to large **one axis at a time** across all 7 directions (X, Y, Z, roll, pitch, yaw, and gripper), stopping each axis as soon as clean recovery drops below 80% or **jamming**[\*](#fn-jamming) exceeds 20%. Any axis that produces no meaningful recoverable displacement or retries turns off automatically (for example, spinning a round peg or pushing sideways on a seated nut).
- **How perturbations work on grippers and dexterous hands.** All perturbations are applied **before inverse kinematics** in this same 7-D command space—never directly to raw finger joints. On a parallel-jaw gripper, the gripper axis simply opens or closes the jaw width. On a dexterous hand, position and rotation move the **palm** as a unit in world coordinates, while the gripper axis perturbs the **fingertip end-effector targets in the palm frame** radially outward or inward from the center of the active fingertips—widening or tightening the pinch as one coupled aperture—and fingertip IK converts those shifted fingertip positions into finger joint commands.
- **Weight tricky phases directly from the ladder.** Phases where ladder pushes triggered more backtracks or failures automatically receive extra sampling weight on top of a uniform base across all enabled phases.

:::diagram assets/figures/step2_contact_weights.png Real phase weights discovered without a baseline policy: an even base covers every contact phase while extra weight automatically concentrates on harder phases like insertion and nut pickup.
:::

## 3. Push the Arm Off Course

If the live expert stays in charge while we perturb, it fights back immediately and overrides the mistake. We get around this as follows:

- **Sample phase and perturbation.** We sample a phase, then independently draw a 3D translation direction, an optional 3D rotation, and an optional gripper offset within that phase's calibrated per-axis limits. Because each axis cap was calibrated alone, keeping rotation and grip optional and limiting simultaneous tilts prevents stacked perturbations from compounding into unrecoverable states while still covering realistic combined 3D errors.
- **Open-loop perturbation.** We pick a target handoff frame inside the chosen phase and start the ramp 0.25 to 0.75 seconds earlier—allowed to begin in preceding free motion or pre-contact, just not back inside an earlier completed contact span so we do not disrupt a prior interaction. Restoring the exact clean snapshot at that start frame, we replay **forward in time**, smoothly easing the offset from 0% to 100% before inverse kinematics. During this ramp, the live expert watches real frames to keep its internal state updated while its corrective commands are ignored.
- **Handoff.** At the target handoff frame, we drop the artificial offset immediately (with no pull-back) and return full control to the reactive expert. While the ramp runs, live force, penetration, and collision guards stop the push early and hand control back right away if contact gets unsafe. If a guard ends the ramp early *before* the robot reaches the planned phase, we discard the trial so every kept clip tests the planned phase under its calibrated limits.

:::diagram assets/figures/step3_ramp.png The artificial push eases smoothly forward over 0.25 to 0.75 seconds, then stops abruptly at peak error so the reactive expert must recover on its own.
:::

## 4. Filter and Trim

- **Filter bad clips:** Drop failures, physics glitches, stalls, and **jamming**[\*](#fn-jamming). Because jamming requires zero post-handoff backtracking, we keep **genuine high-force contact escapes**—cases where a part catches or wedges against a surface and spikes force, but the expert detects the block, backtracks to free it, and finishes cleanly.
- **Keep only the recovery:** Remove the state-action pairs that include perturbed actions, and also discard the rest of the trajectory after the expert recovers. We detect recovery by comparing every step after handoff (and after any backtracking ends) against the undisturbed clean twin, marking recovery complete once both robot hand and object stay closely aligned with the clean twin for several consecutive steps (or once the object settles in its goal), and keeping one short **action chunk** afterward for smooth follow-through.

:::footnote fn-jamming
\* **Jamming:** sustained high force against a locked object with almost no movement and zero post-handoff backtracking.
:::
