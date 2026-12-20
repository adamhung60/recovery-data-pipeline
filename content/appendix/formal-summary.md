---
title: Notation & Formal Summary
eyebrow: Appendix
subtitle: Complete symbol glossary, consolidated equations, and end-to-end pipeline pseudocode gathered on one reference page.
---

## Symbol Glossary

| Symbol | Meaning |
| --- | --- |
| $\phi \in \Phi_{\text{enabled}}$ | Calibrated phase with at least one enabled control group ($\lambda_{g,\phi} > 0$) |
| $\Phi_{\text{scene}} \subseteq \Phi_{\text{enabled}}$ | Enabled phases reached by a specific scene's clean twin |
| $g \in \mathcal{C}_\phi$ | Enabled control group in phase $\phi$ |
| $\mathcal{Q},\; S_g(\mathcal{Q})$ | Live scene geometry and geometric reference scale for length/aperture group $g$ |
| $\alpha_{g,\phi},\; c_{g,\phi}$ | Group/phase geometric multiplier and configured group/phase ceiling (within shared physical ceilings) |
| $\Delta_{\text{nom}},\; \Delta_{\text{eff}}$ | Stage 1 nominal cap and Stage 2 validated effective cap ($\Delta_{\text{eff}} = \lambda_{g,\phi}\Delta_{\text{nom}}$) |
| $\sigma \in \{0.25, 0.50, 0.75, 1.00\}$ | Stage 2 single-group matched ladder severity rung ($\sigma_{\text{prev}}$ is preceding rung, $0$ before $0.25$) |
| $n_\sigma,\; I_\sigma$ | Applied trials and injection-window physical violations at ladder rung $\sigma$ |
| $n_{\text{stress}},\; I_{\text{stress}},\; C$ | Applied trials, injection-window violations, and clean recoveries during Stage 2 combined-group stress |
| $\lambda_{g,\phi} \in [0, 1]$ | Stage 2 validated cap fraction ($\lambda = 0$ disables the pair; $\lambda > 0$ retains it) |
| $A(o),\; R_\phi$ | Consecutive allowed steps from candidate onset $o$ and runway requirement $\min(6, \max_o A(o))$ |
| $m_\phi,\; n_{\text{valid}},\; K_\phi$ | Median valid-onset count across scenes visiting $\phi$, per-scene valid-onset count, and slice count $K_\phi \in \{1,\dots,5\}$ (displayed 1-indexed) |
| $s,\; t_0,\; \theta,\; e,\; b,\; a(t)$ | Progress slice index, Stage 3 probe onset, random planar direction, clean phase exclusive end, hold-end $\max(t_0 + 8, e)$, and open-loop envelope |
| $\psi(u)$ | Cubic smoothstep function $3u^2 - 2u^3$ |
| $\mathcal{D},\; r(\phi, s, \delta)$ | Positive probe grid $\{2,4,6,10,15,22\}\text{ mm}$ (excluding $0.0\text{ mm}$) and open-loop failure rate |
| $\eta(\phi, s),\; P(\phi, s),\; P_{\text{scene}}(\phi, s)$ | Weighted sensitivity score, 80/20 calibrated slice probability, and scene-renormalized probability |
| $W_{\text{target}},\; Q_{\text{collect}}(\phi)$ | Optional collection window target and per-phase collection quota $\lceil W_{\text{target}} p_\phi \rceil$ |
| $\xi_g,\; f_{\min},\; p,\; f_g$ | Uniform draw $\mathrm{Uniform}[0,1)$, floor ($0.05$), power ($1.3$), and sampled magnitude fraction |
| $m_{g,\text{req}},\; m_g,\; m_{g,\text{peak}}$ | Onset-phase validated cap $\Delta_{\text{eff}}(g,\phi_{\text{onset}};\mathcal{Q})$, onset request $f_g m_{g,\text{req}}$, and lookahead-bounded peak magnitude |
| $d_{\text{trans}},\; d_{\text{rot}},\; d_{\text{fine}}$ | Combined translation/rotation request norms and max fine-motion request ($0$ when absent) |
| $H_{\min},\; H_{\max},\; H_{\text{base}}$ | Horizon bounds ($[4, 12]$ steps) and inclusive discrete uniform base window ($\{4,\dots,8\}$) |
| $H,\; H',\; L_{\text{inj}}$ | Requested horizon, retained clean lookahead length, and executed disturbance steps ($L_{\text{inj}} \le H' \le H$) |
| $j,\; u_j,\; \mathcal{L}_g$ | Local window step $j \in \{1,\dots,H'\}$, progress $u_j = j/H'$, and retained lookahead phases allowing group $g$ |
| $\hat{\mathbf{d}}_g,\; G_g,\; \Delta_{g,\max}$ | Sampled unit direction, max mapped physical-target norm, and channel peak displacement vector |
| $k_{\text{start}},\; k_{\text{end}},\; T$ | Collection onset index, handoff index ($k_{\text{end}} = k_{\text{start}} + L_{\text{inj}}$), and full rollout action count |
| $\tau,\; \tau_0,\; d_{\text{EE}},\; d_{\text{obj}},\; \theta_{\text{EE}}$ | Clean-twin state index, candidate start $\max(0, k_{\text{start}} - 4)$, and end-effector/object pose distances |
| $t_{\text{lastBT}},\; t_{\text{reconv}},\; t_{\text{trim}},\; L_{\text{clip}}$ | Last pre-terminal backtrack action, re-convergence step, trim end $\min(T, t_{\text{reconv}} + H_{\text{chunk}})$, and kept action count $t_{\text{trim}} - k_{\text{end}}$ |
| $H_{\text{chunk}},\; N,\; W(N)$ | Chunk horizon ($8$ steps), episode/clip real action count, and valid dataset window count $\max(0, N - H_{\text{chunk}})$ |
| $W_0,\; \rho,\; R_{\text{target}},\; W_{\text{nom,target}},\; W_{\text{nom,actual}},\; R$ | Baseline nominal windows, target recovery share, target recovery/nominal windows, achieved nominal windows, and remaining recovery budget $W_0 - W_{\text{nom,actual}}$ |
| $p_\phi,\; Q(\phi)$ | Rolled-up normalized phase probability and packing phase window quota $\mathrm{round}(R \cdot p_\phi)$ |

## Consolidated Equations

### 1. Geometry-Relative Nominal & Validated Cap (Stages 1–2)

:::equation Validated Effective Cap
\Delta_{\text{nom}}(g, \phi; \mathcal{Q}) =
\begin{cases}
\min\!\big(c_{g,\phi},\; \alpha_{g,\phi}\, S_g(\mathcal{Q})\big), & \text{geometry-scaled} \\
c_{g,\phi}, & \text{fixed angular/jaw}
\end{cases}
\qquad
\Delta_{\text{eff}}(g, \phi; \mathcal{Q}) = \lambda_{g,\phi} \cdot \Delta_{\text{nom}}(g, \phi; \mathcal{Q})
chips:
$c_{g,\phi}$ | configured group/phase ceiling (within shared physical ceilings)
$S_g(\mathcal{Q})$ | live geometric reference scale
$\lambda_{g,\phi} \in [0, 1]$ | Stage 2 validated fraction
:::

### 2. Ladder Rule & Combined-Group Stress Step-Down (Stage 2)

:::equation Single-Group Ladder & Combined Stress Update
\lambda_{g,\phi} = \min\!\Big(\{1\} \cup \big\{\sigma_{\text{prev}} \mid I_\sigma \ge 2 \land 3 I_\sigma \ge n_\sigma\big\}\Big), \qquad
\lambda_{g,\phi} \leftarrow \mathrm{round}\!\Big(\max\!\big(0.25,\; 0.75\cdot\lambda_{g,\phi}\big),\; 3\Big)
chips:
$\sigma_{\text{prev}}$ | preceding ladder rung ($0$ before $0.25$)
$n_{\text{stress}}, I_{\text{stress}}, C$ | stress review flags $(n_{\text{stress}}=0) \lor (I_{\text{stress}}\ge 2 \land 3I_{\text{stress}}\ge n_{\text{stress}}) \lor (n_{\text{stress}}\ge 4 \land C=0)$
:::

### 3. Open-Loop Sensitivity & 80/20 Slice Distribution (Stage 3)

:::equation Weighted Sensitivity & 80/20 Blend
\eta(\phi, s) = \frac{\sum_{\delta \in \mathcal{D}} \delta^{-0.75}\, r(\phi, s, \delta)}{\sum_{\delta \in \mathcal{D}} \delta^{-0.75}}, \qquad
P(\phi, s) = 0.80 \cdot \frac{\eta(\phi, s)}{\sum_{\phi', s'} \eta(\phi', s')} + 0.20 \cdot \frac{1}{|\Phi_{\text{enabled}}| \cdot K_\phi}
chips:
$\mathcal{D}$ | $\{2, 4, 6, 10, 15, 22\}\text{ mm}$ (excludes $0.0\text{ mm}$ sanity probe)
$\Phi_{\text{enabled}}, K_\phi$ | enabled phases and slice counts (80% term falls back to uniform across slices if $\sum \eta \le 10^{-9}$)
:::

### 4. Magnitude Draw, Horizon & Smoothstep Displacement (Stage 4)

:::equation Disturbance Realization
f_g = f_{\min} + (1 - f_{\min})\, \xi_g^{p}, \qquad
m_{g,\text{peak}} = f_g \min\!\Big(m_{g,\text{req}},\; \min_{\phi \in \mathcal{L}_g} \Delta_{\text{eff}}(g, \phi; \mathcal{Q})\Big), \qquad
\Delta_g(j) = \psi(u_j)\, \frac{m_{g,\text{peak}}}{\max(1, G_g)}\, \hat{\mathbf{d}}_g
chips:
$\xi_g \sim \mathrm{Uniform}[0,1)$ | independent draw ($f_{\min}=0.05$, $p=1.3$)
$u_j = j / H'$ | normalized progress ($j \in \{1,\dots,H'\}$, $\psi(u) = 3u^2 - 2u^3$)
:::

