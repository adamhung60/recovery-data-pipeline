---
title: Notation & Formal Summary
eyebrow: Appendix
subtitle: A one-page cheat sheet covering the six pipeline stages, core symbols, and key equations.
---

## The Pipeline at a Glance

The pipeline injects one controlled mistake right inside a chosen phase, lets the reactive expert recover, and keeps only the useful correction balanced evenly against normal demonstrations.

:::pseudocode Six-Stage Recovery Data Pipeline
1. Stage 1 — Build one reactive expert under six recovery rules, task phases, and disjoint control groups with shared global ceilings.
2. Stage 2 — Test each group alone and in realistic combinations; tighten limits downward only where tight contact jams.
3. Stage 3 — Have Gemini and GPT independently allocate 100% across physical stages, then phases, and average their phase budgets.
4. Stage 4 — Record a clean twin, pick t_handoff inside a sampled phase, step back 6 to 12 steps, ramp over 55%, and hold peak error into handoff.
5. Stage 5 — Audit physical validity and clip quality (<=48 active steps); require a headless pilot batch to pass the gate before full collection.
6. Stage 6 — Trim via full-state clean-twin re-convergence plus one action chunk, render accepted clips, and pack directly into a 50/50 window split.
:::

## Symbol Glossary

The **clean twin** is an undisturbed zero-backtrack run from the identical scene reset, providing saved per-step snapshots and a reference for measuring when recovery finishes.

| Symbol | Meaning |
| --- | --- |
| $\phi,\; g$ | Active task phase and control group |
| $\Delta_{\text{global}}(g)$ | Shared realistic global ceiling for control group $g$ |
| $\Delta_{\text{eff}}(g,\phi),\; \lambda_{g,\phi}$ | Calibrated cap and retained fraction in $[0, 1]$ |
| $B,\; N_{\text{ph}}$ | Budget of one physical stage; total count of active phases |
| $P(\phi)$ | Consensus probability of sampling phase $\phi$ during collection |
| $t_{\text{start}},\; t_{\text{handoff}},\; h$ | Push start ($\max(0, t_{\text{handoff}} - h)$), handoff step, and lead time $h \in [6, 12]$ |
| $L_g,\; u,\; r$ | Allowed suffix length for group $g$, suffix progress $j/L_g$, and ramp fraction ($0.55$) |
| $\psi(s),\; \Delta_{g,\max}$ | Cubic smoothstep $3s^2 - 2s^3$ and peak offset vector |
| $T,\; N$ | Full rollout action count; executed action count in a packed episode or clip |
| $t_{\text{reconv}},\; t_{\text{trim}}$ | Full-state re-convergence step (or guardrail cap); exclusive clip end |
| $H_{\text{chunk}},\; W(N)$ | Action-chunk horizon; valid training windows |
| $W_0,\; W_{\text{nom}},\; R$ | Baseline window budget, selected clean windows, and remaining recovery budget ($W_0 - W_{\text{nom}}$) |

## Core Equations

The four equations below govern how far a disturbance pushes, where practice focuses, how the push unfolds, and how recoveries enter training.

### Stages 1–2 · How Big a Mistake Can Be

Every task starts from the same realistic limits per axis. Physics tests tighten those limits downward only where tight contact jams.

Shared global ceilings are 20 mm lateral `XY`, 15 mm vertical `Z`, 9° `tilt`, 10° `yaw`, and 9 mm gripper or finger aperture.

:::equation Global Ceiling and Effective Cap
\Delta_{\text{eff}}(g,\phi) = \lambda_{g,\phi}\,\Delta_{\text{global}}(g)
chips:
$\lambda_{g,\phi} \in [0, 1]$ | retained fraction after single-axis and joint checks (zero disables the pair)
:::

- **Single-axis tightening:** Test 100%, 75%, 55%, 40%, and 25% of the ceiling at 90% strength. Keep the highest scale clearing 55% valid trimmed recovery. If none reaches 55%, keep the best-performing scale when it reaches 30%, and disable the pair below 30%.
- **Joint check:** If a multi-group phase falls below 65% valid trimmed recovery under realistic combined pushes, scale all of its enabled caps by 0.80 down to a 25% floor and retest for up to two rounds.

