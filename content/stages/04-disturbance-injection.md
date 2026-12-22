---
title: 4. Handoff-Anchored Disturbance Injection
eyebrow: Stage 4 · Rollout Mechanics
subtitle: We choose exactly when the expert should take control again, then count backward so the push reaches peak error right inside the target phase.
---

## Why Plan Backward from Handoff?

Picking a start time and pushing forward often carried the disturbance across phase boundaries, swallowing short bottleneck phases like grasping before the error reached full strength.

Planning **backward from handoff** fixes this. We pick the target moment $t_{\text{handoff}}$ inside the chosen phase where the expert should take over, then count backward $h$ control steps to $t_{\text{start}} = \max(0, t_{\text{handoff}} - h)$ so peak error lands cleanly on target.

## Replaying Motion With a Guarded Push

If a reactive expert feels a push while it is happening, it immediately fights back and turns the mistake into jitter. Recording the **clean twin** once per scene (an undisturbed run succeeding with zero backtracking) gives us saved simulator and expert snapshots plus pre-inverse-kinematics (pre-IK) commands at every control step.

Restoring the snapshot at $t_{\text{start}}$ and offsetting those recorded commands lets a clean error build up while live IK adapts to the robot's actual posture. During the ramp, the expert still observes live state to keep its internal phase and memory synchronized (discarding its proposed actions), and we usually disturb all enabled groups together or occasionally one isolated group.

:::diagram assets/diagrams/stage4-fork-sequence.svg Record the clean twin once, pick t_handoff inside the target phase, count backward h steps to restore the starting snapshot, ramp smoothly to peak error, and hand control right back.
:::

:::pseudocode Handoff-Anchored Disturbance Injection
1. Record the clean twin's per-step snapshots and pre-IK commands once per scene.
2. Sample a target phase from P(phi) and pick a handoff step t_handoff inside it.
3. Step backward h control steps (t_start = max(0, t_handoff - h)) and restore that snapshot.
4. Ramp each active group over its contiguous allowed suffix ending at t_handoff - 1.
5. Hand control immediately back to the live reactive expert with no ramp-back.
:::

## Smoothstep Ramp and Allowed Suffixes

Not every disturbance group is permitted across every step leading up to handoff. Counting backward from $t_{\text{handoff}} - 1$ to $t_{\text{start}}$ while the group remains allowed gives each active group $g$ its contiguous **allowed suffix** of length $L_g$. Its offset stays zero before that suffix starts and eases smoothly to full strength on step $t_{\text{handoff}} - 1$, producing the peak disturbed state observed at $t_{\text{handoff}}$:

:::equation Smoothstep Displacement
\Delta_g(u) = \psi(u)\,\Delta_{g,\max}, \qquad \psi(u) = 3u^2 - 2u^3, \qquad u = j / L_g
chips:
$u$ | progress $j/L_g$ ($j = 1, \dots, L_g$) across group $g$'s allowed suffix
$\Delta_{g,\max}$ | peak offset vector: downward-biased fraction × tightest $\Delta_{\text{eff}}$ along a random direction
:::

Ramping strictly over each group's allowed suffix avoids mid-ramp cliffs and prevents pushing into disallowed phases. At $t_{\text{handoff}}$, control returns immediately with **no ramp-back**—the expert must recover from wherever the robot ended up.

:::callout note Anchor Inside Real Contact
Handoff-anchored ramping prevents spillover across short grasping phases, but targeting a brief open-air hover right before contact can finish the push while the object is still floating. For tight contact tasks, include handoffs inside the actual contact phase so the policy sees real contact jams and learns how to escape them.
:::

:::diagram assets/diagrams/stage4-profiles.svg Left: smoothstep rise to peak error with immediate handoff and no ramp-back (early guard stops end below peak). Right: downward-biased magnitude draw favoring moderate mistakes over extremes.
:::

## Hard Safety Stops and Soft Online Guards

Some problems ruin an episode outright; others simply mean "stop pushing now and let the expert try to save it."

- **Hard safety stops** abort the entire rollout on invalid physics, an object leaving the workspace, or severe penetration.
- **Soft online guards** end only the disturbance ramp—handing control to the expert early at partial strength—on excessive contact force, moderate penetration, forbidden collisions, or early entry into a terminal or backtrack phase.

When a soft guard fires early, the actual handoff happens at that earlier step, and downstream trimming, recovery duration, and training exclusion all start from the actual handoff. A soft stop never rejects a rollout on its own; Stage 5 audits the full contact history afterward.

## Keeping the Push Out of Training

The learned policy should copy only the recovery, never the artificial push that created the mistake. Stage 6's trimmed clips strip the entire ramp $[t_{\text{start}}, t_{\text{handoff}})$ completely; if any untrimmed rollout is ever used in training, every action-chunk window overlapping the ramp is dropped.

## Example: Round Peg-in-Hole

Targeting `align_above_bore`, we pick $t_{\text{handoff}} = 87$ and step back 12 control steps to $t_{\text{start}} = 75$. The smoothstep push shifts the peg off-axis onto the bore rim; immediately at handoff, the expert lifts the peg clear, re-centers it above the hole, and finishes insertion.

:::video-sync assets/data/stage4_round_insert_injection.json Clean twin beside the disturbed rollout. Click the phase bar to inspect onset, rim contact at handoff, and lift-and-realign recovery.
:::
