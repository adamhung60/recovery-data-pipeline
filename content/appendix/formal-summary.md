---
title: Notation & Formal Summary
eyebrow: Appendix
subtitle: A one-page cheat sheet gathering the pipeline's six stages, core symbols, and key equations.
---

## The Pipeline at a Glance

The pipeline teaches a robot to fix its own mistakes: it gently pushes a skilled expert off course, records how the expert gets back on track, and keeps only the moments worth learning from.

:::pseudocode Six-Stage Recovery Data Pipeline
1. Stage 1 — Build one reactive expert, task phases, control groups, and geometry-scaled caps.
2. Stage 2 — Test mistake limits alone and together; shrink limits when repeated violations or combined stress tests warrant it.
3. Stage 3 — Probe open-loop sensitivity to focus sampling on fragile bottlenecks.
4. Stage 4 — Run a clean twin, inject one smooth guarded disturbance, and hand control back.
5. Stage 5 — Audit physical validity and classify each rollout into one of four outcomes.
6. Stage 6 — Trim to re-convergence plus one action chunk, run Stage 5's clip-quality checks, render accepted clips, and pack by training windows.
:::

## Symbol Glossary

| Symbol | Meaning |
| --- | --- |
| clean twin | Undisturbed rollout from the identical scene reset |
| $\phi,\; \Phi_{\text{enabled}}$ | Task phase; set of phases with at least one enabled control group |
| $g$ | Control group (disturbable motion subspace) |
| $s,\; K_\phi$ | Progress slice within a phase; slice count in phase $\phi$ |
| $\mathcal{Q},\; S_g(\mathcal{Q})$ | Current scene geometry; object reference scale for group $g$ |
| $\alpha_{g,\phi},\; c_{g,\phi}$ | Geometry multiplier and configured ceiling |
| $\Delta_{\text{nom}},\; \Delta_{\text{eff}}$ | Stage 1 nominal cap and Stage 2 validated effective cap |
| $\lambda_{g,\phi}$ | Validated cap fraction in $[0, 1]$ (zero disables the pair) |
| $\eta(\phi, s),\; P(\phi, s)$ | Open-loop sensitivity score and calibrated slice sampling probability |
| $H,\; H',\; u,\; \psi(u)$ | Planned horizon, frozen lookahead steps ($\le H$), progress $j/H'$, and smoothstep ramp |
| $\Delta_{g,\max}$ | Peak disturbance vector for group $g$ |
| $k_{\text{start}},\; k_{\text{end}}$ | Disturbance onset and handoff back to the reactive expert |
| $T,\; N$ | Action count in the full rollout; in a packed episode or clip |
| $t_{\text{reconv}},\; t_{\text{trim}}$ | Re-convergence step (or fallback); exclusive clip end |
| $H_{\text{chunk}},\; W(N),\; Q(\phi)$ | Action-chunk horizon; valid training windows; per-phase recovery window quota |
| $W_0,\; \rho$ | Nominal-only baseline window budget; target recovery share |

## Core Equations

### Stages 1–2 · How Big a Mistake Can Be

Length and aperture limits scale with object size up to a configured ceiling. Stage 2 reduces limits only when repeated injection violations or combined stress tests warrant it.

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

Most disturbances target fragile slices where small errors cause failure, while a uniform floor keeps every enabled phase in play.

:::equation 80/20 Sensitivity Blend
P(\phi, s) = 0.80 \cdot \frac{\eta(\phi, s)}{\sum_{\phi', s'} \eta(\phi', s')} + 0.20 \cdot \frac{1}{|\Phi_{\text{enabled}}| \cdot K_\phi}
chips:
$\eta(\phi, s)$ | weights failures under smaller errors more heavily
$0.20$ term | split evenly across enabled phases, then across slices (if all $\eta = 0$, the $0.80$ term falls back to uniform across slices)
:::

### Stage 4 · How a Disturbance Unfolds

A smooth cubic curve eases the offset up to its peak, then hands control straight back to the expert with no ramp-back.

:::equation Smoothstep Displacement
\Delta_g(u) = \psi(u)\,\Delta_{g,\max}, \qquad \psi(u) = 3u^2 - 2u^3, \qquad u = j / H'
chips:
$u \in [0, 1]$ | progress $j/H'$ ($j = 1, \dots, H'$) through the frozen lookahead steps (early stops end below peak)
$\Delta_{g,\max}$ | peak offset vector: sampled fraction × tightest $\Delta_{\text{eff}}$ along a random direction
:::

### Stages 5–6 · What Gets Kept and Packed

Physically valid recoveries are trimmed to active recovery plus one extra action chunk, and datasets balance valid training windows under per-phase quotas.

:::equation Recovery Trim Window & Valid Training Windows
t_{\text{trim}} = \min\!\big(T,\; t_{\text{reconv}} + H_{\text{chunk}}\big), \qquad
W(N) = \max\!\big(0,\; N - H_{\text{chunk}}\big)
chips:
$t_{\text{reconv}}$ | first sustained re-convergence (or terminal entry / episode end)
$-H_{\text{chunk}}$ | leaves room for a full chunk strictly after each start index
:::

Packing targets the nominal-only baseline's total window budget $W_0$, splits it by recovery share $\rho$, assigns recovery windows across phase quotas $Q(\phi)$ derived from $P(\phi, s)$, and fills any remaining shortfall from phases with the lowest fill ratio.
