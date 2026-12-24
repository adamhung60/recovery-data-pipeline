---
title: Recovery Pipeline: 4-Step Method
eyebrow: Recovery Pipeline
# subtitle: Four physics-driven steps that focus recovery practice directly on contact moments—with zero task rules and no baseline policy required.
---

## 1. Slice by Contact Physics

Manipulation tasks often involve free-space motions like moving towards or carrying an object, which are not contact-rich or failure-dense. We focus our recovery data generation pipeline on the contact-rich portions of tasks.

- **Skip free reach and mid-air carry.** 
- **Keep a 0.5 s pre-contact buffer as its own chunk.** Right before each contact epoch begins, we carve out a short entry buffer and probe it separately so wide approach and rim-entry limits never collide with tight in-contact limits.
- **Split long contacts evenly.** Any contact epoch longer than ~2 seconds (such as a long push or nut-threading stroke) splits automatically into equal sub-chunks, stopping just before the object settles so post-settle release is excluded.

:::diagram assets/figures/step1_contact_chunks.png Pure-physics contact chunks discovered automatically with zero phase labels. Free reach and mid-air carry are skipped, each contact gets its own 0.5 s pre-contact entry chunk, and long contacts split evenly.
:::

## 2. Measure Safe Push Sizes and Focus on Tricky Chunks

A probe automatically sets both **where** and **how hard** to perturb:

- **Calibrate perturbation magnitudes per-task.** Starting with nominal trajectories, we perturb the robot end-effector in all directions (X, Y, Z, roll, pitch, yaw, and gripper) from small to large inside every pre-contact and contact chunk. Climbing stops as soon as clean recovery drops below 80% or jamming exceeds 20%.
- **Dead and locked directions turn off automatically.** A direction stays enabled only if it produces real recoverable displacement or triggers genuine backtracking—so spinning a round peg or pushing sideways on a seated nut switches off on its own.
- **How perturbations work on grippers and dexterous hands.** All perturbations are applied **before inverse kinematics** in this same 7-D command space—never directly to raw finger joints. On a parallel-jaw gripper, the gripper axis simply opens or closes the jaw width. On a dexterous hand, position and rotation move the **palm** as a unit in world coordinates, while the gripper axis perturbs the **fingertip end-effector targets in the palm frame** radially outward or inward from the center of the active fingertips—widening or tightening the pinch as one coupled aperture—and fingertip IK converts those shifted fingertip positions into finger joint commands.
- **Weight tricky chunks directly from the ladder.** Chunks where ladder pushes triggered more backtracks or failures automatically receive extra sampling weight on top of a uniform base across all enabled chunks.

:::diagram assets/figures/step2_contact_weights.png Real chunk weights discovered without a baseline policy: an even base covers every contact chunk while extra weight automatically concentrates on harder moments like insertion and nut pickup.
:::

## 3. Push the Arm Off Course

If the live expert stays in charge while we perturb, it fights back immediately and overrides the mistake. We get around this as follows:

- **Sample chunk and perturbation.** We sample a chunk, then independently sample perturbations for the active components of 3D translation, rotation, and gripper for that chunk.
- **Open-loop perturbation.** Pick the target handoff frame inside the chosen contact chunk, step backward 0.25 to 0.75 seconds (never crossing back into an earlier contact epoch), restore the exact clean snapshot, and ease smoothly into peak error before inverse kinematics. The live expert watches real frames to keep its memory current while its corrections are ignored.
- **Handoff.** Once we reach the full perturbed state, immediately hand full control back to the expert. Live force, penetration, and collision guards filter unsafe behaviors, and any early cutoff that lands outside the planned chunk is rejected so every kept clip matches its calibrated limits.

:::diagram assets/figures/step3_ramp.png The artificial push eases in smoothly over 0.25 to 0.75 seconds, then stops abruptly at peak error so the expert must recover on its own.
:::

## 4. Filter and Trim

- **Filter bad clips:** Drop failures, physics glitches, stalls, and jamming, while keeping genuine rim-jam recoveries.
- **Keep only the recovery:** Remove the state-action pairs that include perturbed actions, and also discard the rest of the trajectory after the expert recovers.
