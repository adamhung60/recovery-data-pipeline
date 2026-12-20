---
title: 4. Sampling & Open-Loop Disturbance Injection
eyebrow: Stage 4 · Rollout Mechanics
subtitle: Sampling a disturbance plan, causally forking a clean open-loop reference, executing a smoothstep displacement with live guards, and handing off to the reactive expert.
---

## Sampling a Disturbance Plan

- Placeholder outline: drawing `(phase, slice)` from the calibrated 80/20 distribution, choosing all eligible control groups ($80\%$) versus one isolated group ($20\%$), and picking a runway-safe onset inside the chosen slice.
- Downward-biased magnitude draw favoring small-to-moderate errors while retaining full upper-bound coverage:

$$
f_g = f_{\min} + (1 - f_{\min})\, u^{p}, \qquad u \sim \mathrm{Uniform}(0, 1)
$$

- Duration model linking disturbance length $H$ to requested displacement scale within the configured horizon range.

## Snapshot, Fork, Freeze, Restore, Execute

Adding noise directly to freshly computed reactive actions fails because the expert immediately counteracts the perturbation. Instead, the runner freezes a short clean open-loop command reference before perturbing it.

:::diagram assets/diagrams/stage4-fork-sequence.svg Causal Snapshot-Fork-Freeze-Restore-Execute-Handoff sequence ensuring the reactive expert cannot fight the injected mistake.
:::

:::pseudocode Open-Loop Disturbance Injection
1. Run reactive expert online until sampled onset step t.
2. Snapshot full simulator state, adapter buffers, and expert memory.
3. Roll the same expert cleanly on the fork for at most H steps; record pre-IK commands.
4. Restore exact snapshot; discard the fork completely.
5. Apply smoothstep displacement to selected control groups across the frozen command sequence.
6. Execute queued commands on the live simulator while updating expert memory from real observations.
7. Stop early if a live guard triggers; hand control immediately to the expert at step t + L.
:::

## Smoothstep Profile & Phase-Boundary Clamping

For each active step $k \in \{1, \dots, H\}$ with normalized progress $u = k / H$, each eligible control group adds a zero-velocity-endpoint smoothstep displacement to its frozen clean setpoint:

:::equation Smoothstep Displacement Profile
\Delta_g(k) = \big(3u^2 - 2u^3\big)\, \Delta_{g,\max}
chips:
$u = k / H$ | normalized step progress ($k = 1 \dots H$)
$\Delta_{g,\max}$ | sampled peak offset for group $g$
zero-velocity ends | no ramp-back at handoff
:::

- Placeholder outline: world-frame rotation composition, palm-frame fingertip offsets, per-step phase-boundary clamping to the strictest cap across retained steps, and why there is **no ramp back** at handoff.

## Online Injection Guards

- Placeholder outline: contact force guard, penetration guard, forbidden collision check, rigid-grasp slip guard, and live disallowed-phase exit — all returning control immediately without mutating simulator state.

## Running Example: Round Peg-in-Hole

:::video-sync assets/data/stage4_round_insert_injection.json Synchronized Round Peg-in-Hole rollout stepping through onset, frozen clean reference vs. smoothstep offset, rim contact, immediate handoff, and backtrack recovery.
:::
