---
title: 4. Handoff-Anchored Ramp-and-Hold
eyebrow: Stage 4 · Rollout Mechanics
subtitle: We choose exactly when the expert should take over, count backward 6 to 12 steps, ramp the push smoothly over 55%, and hold peak error into handoff.
---

## Why Plan Backward from Handoff?

Starting a push and hoping it lands inside a short phase often misses the bottleneck completely. Planning **backward from handoff** aims peak error right inside the chosen phase unless an online safety guard ends the push early.

We sample a target phase directly from Stage 3's budget $P(\phi)$ and pick a handoff step $t_{\text{handoff}}$ uniformly inside it. Counting backward by $h \in [6, 12]$ control steps gives the starting step $t_{\text{start}} = \max(0, t_{\text{handoff}} - h)$, ensuring the planned handoff lands cleanly inside the chosen phase even when the push starts in an earlier phase.

## Replaying Motion With a Guarded Push

A live reactive expert fights back immediately if you nudge it, turning a deliberate mistake into jitter. Recording one **clean twin** per scene (a zero-backtrack undisturbed run) gives us saved simulator states, expert internal states, and pre-IK commands at every step.

Restoring the snapshot at $t_{\text{start}}$ and adding offsets to the recorded commands lets a clean error build up while live inverse kinematics adapts to the robot's actual posture. During the push, the expert still observes live state so its phase and memory stay synchronized, while its proposed actions are discarded until handoff.

:::diagram assets/diagrams/stage4-fork-sequence.svg Record the clean twin once, pick t_handoff inside the target phase, count backward 6 to 12 steps to restore the starting snapshot, ramp and hold the push, and hand control right back.
:::

:::pseudocode Handoff-Anchored Ramp-and-Hold Injection
1. Record the clean twin's per-step snapshots and pre-IK commands once per scene.
2. Sample a target phase from P(phi) and pick t_handoff uniformly inside it.
3. Step backward h in [6, 12] control steps to t_start = max(0, t_handoff - h).
4. Find each enabled group's contiguous allowed suffix ending at t_handoff - 1 (requiring L_g >= 1).
5. If none is eligible on the first step of a multi-step phase, shift t_handoff forward by one step and recompute t_start; if shifting is not possible or still yields no eligible group, skip the draw.
6. Restore the clean snapshot at t_start, and activate all eligible groups (80%) or one isolated group (20%).
7. Ramp smoothly over the first 55% of each active suffix and hold peak error over the remaining 45%.
8. Hand control immediately back to the live expert at t_handoff with no ramp-back.
:::

## Ramp-and-Hold Over Allowed Suffixes

The push builds smoothly and then holds steady long enough for the arm and object to settle into realistic contact before handoff.

Not every control group is allowed on every step leading up to handoff. Counting backward from $t_{\text{handoff}} - 1$ to $t_{\text{start}}$ while group $g$ remains permitted gives its contiguous **allowed suffix** of length $L_g$. Only groups with $L_g \ge 1$ are eligible; if no group is eligible on the first step of a multi-step phase, $t_{\text{handoff}}$ shifts forward by one step inside that phase and $t_{\text{start}} = \max(0, t_{\text{handoff}} - h)$ is recomputed (if shifting is not possible or still yields no eligible group, the draw is skipped). Each active group's offset stays zero before its suffix starts, rises smoothly via cubic smoothstep across the first **55%** ($r = 0.55$), and holds at peak displacement across the remaining **45%** through step $t_{\text{handoff}} - 1$:

:::equation Ramp-and-Hold Displacement
\Delta_g(u) = \psi\!\left(\min\!\left(1,\frac{u}{r}\right)\right)\,\Delta_{g,\max}, \qquad \psi(s) = 3s^2 - 2s^3, \qquad u = \frac{j}{L_g}, \qquad r = 0.55
chips:
$L_g$ | consecutive allowed steps for group $g$ ending at $t_{\text{handoff}} - 1$
$j$ | step index along the suffix ($1, \dots, L_g$)
$r$ | ramp fraction (0.55 rise, 0.45 peak hold)
$\Delta_{g,\max}$ | peak offset vector for control group $g$
:::

At $t_{\text{handoff}}$, control returns immediately with **no ramp-back**. The expert must recover from wherever the robot and object actually settled.

## Sampling Push Direction and Strength

Most mistakes affect several axes together, and moderate errors are slightly more common than full-cap extremes.

We disturb all eligible control groups together 80% of the time and isolate a single eligible group 20% of the time. For each active group, we pick a random direction and take the tightest Stage 2 effective cap $\Delta_{\text{eff}}$ across its allowed suffix and target phase. Multiplying that cap by $f = f_{\min} + (1 - f_{\min})\,U^p$ with $f_{\min} = 0.05$, $p = 1.15$, and $U \sim \text{Uniform}(0, 1)$ guarantees at least 5% of the cap while gently favoring smaller mistakes.

:::diagram assets/diagrams/stage4-profiles.svg Left: 55% smoothstep rise followed by a 45% peak hold into contact, then immediate handoff with no ramp-back. Right: gentle downward-biased magnitude draw with power 1.15.
:::

## Hard Safety Stops and Soft Online Guards

Some events ruin a rollout outright, while others simply mean the expert should take over sooner.

- **Hard safety stops** abort the entire rollout on invalid physics, an object leaving the workspace, or severe penetration.
- **Soft online guards** end only the disturbance push—handing control to the expert early at current strength—on excessive contact force, moderate penetration, forbidden collisions, or early entry into a terminal or backtrack phase.

When a soft guard fires, that earlier step becomes the actual handoff for trimming, recovery duration, and training exclusion. A soft stop never rejects a rollout on its own; Stage 5 audits the full contact history afterward.

## Keeping the Push Out of Training

The learned policy should copy only the correction, never the synthetic push that caused the mistake. Stage 6's trimmed clips drop the entire push interval $[t_{\text{start}}, t_{\text{handoff}})$ completely, and any untrimmed rollout excludes every training window overlapping that interval.

## Example: Round Peg-in-Hole

Targeting `align_above_bore`, we choose $t_{\text{handoff}} = 87$ and step backward 12 control steps to $t_{\text{start}} = 75$. The push shifts the peg off-axis onto the bore rim; immediately at step 87, the expert lifts the peg clear, re-centers it above the hole, and finishes insertion.

:::video-sync assets/data/stage4_round_insert_injection.json Clean twin beside the disturbed rollout. Click the phase bar to inspect onset, rim contact at handoff, and lift-and-realign recovery.
:::
