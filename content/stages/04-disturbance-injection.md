---
title: 4. Sampling & Open-Loop Disturbance Injection
eyebrow: Stage 4 · Rollout Mechanics
subtitle: Sampling a calibrated disturbance plan, forking a frozen clean reference at onset, applying a smoothstep displacement with online guards, and handing control back immediately.
---

## Sampling a Disturbance Plan

For each fresh scene reset, collection first runs the **clean twin** (an undisturbed rollout of the reactive expert from the identical initial state, required to pass with zero backtracks). The sampler then constructs one single-window disturbance plan in four steps:

1. **Choose `(phase, slice)`:** draw $(\phi_{\text{onset}}, s)$ from Stage 3's calibrated distribution renormalized over the scene's eligible phases $P_{\text{scene}}(\phi, s)$. During unrestricted collection, eligible phases are all enabled phases visited by the clean twin ($\Phi_{\text{scene}}$). When collecting toward a target window budget $W_{\text{target}}$, collection rolls up Stage 3's slice table into normalized per-phase probabilities $p_\phi = \sum_s P(\phi, s)$, computes per-phase quotas $Q_{\text{collect}}(\phi) = \lceil W_{\text{target}} p_\phi \rceil$, and restricts newly submitted resets to currently under-filled phases whenever that subset intersects $\Phi_{\text{scene}}$ nonemptily (falling back to $\Phi_{\text{scene}}$ otherwise).
2. **Compound-vs-isolated selection (80/20):** when multiple enabled control groups exist in $\phi_{\text{onset}}$, select **all enabled groups simultaneously** with probability $80\%$ (producing compound mistakes such as lateral + vertical + tilt error), or **one uniformly chosen isolated group** with probability $20\%$.
3. **Sample independent magnitude fractions:** each selected group $g$ draws an independent random fraction $f_g$ with a gentle downward bias favoring small-to-moderate errors while retaining full upper-bound coverage:

:::equation Downward-Biased Magnitude Draw
f_g = f_{\min} + (1 - f_{\min})\, \xi_g^{p}, \qquad \xi_g \sim \mathrm{Uniform}[0, 1)
chips:
$f_{\min} = 0.05$ | minimum fraction floor
$p = 1.3$ | downward bias (median $\approx 44\%$ of cap)
$\xi_g$ | independent draw per selected group $g$
:::

4. **Pick a runway-safe onset & requested horizon $H$:** compute the scene's runway-safe candidate onsets for the selected groups in $\phi_{\text{onset}}$, map slice $s$ to its fractional quantile bin, and sample one candidate onset uniformly. Let $m_{g,\text{req}} = \Delta_{\text{eff}}(g, \phi_{\text{onset}}; \mathcal{Q})$ be the group's validated onset-phase cap and $m_g = f_g\, m_{g,\text{req}}$ be its onset-phase requested magnitude. The **requested disturbance horizon $H$** is computed up front from these onset-phase requests (prior to any later lookahead cap reductions):

:::equation Requested Horizon Budget
H = \min\!\Bigg(H_{\max},\; H_{\text{base}} + \left\lceil \max\!\left(\frac{d_{\text{trans}}}{3\,\text{mm}},\; \frac{d_{\text{rot}}}{1^\circ},\; \frac{d_{\text{fine}}}{1\,\text{mm}}\right) \right\rceil \Bigg)
chips:
$H_{\text{base}}$ | discrete uniform integer in $[H_{\min}, \min(H_{\min}+4, H_{\max})]$ inclusive ($\{4,\dots,8\}$)
$d_{\text{trans}}$ | $\sqrt{\sum_{g \in \text{trans}} m_g^2}$ combined translation request norm ($0$ if none)
$d_{\text{rot}}$ | $\sqrt{\sum_{g \in \text{rot}} m_g^2}$ combined rotation request norm ($0$ if none)
$d_{\text{fine}}$ | $\max_{g \in \text{fine}} m_g$ largest fingertip or jaw request ($0$ if none)
$[H_{\min}, H_{\max}]$ | configured horizon range (4–12 steps; 0.25–0.75 s at 16 Hz)
:::

Because any positive request adds at least $\lceil \cdot \rceil \ge 1$ step to $H_{\text{base}} \in \{4, \dots, 8\}$, requested horizons fall in $[5, 12]$ steps, while the retained lookahead $H'$ and executed length $L_{\text{inj}}$ can be shorter ($L_{\text{inj}} \le H' \le H$).

## Snapshot, Fork, Restore, Freeze, Execute

Why not add perturbations directly to the reactive expert's live actions? Because the expert observes the drift on the very next step and commands an opposing correction. Instead, the rollout engine **freezes a short undisturbed pre-IK command reference** before perturbing it.

