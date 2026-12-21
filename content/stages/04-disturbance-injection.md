---
title: 4. Sampling & Open-Loop Disturbance Injection
eyebrow: Stage 4 · Rollout Mechanics
subtitle: The pipeline gently pushes the robot's planned motion off course for a split second, then steps aside so the expert must recover.
---

## Sampling a Disturbance Plan

Before nudging the robot, we decide when to push, which directions to push, how hard, and for how long. Each scene first runs its **clean twin** (the same scene left undisturbed, which must succeed without backtracking) and then plans one disturbance window:

1. **When:** Sample a phase and slice from Stage 3's distribution $P(\phi, s)$ over the enabled phases visited by the clean twin.
2. **What:** When several control groups are enabled, usually disturb all of them together and occasionally just one—capturing both compound and isolated mistakes.
3. **How hard:** Draw an independent fraction of each group's effective cap $\Delta_{\text{eff}}$, biased downward so small and moderate mistakes occur more often than extremes.
4. **How long:** Pick an eligible onset step $k_{\text{start}}$ from the sampled slice. Larger requested offsets receive a longer disturbance horizon $H$.

## Snapshot, Fork, Restore, Freeze, Execute

If you push a smart robot off course while it is watching, it immediately fights back—creating jitter instead of a clean mistake. Instead, the pipeline pauses the simulator, looks ahead to record what the expert *planned* to do, rewinds to the pause point, and bends that frozen plan off course.

Because commands are frozen **before inverse kinematics (IK)**, live IK still adapts to the robot's real posture at every step.

:::diagram assets/diagrams/stage4-fork-sequence.svg A discarded clean fork freezes the expert's intended motion; the live rollout resumes from the snapshot with the disturbance applied.
:::

:::pseudocode Open-Loop Disturbance Injection
1. Run the live expert until the sampled onset k_start.
2. Snapshot simulator, controller, and expert state.
3. Fork undisturbed for up to H control steps, recording H' <= H clean pre-IK commands.
4. Restore the snapshot and discard the fork.
5. Bound each group's peak by its tightest cap across the frozen lookahead phases.
6. Execute the disturbed commands with live IK and safety guards; hand control back at k_end.
:::

## Smoothstep Ramp and Phase Boundaries

The push eases in smoothly rather than jerking the robot, then stops abruptly with **no ramp-back**. Nobody steers the robot back onto the path—the live expert must recover from wherever it ended up.

:::equation Smoothstep Displacement
\Delta_g(u) = \psi(u)\,\Delta_{g,\max}, \qquad \psi(u) = 3u^2 - 2u^3, \qquad u = j / H'
chips:
$u$ | progress $j/H'$ ($j = 1, \dots, H'$) through the frozen lookahead steps
$\Delta_{g,\max}$ | peak offset vector: sampled fraction × tightest $\Delta_{\text{eff}}$ along a random direction
:::

Because $u$ tracks progress across the frozen lookahead window $H'$, any early stop hands control back at partial strength.

:::diagram assets/diagrams/stage4-profiles.svg Left: smoothstep ramp with immediate handoff and no ramp-back (early stops end below peak). Right: downward-biased magnitude draw ($p = 1.3$) favoring moderate mistakes over extremes.
:::

Real contact can push the robot into a different phase than the clean fork experienced. When that happens, any group disallowed in the live phase clamps abruptly to zero while remaining groups continue. The override ends before the next control step if no selected group stays allowed, if the expert (queried in the background) signals a backtrack, or if an allowed group's current displacement exceeds the live phase cap.

## Hard Safety Stops and Soft Online Guards

Some problems ruin an episode outright; others simply mean "stop pushing now and let the expert try to save it."

- **Hard safety stops** abort the entire rollout on invalid physics, an object leaving the workspace, or severe penetration.
- **Soft online guards** end only the disturbance override—immediately handing control to the expert—on excessive contact force, moderate penetration, forbidden collisions, or grasp slip during a rigid-grasp phase.

A soft stop never rejects a rollout by itself; Stage 5 audits the full contact history afterward.

## Example: Round Peg-in-Hole

During `align_above_bore`, a 12-step disturbance runs over $[75, 87)$, pushing the peg off-axis onto the bore rim. Immediately at handoff, the expert lifts the peg clear, re-centers it above the hole, and finishes insertion.

:::video-sync assets/data/stage4_round_insert_injection.json Clean twin beside the disturbed rollout. Click the phase bar to inspect onset, rim contact at handoff, and lift-and-realign recovery.
:::