### Stage 3 · Where to Practice Most

Two independent language models decide which parts of a task need the most practice. Neither model sees the other's answers, policy rollouts, or disturbance sweeps.

Both models read clean-run physics statistics and the expert code, then follow three steps:

1. Partition active phases into 1 to 4 contiguous physical stages, keeping repeated strokes and their resets in one stage.
2. Allocate 100% across stages by physical difficulty and risk, invariant to how finely a stage is split.
3. Reserve a 10% uniform floor ($10/N_{\text{ph}}$ percentage points per phase) and cap each stage's auxiliary phases together at the greater of $0.15 B$ or their combined mandatory floors.

:::equation Consensus Phase Sampling Probability
P(\phi) = \frac{1}{2}\Big(P_{\text{Gemini}}(\phi) + P_{\text{GPT}}(\phi)\Big)
chips:
$P(\phi)$ | probability of choosing phase $\phi$ for handoff during collection
:::

### Stage 4 · How the Disturbance Builds and Holds

The push grows smoothly, holds steady so contact can settle, and hands control right back to the expert. There is no ramp-back.

Sample a phase from $P(\phi)$, pick $t_{\text{handoff}}$ uniformly inside it, and step backward $h \in [6, 12]$ steps to $t_{\text{start}} = \max(0, t_{\text{handoff}} - h)$. Only groups with an allowed suffix $L_g \ge 1$ are eligible; if none is eligible on the first step of a multi-step phase, $t_{\text{handoff}}$ shifts forward by one step inside that phase and $t_{\text{start}}$ is recomputed (if shifting is not possible or still yields no eligible group, the draw is skipped). Restore the clean twin at $t_{\text{start}}$ and run the push.

:::equation Handoff-Anchored Ramp-and-Hold
t_{\text{start}} = \max\!\big(0,\; t_{\text{handoff}} - h\big), \qquad
\Delta_g(u) = \psi\!\left(\min\!\left(1,\frac{u}{r}\right)\right)\,\Delta_{g,\max}, \qquad
\psi(s) = 3s^2 - 2s^3
chips:
$u = j/L_g$ | suffix progress ($j = 1, \dots, L_g$); $r = 0.55$ (55% rise, 45% peak hold)
$\Delta_{g,\max}$ | peak offset vector: $f = 0.05 + 0.95\,U^{1.15}$ times tightest $\Delta_{\text{eff}}$ along suffix and target phase
:::

Pushes disturb all eligible groups together 80% of the time and one isolated eligible group 20% of the time. Hard stops abort invalid or dangerous runs, while soft online guards end the push early at current displacement.

### Stages 5–6 · What Gets Kept and Packed

Only safe, prompt recoveries enter the dataset, and training balances them evenly against normal demonstrations by counting valid training windows.

- **Pilot gate:** Before full collection and RGB rendering, a headless pilot batch must have zero terminal handoffs, at most 3% active terminal frames, at most 5% bloated near-nominal clips, 90th-percentile active length at most 48 steps, and (where applicable) at most 1% gripper state-action conflicts against clean runs.
- **Trimming and clip quality:** Recovery ends at sustained full-state clean-twin agreement (object position and tilt ignoring axial spin, end-effector pose, and gripper or finger joints, outside backtracking) or at the near-nominal or terminal-phase guardrail. Collected clips require at least 5 valid training windows (1 during Stage 2), no terminal handoff, no long stall, and at most 48 active recovery steps.

:::equation Recovery Trim Window & Valid Training Windows
t_{\text{trim}} = \min\!\big(T,\; t_{\text{reconv}} + H_{\text{chunk}}\big), \qquad
W(N) = \max\!\big(0,\; N - H_{\text{chunk}}\big)
chips:
$[t_{\text{handoff}}, t_{\text{trim}})$ | kept recovery actions (policy observes only camera images and robot joint positions)
$R = W_0 - W_{\text{nom}}$ | recovery window budget filled in collection order with no extra phase-rebalancing pass
:::
