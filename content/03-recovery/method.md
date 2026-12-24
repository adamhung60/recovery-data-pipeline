---
title: Recovery Pipeline: Method
eyebrow: Recovery Pipeline
subtitle: Four physics-driven steps that focus recovery practice directly on contact phases—with zero task rules and no baseline policy required.
---

## 1. Slice by Contact Physics

Manipulation tasks often involve free-space motions like reaching toward or carrying an object, which are not contact-rich or failure-dense. We slice each nominal trajectory into **phases** purely from live simulator physics—zero task labels required—so recovery data concentrates on contact-rich interactions:

- **Classify every step from contact forces and lift height.** Checking robot–object contact force alongside whether the object is touching the environment or lifted above the table automatically labels every step as **free motion** (no robot–object contact), **mid-air carry** (grasped and lifted clear of the table/fixtures), or **contact** (robot and object interacting against a surface or fixture).
- **Build ordered pre-contact and contact phases.** We skip standalone free motion and mid-air carry, stop just before the object settles (excluding post-settle release), and slice the remaining contact spans into ordered phases: a short **0.5 s pre-contact phase** right before each contact span (so wide approach limits stay separate from tight in-contact limits) followed by the **contact span** itself (bridging brief contact flicker, and subdividing long continuous contacts evenly).

:::diagram assets/figures/step1_contact_chunks.png Pure-physics contact phases discovered automatically with zero task labels. Free motion and mid-air carry are skipped, each contact span gets a 0.5 s pre-contact approach phase, and long contacts split evenly.
:::

## 2. Calibrate Safe Push Sizes and Phase Weights

Safe perturbation sizes vary sharply across a task: a 20 mm offset is harmless during approach, whereas the same push inside a tight hole or on threads breaks physics or leaves the expert unable to recover. A single simulator probe automatically calibrates both **how hard** and **where** to perturb—without needing a baseline policy:

- **Calibrate each axis separately per phase.** Inside every pre-contact and contact phase, we perturb nominal trajectories along a 4-step magnitude ladder **one axis at a time** across all 7 robot directions (X, Y, Z, roll, pitch, yaw, and gripper). Climbing stops for that axis as soon as clean recovery drops below 80% or **jamming**[\*](#fn-jamming) exceeds 20%. Any axis that neither produces meaningful recoverable displacement nor triggers retries turns off automatically (for example, spinning a round peg or pushing sideways on a seated nut). All perturbations act **before inverse kinematics** in this 7-D command space rather than directly on finger joints: on a parallel-jaw gripper, the gripper axis opens or closes jaw width; on a dexterous hand, position and rotation move the **palm** in world coordinates while the gripper axis scales **fingertip end-effector targets** radially outward or inward in the palm frame before fingertip IK computes finger joint commands.
- **Weight tricky phases directly from the probe.** Phases where ladder perturbations triggered more retries or failures receive higher sampling weight on top of an even base across all enabled phases. When a task has near-zero probing failures (such as Push-to-Zone), the weights shrink smoothly back toward uniform so noise does not skew the budget.

:::diagram assets/figures/step2_contact_weights.png Real phase weights discovered without a baseline policy: an even base covers every contact phase while extra weight automatically concentrates on harder phases like insertion and nut pickup.
:::

## 3. Perturb the Trajectory

If the live expert stayed in control during a nudge, it would immediately push back and cancel the mistake. Instead, we inject one short, smooth **open-loop** perturbation forward into the target phase:

- **Sample translation, rotation, and gripper as separate physical groups.** Rather than perturbing one scalar axis at a time, we draw a 3D translation direction, an optional 3D rotation direction, and an optional gripper offset independently within the phase's calibrated per-axis limits. Because those limits were calibrated one axis at a time, stacking full translation, full rotation, and full grip on every trial would often compound into unrecoverable states; keeping rotation and grip optional and capping simultaneous tilts keeps combined 3D errors (such as arriving off-center and slightly tilted) realistic and recoverable.
- **Ramp smoothly forward into the target phase.** We pick a target handoff frame inside the chosen phase and start the ramp 0.25 to 0.75 seconds earlier—allowed to begin in the preceding free-space or pre-contact motion, just not back inside an earlier completed contact span so we do not disrupt an earlier interaction. Restoring the exact clean snapshot at that start frame, we replay **forward in time**, smoothly easing the offset from 0% to 100% before inverse kinematics. During this ramp, the expert watches live frames to keep its internal state updated, while its corrective commands are ignored.
- **Hand off cleanly with live safety guards.** At the target handoff frame, we drop the artificial offset immediately (with no pull-back) and return full control to the reactive expert. While the ramp runs, live force, penetration, and collision guards stop the push early and hand control back right away if contact gets unsafe. If a guard ends the ramp early *before* the robot even reaches the planned phase, we discard that trial so every kept clip actually tests the planned phase under its calibrated limits.

:::diagram assets/figures/step3_ramp.png The artificial push eases smoothly forward over 0.25 to 0.75 seconds, then stops abruptly at peak error so the reactive expert must recover on its own.
:::

## 4. Filter and Trim

- **Filter bad clips while keeping genuine contact escapes:** We drop failed runs, physics glitches, stalls, and **jamming**[\*](#fn-jamming). Because jamming requires zero post-handoff backtracking, we keep **genuine high-force contact escapes**—cases where a part catches or wedges against a surface and spikes force, but the expert detects the block, backtracks to free it, and finishes cleanly.
- **Keep only the recovery window:** We hide the artificial push completely by starting training windows at handoff. To detect when recovery finishes, we compare the rollout against its undisturbed clean twin at every step after handoff (and after any backtracking ends) and mark recovery complete once both robot hand and object stay closely aligned with the clean twin for several consecutive steps (or once the object settles in its goal), keeping one short **action chunk** afterward for smooth follow-through.

:::footnote fn-jamming
\* **Jamming:** sustained high force against a locked object with almost no movement and zero post-handoff backtracking.
:::
