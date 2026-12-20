---
title: Notation & Formal Summary
eyebrow: Appendix
subtitle: A consolidated reference of symbols, core methodological equations, end-to-end pseudocode, and data-eligibility rules.
---

## Symbol Glossary

| Symbol | Meaning |
| --- | --- |
| $\phi \in \Phi$ | Active task phase in the reactive expert's state machine |
| $g \in \mathcal{G}_\phi$ | Eligible control group in phase $\phi$ |
| $S_g(\mathcal{G})$ | Live scene geometric reference scale for control group $g$ |
| $\lambda_{g,\phi} \in (0, 1]$ | Stage 2 validated limit fraction for group $g$ in phase $\phi$ |
| $H$ | Planned disturbance horizon (in 16 Hz control steps) |
| $L \le H$ | Actual executed disturbance steps before handoff or early guard exit |
| $k_{\text{start}}, k_{\text{end}}$ | Disturbance onset step and handoff step ($k_{\text{end}} = k_{\text{start}} + L$) |
| $t_{\text{reconv}}$ | First sustained clean-twin re-convergence step (or terminal phase entry) |
| $H_{\text{chunk}}$ | Action chunk horizon used for tail buffering and valid window counting |

## Consolidated Equations

### Geometry-Relative Validated Bound

$$
\Delta_{\text{eff}}(g, \phi; \mathcal{G}) = \lambda_{g,\phi} \cdot \min\!\Big(c_{\text{phys}}(g),\; \alpha_{g,\phi}\, S_g(\mathcal{G})\Big)
$$

### Sensitivity-Weighted 80/20 Slice Sampling

$$
\bar{f}(\phi, s) = \frac{\sum_{\delta \in \mathcal{D}} \delta^{-0.75}\, r(\phi, s, \delta)}{\sum_{\delta \in \mathcal{D}} \delta^{-0.75}}, \qquad
P(\phi, s) = 0.80 \cdot \frac{\bar{f}(\phi, s)}{\sum_{\phi', s'} \bar{f}(\phi', s')} + 0.20 \cdot \frac{1}{|\Phi| \cdot K_\phi}
$$

### Magnitude Draw & Smoothstep Injection

$$
f_g = f_{\min} + (1 - f_{\min})\, u^{p}, \qquad \Delta_g(k) = \big(3(k/H)^2 - 2(k/H)^3\big)\, \Delta_{g,\max}
$$

### Clean-Twin Trim Interval & Valid Chunk Windows

$$
t_{\text{trim}} = \min\!\big(T,\; t_{\text{reconv}} + H_{\text{chunk}}\big), \qquad W(L) = \max\!\big(0,\; L - H_{\text{chunk}}\big)
$$

## End-to-End Pipeline Summary

:::pseudocode Full Recovery Data Pipeline
1. Define reactive expert phases and geometry-relative control groups per task.
2. Validate single-group caps via matched ladder probes; step down multi-group joint stress violations.
3. Measure phase-exit-hold open-loop failure sensitivity per progress slice; compute 80/20 slice weights.
4. For each collection reset:
   a. Run headless clean nominal twin -> phase durations + clean twin trajectory.
   b. Sample (phase, slice), control groups, downward-biased magnitudes, and duration H.
   c. Snapshot at onset -> fork clean open-loop reference -> restore -> apply smoothstep offsets -> run live with guards.
   d. Resume reactive expert immediately at handoff k_end with at most one backtrack.
   e. Audit full trajectory (task pass, contact loads, kinematics, replay, stall, recovery speed).
   f. Trim strictly to [k_end, min(T, t_reconv + H_chunk)] and render visual frames only for kept steps.
5. Pack window-matched nominal + trimmed recovery datasets respecting per-phase window quotas.
:::
