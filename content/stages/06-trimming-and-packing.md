---
title: 6. Trimming & 50/50 Packing
eyebrow: Stage 6 · Data Finalization
subtitle: Stage 6 cuts each recovery down to the moments where the robot fixes its mistake, then packs whole demonstrations and clips directly into a 50/50 window split.
---

## Why Trim?

The robot should learn how to fix a mistake without copying what caused it or repeating routine motion it already knows. Trimming drops the clean prefix $[0, t_{\text{start}})$, the entire synthetic push $[t_{\text{start}}, t_{\text{handoff}})$, and the ordinary finish after recovery succeeds.

Each kept clip begins at handoff $t_{\text{handoff}}$, when the expert regains control, and ends shortly after full-state normal motion resumes.

## Full-State Clean-Twin Re-Convergence

Matching object position alone can stop too early while the robot still holds the part crookedly. To confirm recovery is truly complete, the pipeline compares both robot and object against the undisturbed **clean twin** of the same scene.

Comparing each step against the clean twin from shortly before disturbance onset onward tolerates small timing shifts. **Full-state re-convergence** at $t_{\text{reconv}}$ requires several consecutive control steps of agreement across all three parts:

- Object position and tilt, ignoring axial spin.
- End-effector position and orientation.
- Gripper opening or finger joint positions.

Re-convergence is never declared during a backtrack. Two guardrails keep clips from running into long near-nominal or release tails:

- **Near-nominal phase cap:** If the object started nearly undisturbed at handoff and the expert never backtracked, active recovery ends a few steps after exiting the handoff phase.
- **Terminal-phase boundary:** Active recovery always stops before post-task terminal phases begin, or at episode end if none occurs first.

One extra action chunk stays after $t_{\text{reconv}}$ so the final corrective steps form complete training chunks. This short tail may enter a terminal phase briefly, while Stage 5's pilot gate keeps active terminal-frame share at or below 3%:

:::equation Recovery Trim Window
t_{\text{trim}} = \min\!\big(T,\; t_{\text{reconv}} + H_{\text{chunk}}\big), \qquad
\text{kept actions} = [t_{\text{handoff}},\; t_{\text{trim}})
chips:
$t_{\text{handoff}}$ | step when the expert regains control
$t_{\text{reconv}}$ | step when full-state agreement or a guardrail ends active recovery
$H_{\text{chunk}}$ | action-chunk horizon, reused as the tail buffer
$T$ | full episode action count
:::

Stage 5's clip-quality checks—including the 48-step active recovery ceiling—run next. RGB rendering waits until a clip passes and renders only the kept frames $[t_{\text{handoff}}, t_{\text{trim}}]$, including one final observation frame.

## Direct 50/50 Window-Matched Packing

Short recovery clips contribute fewer training examples than long normal demonstrations. To give both equal weight, packing balances **valid training windows** instead of raw episode counts:

:::equation Valid Training Windows
W(N) = \max\!\big(0,\; N - H_{\text{chunk}}\big)
chips:
$N$ | executed actions in a demonstration or clip
$H_{\text{chunk}}$ | action-chunk horizon
$W(N)$ | valid training window starts with a full chunk strictly after them
:::

Packing targets the total window budget $W_0$ of the clean-only baseline and a **50/50 split** across whole demonstrations and whole clips:

1. **Clean half:** Select whole clean demonstrations whose combined windows $W_{\text{nom}}$ land closest to 50% of $W_0$.
2. **Recovery half:** Admit whole trimmed recovery clips in collection order, stopping as soon as their cumulative windows reach or exceed the remaining target $R = W_0 - W_{\text{nom}}$.

Because collection already samples target phases directly from Stage 3's budget $P(\phi)$, packing needs no extra phase-rebalancing pass. Keeping demonstrations and clips whole means the final total and recovery share can differ slightly from $W_0$ and 50% due to whole-demonstration rounding and the final admitted clip. Trimmed clips exclude the entire disturbance ramp by construction; if an untrimmed rollout is ever used in training, every window overlapping the push is dropped.

:::diagram assets/diagrams/stage6-window-packing.svg Whole clean demonstrations and trimmed recovery clips pack directly to a shared 50/50 training-window budget without post-hoc phase quotas.
:::

## What the Robot Learns From

Every training example pairs what the robot's cameras and joint sensors observe with the commands it actually executed next.

:::callout invariant Policy Observation Boundary
The policy sees only camera observations and robot joint positions, predicting executed actuator commands. Full simulator states, object poses, contact forces, and seeds are archived strictly for reproducibility and analysis.
:::

## Example: Round Peg-in-Hole

After a disturbance over $[75, 87)$ shifts the peg onto the bore rim, the expert lifts and re-centers it, rejoining the clean twin at $t_{\text{reconv}} = 97$. With $H_{\text{chunk}} = 8$, the clip ends at $t_{\text{trim}} = 105$, keeping 18 of 133 actions (19 frames) and yielding $W(18) = 10$ valid training windows.

:::video-sync assets/data/stage6_round_insert_trim.json Full 133-action Round Peg-in-Hole rollout beside its trimmed recovery clip of 18 actions over [87, 105).
:::

:::diagram assets/diagrams/stage6-round-insert-reconv.svg Same-step end-effector and object distances from the clean twin during disturbance, active recovery, the 8-step tail buffer, and the discarded suffix (trimming matches against nearby clean-twin steps).
:::
