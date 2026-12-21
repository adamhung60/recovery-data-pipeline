---
title: 6. Clean-Twin Trimming & Dataset Packing
eyebrow: Stage 6 · Data Finalization
subtitle: Stage 6 cuts each recovery down to just the moments where the robot fixes its mistake, then mixes those clips fairly with ordinary demonstrations.
---

## Why Trim?

The robot should learn how to fix a mistake without copying what caused it or repeating ordinary motion it already knows. Training therefore drops the nominal prefix $[0, k_{\text{start}})$, every disturbed action $[k_{\text{start}}, k_{\text{end}})$, and the routine nominal suffix after recovery.

Each kept clip starts at handoff $k_{\text{end}}$—the moment the expert regains control—and ends shortly after normal motion resumes.

## Rejoining the Clean Twin

Recovery is over once the disturbed robot looks like its undisturbed copy (its clean twin) at roughly the same point in the task—even if it runs slightly late or holds the object slightly differently.

Comparing each recovery state against nearby states along the clean twin tolerates timing differences. Two checks run in parallel, and whichever holds first for several consecutive control steps sets $t_{\text{reconv}}$:

- **Robot-and-object re-convergence:** End-effector pose and object position both stay close to the clean twin.
- **Object-focused re-convergence:** Once the robot has moved to a different phase than it was in at handoff and the object has moved (or started offset), the object's position and tilt—ignoring spin about its own axis—match the clean twin. This tolerates a small, harmless shift in grasp or contact pose.

Re-convergence is never declared while the robot is still backtracking. If neither check triggers, recovery extends to terminal-phase entry or episode end.

One extra action chunk is kept after $t_{\text{reconv}}$ so complete training chunks cover the final corrective steps:

:::equation Recovery Trim Window
t_{\text{trim}} = \min\!\big(T,\; t_{\text{reconv}} + H_{\text{chunk}}\big), \qquad
\text{kept actions} = [k_{\text{end}},\; t_{\text{trim}})
chips:
$t_{\text{reconv}}$ | re-convergence step (or terminal entry / episode end)
$H_{\text{chunk}}$ | action-chunk horizon, reused as the tail buffer
$T$ | full episode action count
:::

Stage 5's clip-quality checks run on this interval next. Only passing clips are rendered—and only over their kept frames $[k_{\text{end}}, t_{\text{trim}}]$, which include one final observation frame.

## Balancing the Training Examples

Short recovery clips provide fewer training examples than long nominal demonstrations. Mixing equal numbers of clips and episodes would barely show any recoveries, so packing balances **valid training windows** instead.

:::equation Valid Training Windows
W(N) = \max\!\big(0,\; N - H_{\text{chunk}}\big)
chips:
$N$ | executed actions in an episode or clip
$W(N)$ | valid training window starts
:::

There is no `+1` because the dataset leaves room for a full chunk strictly after each start index. Packing targets the total window count $W_0$ of a nominal-only baseline:

1. Split $W_0$ by the target recovery share $\rho$ and fill the nominal share with whole clean demonstrations.
2. Sum Stage 3's slice probabilities by onset phase to split the remaining recovery budget into phase quotas $Q(\phi)$.
3. Admit whole recovery clips against their onset phase's quota.
4. Fill any remaining shortfall with leftover clips, prioritizing phases with the lowest ratio of packed windows to quota.

Phase-level window quotas keep phases with long recoveries from crowding out brief, high-sensitivity bottlenecks.

:::diagram assets/diagrams/stage6-window-packing.svg Whole nominal demonstrations and trimmed recovery clips packed to a shared training-window budget under per-phase quotas.
:::

## What the Robot Learns From

Every training example pairs what a real robot would sense with the commands it actually executed next.

:::callout invariant Policy Observation Boundary
The policy sees only camera observations and robot joint positions, predicting executed actuator commands. Full simulator states, object poses, contact forces, and seeds are archived strictly for reproducibility and analysis.
:::

## Example: Round Peg-in-Hole

After a disturbance over $[75, 87)$ shifts the peg onto the bore rim, the expert lifts and re-centers it, rejoining the clean twin at $t_{\text{reconv}} = 97$. With $H_{\text{chunk}} = 8$, the clip ends at $t_{\text{trim}} = 105$—keeping 18 of 133 actions (19 frames) and yielding $W(18) = 10$ valid training windows.

:::video-sync assets/data/stage6_round_insert_trim.json Full 133-action Round Peg-in-Hole rollout beside its trimmed recovery clip of 18 actions over [87, 105).
:::

:::diagram assets/diagrams/stage6-round-insert-reconv.svg Clean-twin end-effector and object distances during disturbance, active recovery, the 8-step tail buffer, and the discarded suffix.
:::
