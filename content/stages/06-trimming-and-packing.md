---
title: 6. Clean-Twin Trimming & Dataset Packing
eyebrow: Stage 6 · Data Finalization
subtitle: Stage 6 cuts each recovery down to just the moments where the robot fixes its mistake, then balances those clips toward a 50/50 split against normal demonstrations.
---

## Why Trim?

The robot should learn how to fix a mistake without copying what caused it or repeating ordinary motion it already knows. Trimming drops the clean prefix $[0, t_{\text{start}})$, the synthetic disturbance ramp $[t_{\text{start}}, t_{\text{handoff}})$, and the routine finish after recovery completes.

Each kept clip starts at handoff $t_{\text{handoff}}$—when the expert regains control—and ends shortly after full-state normal motion resumes.

## Full-State Clean-Twin Re-Convergence

Matching the object's position alone can stop too early while the robot still holds the part crookedly, or let near-nominal clips drag on into release tails. Recovery should end only when the whole robot-and-object state matches an undisturbed copy of the same scene.

Comparing each recovery state against nearby moments along the **clean twin** tolerates small timing differences. **Full-state re-convergence** at $t_{\text{reconv}}$ requires several consecutive control steps of agreement across all three components:

- Object position and tilt (ignoring spin about its own axis).
- End-effector position and orientation.
- Gripper opening or finger joint positions.

Re-convergence is never declared while the robot is backtracking. Two guardrails keep clips from running into long near-nominal or release tails:

- **Near-nominal phase cap:** If a clip never backtracked and started with the object nearly undisturbed at handoff, recovery ends a few control steps after exiting the handoff phase.
- **Terminal-phase boundary:** Active recovery always stops before entering post-task terminal phases (or at episode end if neither agreement nor a terminal phase occurs first).

One extra action chunk stays after $t_{\text{reconv}}$ so complete training chunks cover the final corrective steps (this tail buffer may briefly enter a terminal phase, while Stage 5's pilot gate flags datasets whose overall terminal-frame share grows too large):

:::equation Recovery Trim Window
t_{\text{trim}} = \min\!\big(T,\; t_{\text{reconv}} + H_{\text{chunk}}\big), \qquad
\text{kept actions} = [t_{\text{handoff}},\; t_{\text{trim}})
chips:
$t_{\text{reconv}}$ | full-state re-convergence step (or guardrail cap)
$H_{\text{chunk}}$ | action-chunk horizon, reused as the tail buffer
$T$ | full episode action count
:::

Stage 5's clip-quality checks—including the 48-step active recovery ceiling—run on this interval next. Only passing clips are rendered, and only over their kept frames $[t_{\text{handoff}}, t_{\text{trim}}]$ (which include one final observation frame).

## 50/50 Window-Matched Packing

Short recovery clips provide fewer training examples than long normal demonstrations. Mixing equal numbers of clips and episodes would barely show any recoveries, so packing balances **valid training windows** instead.

:::equation Valid Training Windows
W(N) = \max\!\big(0,\; N - H_{\text{chunk}}\big)
chips:
$N$ | executed actions in an episode or clip
$W(N)$ | valid training window starts (each leaving a full chunk strictly after it)
:::

Packing targets the window budget $W_0$ of the nominal-only baseline with a **50/50 target split** ($\rho = 0.50$) across whole episodes and whole clips:

1. Fill the clean half with whole nominal demonstrations nearest the nominal target, giving $W_{\text{nom}}$ nominal windows.
2. Split the remaining recovery budget $R = W_0 - W_{\text{nom}}$ into rounded phase quotas $Q(\phi) = \mathrm{round}(R \cdot P(\phi))$ using Stage 3's per-phase weights.
3. Admit whole recovery clips against their targeted handoff phase's quota.
4. Fill any remaining shortfall with leftover clips, prioritizing phases with the lowest ratio of packed windows to quota.

Trimmed recovery clips already exclude the clean prefix and synthetic ramp $[0, t_{\text{handoff}})$ completely; if any untrimmed rollout enters training, windows overlapping the ramp are dropped. Phase-level window quotas keep phases with long recoveries from crowding out brief, high-sensitivity bottlenecks.

:::diagram assets/diagrams/stage6-window-packing.svg Whole nominal demonstrations and trimmed recovery clips packed to a shared training-window budget under per-phase quotas.
:::

## What the Robot Learns From

Every training example pairs what a real robot's cameras and joint sensors observe with the commands it actually executed next.

:::callout invariant Policy Observation Boundary
The policy sees only camera observations and robot joint positions, predicting executed actuator commands. Full simulator states, object poses, contact forces, and seeds are archived strictly for reproducibility and analysis.
:::

## Example: Round Peg-in-Hole

After a disturbance over $[75, 87)$ shifts the peg onto the bore rim, the expert lifts and re-centers it, rejoining the clean twin at $t_{\text{reconv}} = 97$. With $H_{\text{chunk}} = 8$, the clip ends at $t_{\text{trim}} = 105$—keeping 18 of 133 actions (19 frames) and yielding $W(18) = 10$ valid training windows.

:::video-sync assets/data/stage6_round_insert_trim.json Full 133-action Round Peg-in-Hole rollout beside its trimmed recovery clip of 18 actions over [87, 105).
:::

:::diagram assets/diagrams/stage6-round-insert-reconv.svg Clean-twin end-effector and object distances during disturbance, active recovery, the 8-step tail buffer, and the discarded suffix.
:::
