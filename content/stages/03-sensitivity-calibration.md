---
title: 3. Agent Phase Weighting
eyebrow: Stage 3 · Calibration Part B
subtitle: We use clean demonstrations and the expert controller code to identify where small mistakes can derail a task and focus recovery practice there.
---

## Why Weight by Phase?

Picking a random frame gives long, easy movements most of the recovery practice while leaving little for brief, delicate steps like closing a grasp. Giving every phase the same chance can leave a long, continuous interaction like pushing a block across a table with too little practice.

Stage 3 balances both needs. We start with the **square root of each phase's duration**, then increase or decrease its weight according to how easily a small mistake can disrupt the task.

## Estimating Sensitivity Without Policy Training

We can estimate where mistakes matter before training a policy or running disturbance sweeps. A language model reads two inputs:

- **Clean-rollout physics table.** For each enabled phase, the table lists its median duration in frames at 16 Hz, share of active time, object motion, contact statistics, and enabled disturbance axes.
- **Expert controller code.** The controller shows what the robot must achieve, how much error it can tolerate, and when it can correct a mistake or retry.

For each phase, the model considers a small error along an enabled axis at a typical step where that disturbance is allowed. Could the expert correct it during normal execution? Could it cause trouble several phases later?

The model assigns one sensitivity multiplier per phase and gives a short physical reason for its choice.

| Multiplier | Sensitivity | Effect of a small error |
| --- | --- | --- |
| 0.4 | Very low | Subsequent progress is barely affected. |
| 0.7 | Low | The robot has ample tolerance to reach a broad target or maintain a stable state. |
| 1.0 | Moderate | Routine feedback or adjustment keeps the task on track. |
| 2.0 | High | Progress can stall until the robot makes a distinct correction or retries. |
| 3.0 | Critical | The task is likely to fail or lose substantial progress before the robot can correct the error. |

:::callout invariant Conservative Sensitivity Ratings
- Use both inputs. Phase names, contact, motion magnitude, and task order alone cannot establish sensitivity.
- Rate the typical eligible portion of each phase. Mention any unusually fragile interval in the reason.
- Judge sensitivity independently of duration and time share. Any number of phases can receive the same rating.
- Choose the lower multiplier when two levels are equally supported. Use 1.0 when evidence is insufficient.
:::

When two models independently rate the same task, we combine their multipliers using the geometric mean $m_\phi = \sqrt{m_\phi^{(1)}\,m_\phi^{(2)}}$ before computing the sampling probabilities.

## Turning Sensitivity Into Sampling Probabilities

We multiply the square root of each phase's median duration by its sensitivity multiplier, then normalize across all enabled phases:

:::equation Phase Sampling Probability
P(\phi) = \frac{\sqrt{D_\phi}\,m_\phi}{\sum_{\psi \in \Phi_{\text{enabled}}} \sqrt{D_\psi}\,m_\psi}
chips:
$\phi$ | enabled task phase
$D_\phi$ | median duration across clean demonstrations (frames at 16 Hz)
$m_\phi \in [0.4, 3.0]$ | sensitivity multiplier
$\Phi_{\text{enabled}}$ | set of phases where disturbances are allowed
:::

At the same sensitivity, a phase lasting four times as long gets twice the sampling weight. Every enabled phase keeps a positive probability because both its duration and multiplier are positive.

Stage 4 samples a target phase from $P(\phi)$, renormalized over the enabled phases visited in that scene. It then picks a handoff step inside the phase and applies the disturbance using Stage 2's validated caps $\Delta_{\text{eff}}$.

## Example: Round Peg-in-Hole

Across three clean demonstrations, the seven enabled phases had median durations totaling 74 frames. Gemini and GPT independently rated each phase using the same physics table and expert controller code.

| Phase | Median frames | Gemini | GPT | Consensus $m_\phi$ | $P(\phi)$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| `approach_above_part` | 11 | 0.4 | 0.4 | 0.40 | 4.6% |
| `descend_to_grasp` | 11 | 1.0 | 1.0 | 1.00 | 11.6% |
| `close_grasp` | 8 | 2.0 | 2.0 | 2.00 | 19.7% |
| `lift_part` | 11 | 0.7 | 1.0 | 0.84 | 9.7% |
| `transfer_above_bore` | 12 | 0.7 | 1.0 | 0.84 | 10.1% |
| `align_above_bore` | 9 | 2.0 | 1.0 | 1.41 | 14.8% |
| `insert_into_bore` | 12 | 3.0 | 2.0 | 2.45 | 29.6% |

Values are rounded for display; sampling weights use unrounded geometric means.

Both `transfer_above_bore` and `insert_into_bore` last 12 frames at the median. A small positioning error during transfer leaves room for correction, but during insertion it can catch the peg on the rim. Insertion therefore gets nearly three times the sampling weight (29.6% versus 10.1%).

Even the eight-frame `close_grasp` receives 19.7% of the sampling weight despite accounting for just 10.8% of active time.

:::diagram assets/diagrams/stage3-round-insert-sensitivity.svg Round Peg-in-Hole: phase sampling probabilities from each model and their geometric-mean consensus compared with uniform phase weighting.
:::