:::equation Requested Horizon Budget
H = \min\!\Bigg(H_{\max},\; H_{\text{base}} + \left\lceil \max\!\left(\frac{d_{\text{trans}}}{3\,\text{mm}},\; \frac{d_{\text{rot}}}{1^\circ},\; \frac{d_{\text{fine}}}{1\,\text{mm}}\right) \right\rceil \Bigg)
chips:
$H_{\text{base}}$ | discrete uniform integer in $\{4,\dots,8\}$
$H_{\max} = 12$ | 0.75 s maximum planned disturbance at 16 Hz
:::

### 5. Clean-Twin Trimming, Valid Windows & Packing Quotas (Stage 6)

:::equation Trimming, Window Count & Packing Quotas
t_{\text{trim}} = \min\!\big(T,\; t_{\text{reconv}} + H_{\text{chunk}}\big), \qquad
W(N) = \max\!\big(0,\; N - H_{\text{chunk}}\big), \qquad
Q(\phi) = \mathrm{round}(R \cdot p_\phi)
chips:
$[k_{\text{end}}, t_{\text{trim}})$ | kept actions (length $L_{\text{clip}}$); states span $[k_{\text{end}}, t_{\text{trim}}]$ ($L_{\text{clip}}+1$ frames)
$R$ | remaining recovery window budget $W_0 - W_{\text{nom,actual}}$
:::