Why fork online at onset rather than reusing commands stored during the earlier clean twin? Forking makes the rollout engine **self-contained and causal**—it works identically on brand-new scenes without pre-recorded command buffers, triggering online when the target phase reaches its sampled step count without peeking ahead at future task outcomes. On deterministic resets, the forked reference matches the clean twin identically.

:::diagram assets/diagrams/stage4-fork-sequence.svg Snapshot-Fork-Restore-Freeze-Execute sequence. Freezing a short pre-IK reference from a discarded fork prevents the reactive expert from fighting the injected displacement during the override window.
:::

:::pseudocode Open-Loop Disturbance Injection
1. Run the reactive expert online on the live simulator until target phase phi_onset
   reaches its sampled onset step k_start (after computing the onset expert command c_0).
2. Snapshot complete simulator physics state, controller/action-history buffers,
   and internal expert memory.
3. Fork: reuse c_0 and step the exact same expert undisturbed for up to H steps,
   recording pre-IK commands c_0 ... c_{H'-1}, phase tags, and clean object-in-hand
   poses (the slip-guard reference) during rigid-grasp phases.
   Stop the fork early on: expert abort or completion, no selected group allowed, a
   joint-space override command, nonfinite or out-of-bounds physics, or episode step budget.
4. Restore the exact onset snapshot and discard the fork completely (zero side effects).
   (If H' = 0, no disturbance is applied and Stage 5 classifies the rollout as Onset skipped.)
5. For each selected group g, bound its peak magnitude m_{g,peak} against its strictest
   validated cap across the retained lookahead phases L_g where g is allowed, sample unit
   direction d_hat_g, and build the frozen disturbed command queue c̃_1 ... c̃_{H'}.
6. Execute the frozen queue step-by-step on the live simulator (j = 1 ... H'):
   - For j >= 2, tentatively update live expert memory from real observations (discarding
     its proposed action); restore memory and stop BEFORE executing if no selected group
     remains allowed, a backtrack/phase rewind occurs, or an allowed group's interpolated
     magnitude exceeds its live phase cap.
   - If live group eligibility differs from the fork's phase, rebuild the command from the
     frozen reference c_{j-1} using all currently allowed selected groups (clamping newly
     disallowed groups to zero, and re-enabling any selected group that becomes allowed again).
   - Solve IK from the live robot state and step MuJoCo physics.
   - Terminate the rollout immediately on hard safety violation; stop the override early
     (and hand off) if any soft online guard triggers.
7. Let L_inj <= H' be the number of disturbance actions executed, and k_end = k_start + L_inj.
   Clear the override immediately at k_end (no ramp-back). For every non-catastrophic
   applied injection, resume the live reactive expert to episode end; if executed actuator
   commands differed from the clean reference (skipped if the offset was fully absorbed),
   invoke the expert's optional task-specific handoff hook (with the last planned phase)
   to re-sync any cached grasp or waypoint preconditions to the live physical state.
:::

## Smoothstep Profile, Direction Sampling & Boundary Rules

After the fork returns $H' \le H$ retained lookahead steps, let $\mathcal{L}_g$ denote the set of retained lookahead phases where selected group $g$ is allowed. Each selected group computes its lookahead-bounded peak magnitude $m_{g,\text{peak}}$ and channel displacement vector $\Delta_{g,\max}$:

:::equation Peak Group Displacement & Smoothstep Curve
m_{g,\text{peak}} = f_g \cdot \min\!\Big(m_{g,\text{req}},\; \min_{\phi \in \mathcal{L}_g} \Delta_{\text{eff}}(g, \phi; \mathcal{Q})\Big), \qquad
\Delta_{g,\max} = \frac{m_{g,\text{peak}}}{\max(1, G_g)}\, \hat{\mathbf{d}}_g, \qquad
\Delta_g(j) = \psi(u_j)\, \Delta_{g,\max}
chips:
$m_{g,\text{req}}$ | onset-phase validated cap $\Delta_{\text{eff}}(g, \phi_{\text{onset}}; \mathcal{Q})$
$\mathcal{L}_g$ | retained lookahead phases allowing group $g$
$\hat{\mathbf{d}}_g$ | unit direction ($\pm 1$ for 1D; normalized Gaussian for multi-D)
$G_g$ | max mapped physical-target norm for $\hat{\mathbf{d}}_g$ (normalizes coupled finger groups)
$j \in \{1, \dots, H'\}$ | local window step ($u_j = j / H'$, $\psi(u) = 3u^2 - 2u^3$)
:::

The continuous cubic $\psi(u) = 3u^2 - 2u^3$ has zero derivative at both endpoints; discretely, step $j = 1$ applies a small positive coefficient $\psi(1/H') > 0$, and the final executed step reaches $\psi(L_{\text{inj}} / H')$—hitting full strength ($\psi = 1$) when the complete queue executes and stopping below $1$ whenever a guard or boundary ends injection early. In every non-catastrophic case, handoff occurs **immediately with no ramp-back**.

:::diagram assets/diagrams/stage4-profiles.svg Left: cubic smoothstep envelope $\psi(u)$ ramping to peak displacement with immediate handoff and no ramp-back (early stops hand off at $u = L_{\text{inj}}/H' < 1$). Right: downward-biased magnitude draw ($p = 1.3$) keeping moderate mistakes more common than full-cap extremes.
:::

Three coordinate and phase-boundary rules preserve physical realism across multi-group disturbances:

- **Coordinate frames:** tool and palm translations add in world coordinates; rotation vectors sum in world coordinates and left-multiply the nominal orientation matrix ($\mathbf{R}_{\text{dist}} = \mathbf{R}(\Delta\boldsymbol{\omega})\mathbf{R}_{\text{nom}}$, where $\mathbf{R}(\Delta\boldsymbol{\omega})$ is the rotation matrix of rotation vector $\Delta\boldsymbol{\omega}$); coupled fingertip offsets stay in palm-local coordinates; jaw offsets clip to physical jaw limits ($[0, 37]\text{ mm}$).
- **Per-group boundary clamping:** if a live phase transition makes one selected group disallowed while another selected group remains allowed (for example, vertical `Z` entering `close_grasp` alongside `XY`), the runner rebuilds that step's command from the frozen clean reference using all currently allowed selected groups—clamping disallowed groups instantaneously to zero while remaining groups continue across the boundary. An isolated single-group window ends immediately at a disallowed boundary.
- **Why live phase-cap stops can happen:** although $m_{g,\text{peak}}$ is pre-bounded against the *fork's* lookahead phases $\mathcal{L}_g$, physical contact during the override can push the live robot into a *different* phase with a tighter cap than the fork experienced. Checking $m_{g,\text{peak}}\, \psi(j/H') > \Delta_{\text{eff}}(g, \phi_{\text{live}}; \mathcal{Q}) + 10^{-12}$ catches that divergence before solving IK and hands control back safely.

## Hard Safety Stops vs. Soft Online Guards

During live execution of the override queue, the rollout engine distinguishes two classes of real-time checks (both evaluated immediately after each stepped physics action):

- **Hard safety terminations** (nonfinite physics, object out of workspace bounds, or step penetration $> 12\text{ mm}$) abort the **entire rollout immediately** and mark a safety violation.
- **Soft online guards** stop only the **disturbance override** and immediately hand control to the live reactive expert on the next step:
  1. **Contact-force guard:** mean per-pair contact force over a 16 Hz step exceeds **25 N**.
  2. **Penetration guard:** step interpenetration exceeds **2.5 mm**.
  3. **Forbidden-collision guard:** any disallowed robot-environment or self-collision occurs.
  4. **Rigid-grasp slip guard:** when **both** the matched clean lookahead phase and the live phase are declared rigid-grasp phases, live object-in-hand translation deviates by more than **3.5 mm** from the matched clean step ($\|\mathbf{R}_{\text{live}}^\top (\mathbf{p}_{\text{obj}} - \mathbf{p}_{\text{EE}})_{\text{live}} - \mathbf{R}_{\text{clean}}^\top (\mathbf{p}_{\text{obj}} - \mathbf{p}_{\text{EE}})_{\text{clean}}\|_2 > 3.5\text{ mm}$).

A soft guard stop never rejects an episode by itself—it limits further open-loop exposure and hands the resulting contact state to the expert to recover from. (The underlying contact event is still independently audited in Stage 5.)

## Running Example: Round Peg-in-Hole

Below, the same spatial reset of **Round Peg-in-Hole** runs side-by-side undisturbed and with an `align_above_bore` disturbance ($k_{\text{start}} = 75$, $k_{\text{end}} = 87$, $L_{\text{inj}} = 12$ steps). During the frozen smoothstep window, the peg drifts off-axis onto the bore rim (11.5 mm end-effector and 9.5 mm peg deviation at handoff). Immediately at handoff, the reactive expert detects the rim catch, executes a single `lift_for_realign` backtrack, re-centers above the bore, and completes insertion.

:::video-sync assets/data/stage4_round_insert_injection.json Side-by-side Round Peg-in-Hole clean twin vs. disturbed rollout. Click the phase bar to inspect onset, the smoothstep disturbance window, rim contact at handoff, and the lift-and-realign recovery.
:::
