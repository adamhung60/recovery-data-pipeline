---
title: Notation & Formal Summary
eyebrow: Appendix
subtitle: A one-page cheat sheet gathering the v4 pipeline's six stages, core symbols, and key equations.
---

## The Pipeline at a Glance

The pipeline creates a controlled mistake right inside a chosen phase, lets the expert recover, and keeps only the useful correction balanced against normal demonstrations.

:::pseudocode Six-Stage Recovery Data Pipeline (v4)
1. Stage 1 — Build one reactive expert under six general recovery rules, task phases, and disjoint geometry-scaled control groups.
2. Stage 2 — Validate mistake limits alone and together; shrink limits when repeated violations or combined stress tests warrant it.
3. Stage 3 — Compute per-phase 80/20 weights using either closed-loop policy failures or multi-axis simulator sensitivity.
4. Stage 4 — Record a clean twin once, pick t_handoff inside the target phase, count backward h steps, ramp smoothly to peak, and hand control back.
5. Stage 5 — Audit physical validity and classify rollout outcomes; require a pilot batch to pass the pre-collection verification gate.
6. Stage 6 — Trim via phase-bounded full-state re-convergence plus one chunk, apply Stage 5 clip checks (<=48 active steps), render, and pack 50/50 by training windows.
:::

## Symbol Glossary

| Symbol | Meaning |
| --- | --- |
| clean twin | Undisturbed rollout from the identical scene reset (with saved per-step snapshots) |
| $\phi,\; \Phi_{\text{enabled}}$ | Task phase; set of phases with at least one enabled control group |
| $g$ | Control group (disturbable command subspace) |
| $\mathcal{Q},\; S_g(\mathcal{Q})$ | Current scene geometry; object reference scale for group $g$ |
| $\alpha_{g,\phi},\; c_{g,\phi}$ | Geometry multiplier and configured ceiling |
| $\Delta_{\text{nom}},\; \Delta_{\text{eff}},\; \lambda_{g,\phi}$ | Stage 1 nominal cap, Stage 2 validated cap, and validated fraction in $[0, 1]$ |
| $w_{\text{signal}}(\phi),\; P(\phi)$ | Normalized difficulty share and per-phase 80/20 sampling probability |
| $t_{\text{start}},\; t_{\text{handoff}},\; h$ | Ramp start ($\max(0, t_{\text{handoff}} - h)$), handoff step (planned, or earlier if a soft guard fires), and planned ramp horizon |
| $L_g,\; u,\; \psi(u),\; \Delta_{g,\max}$ | Allowed suffix length for group $g$, progress $j/L_g$, smoothstep ramp, and peak offset vector |
| $T,\; N$ | Full rollout action count; executed action count in a packed episode or clip |
| $t_{\text{reconv}},\; t_{\text{trim}}$ | Full-state re-convergence step (or guardrail cap); exclusive clip end |
| $H_{\text{chunk}},\; W(N)$ | Action-chunk horizon; valid training windows in an episode or clip |
| $W_0,\; W_{\text{nom}},\; \rho,\; R,\; Q(\phi)$ | Nominal baseline window budget, selected nominal windows, target recovery share ($0.50$), remaining recovery budget ($W_0 - W_{\text{nom}}$), and rounded phase quota $\mathrm{round}(R \cdot P(\phi))$ |

## Core Equations

### Stages 1–2 · How Big a Mistake Can Be

Length and aperture limits scale with object size up to a configured ceiling. Stage 2 reduces limits only when repeated injection violations or combined stress tests warrant it, and both Stage 3 calibration methods share these exact validated caps.

:::equation Nominal and Effective Cap
\Delta_{\text{nom}}(g,\phi;\mathcal{Q}) =
\begin{cases}
\min\!\big(c_{g,\phi},\; \alpha_{g,\phi}\,S_g(\mathcal{Q})\big), & \text{geometry-scaled group} \\
c_{g,\phi}, & \text{fixed-scale group}
\end{cases}
\qquad
\Delta_{\text{eff}} = \lambda_{g,\phi}\,\Delta_{\text{nom}}
chips:
$\lambda_{g,\phi} \in [0, 1]$ | validated fraction per $(g, \phi)$
:::

### Stage 3 · Where to Practice Most

Every enabled phase receives one score (avoiding slice-summing bias toward long phases) from either **policy-calibrated failure stages** (with evidence-based early stopping) or **multi-axis equal-strength simulator probes** (ramped and held through phase exit with no decay):

:::equation Per-Phase 80/20 Blend
P(\phi) = 0.80 \cdot w_{\text{signal}}(\phi) + 0.20 \cdot \frac{1}{|\Phi_{\text{enabled}}|}
chips:
$w_{\text{signal}}(\phi)$ | normalized difficulty share (falls back to uniform if all scores are zero)
:::

### Stage 4 · How a Handoff-Anchored Disturbance Unfolds

Pick $t_{\text{handoff}}$ inside the target phase, count backward $h$ steps to $t_{\text{start}} = \max(0, t_{\text{handoff}} - h)$, and ramp each active group over its contiguous allowed suffix $L_g$ ending at $t_{\text{handoff}} - 1$—handing control right back with no ramp-back:

:::equation Handoff-Anchored Smoothstep Displacement
t_{\text{start}} = \max\!\big(0,\; t_{\text{handoff}} - h\big), \qquad
\Delta_g(u) = \psi(u)\,\Delta_{g,\max}, \qquad
\psi(u) = 3u^2 - 2u^3, \qquad
u = j / L_g
chips:
$u \in [0, 1]$ | progress $j/L_g$ ($j = 1, \dots, L_g$) through group $g$'s allowed suffix (early guard stops end below peak)
$\Delta_{g,\max}$ | peak offset vector: downward-biased fraction × tightest $\Delta_{\text{eff}}$ along a random direction
:::

### Stages 5–6 · What Gets Kept and Packed

Physically valid recoveries are trimmed via phase-bounded full-state re-convergence (object position and tilt, end-effector pose, and gripper or finger joint state, outside backtracking) plus one extra action chunk. Clips pass Stage 5 quality checks (at most 48 active steps), render only kept frames, and target a 50/50 window-matched split against $W_0$:

:::equation Recovery Trim Window & Valid Training Windows
t_{\text{trim}} = \min\!\big(T,\; t_{\text{reconv}} + H_{\text{chunk}}\big), \qquad
W(N) = \max\!\big(0,\; N - H_{\text{chunk}}\big)
chips:
$[t_{\text{handoff}}, t_{\text{trim}})$ | kept recovery actions (only camera images and robot joint positions enter policy inputs)
$-H_{\text{chunk}}$ | leaves room for a full chunk strictly after each start index
:::