## End-to-End Pipeline Algorithm

*(Note on naming: Stages 2 and 3 in this six-stage breakdown correspond to Calibration Part A—cap validation—and Calibration Part B—open-loop sensitivity—executed in one unified offline calibration pass.)*

:::pseudocode Full Six-Stage Recovery Data Pipeline
TASK DESIGN (once per task):
1. Stage 1 — Build one 16 Hz phase-structured reactive expert (at most 1 backtrack)
   and disjoint geometry-relative control groups.

OFFLINE CALIBRATION (once per task):
2. Stage 2 (Calibration Part A) — Collect passing clean pool; log uncovered active phases
   (>=4 median steps). Run single-group matched ladder probes (25%, 50%, 75%, 100%); shrink
   only on repeated injection-window violations (I_sigma >= 2 and 3*I_sigma >= n_sigma).
   Run combined-group stress checks; step down flagged phases x0.75 (floor 0.25, rounded to
   3 decimals) for up to 3 rounds (continuing retests at the floor until cleared or done).
3. Stage 3 (Calibration Part B) — Compute runway-safe onsets and slice counts K_phi. Verify
   0.0 mm replay sanity on the first clean scene. Run phase-exit-hold open-loop XY probes
   across D = {2, 4, 6, 10, 15, 22} mm; compute 80/20 slice distribution P(phi, s).

ONLINE COLLECTION (per spatial reset, headless):
4. Run undisturbed clean twin -> verify success with 0 backtracks.
5. Stage 4 — Sample (phi, s) from P_scene (optionally restricted to under-filled collection-quota
   phases Q_collect), control groups (80% compound / 20% isolated), magnitude fractions f_g,
   runway-safe onset k_start, and onset-based horizon H. Snapshot -> fork clean lookahead
   (H' <= H) -> restore -> freeze smoothstep queue -> execute live with boundary clamping,
   soft online guards, and hard safety stops -> hand off immediately at k_end (no ramp-back).
6. Stage 5 (Rollout Audit) — Run deterministic actuator replay validation (<= 1e-9) and
   the full physical/kinematic audit (contact loads, penetration, collisions, workspace,
   smoothness); if an applied rollout fails the full audit, conditionally re-audit the
   injection window to populate injection-window violation reasons. Then assign canonical
   outcome classification with Onset skipped taking precedence whenever applied is false.
   Physically valid failures may enter optional world-model splits; recovered rollouts advance.
7. Stage 6 (Trim) & Stage 5 (Clip Guards) — Compute clean-twin re-convergence t_reconv and
   trim interval [k_end, t_trim). Apply all five clip-level guards (stub, min windows, terminal
   handoff, 20-step stall, >64-step slow recovery). Render RGB over kept states [k_end, t_trim]
   by loading each recorded full simulator joint-position vector into fresh MuJoCo data and
   calling mj_forward.

OFFLINE SPLIT PACKING (per dataset split):
8. Stage 6 (Pack) — Select whole nominal episodes nearest W_nom,target; admit whole trimmed
   recovery clips against per-phase window quotas Q(phi) with a fill-ratio overflow pass
   asserting >= floor(0.995 * R) recovery windows; encode visual latents and emit split manifest.
:::
