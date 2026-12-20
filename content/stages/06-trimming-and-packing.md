---
title: 6. Clean-Twin Trimming & Dataset Packing
eyebrow: Stage 6 · Data Finalization
subtitle: Isolating active recovery via clean-twin re-convergence, rendering kept frames from recorded simulator states, and packing window-matched datasets under per-phase quotas.
---

## Why Trim Both Prefix and Suffix?

Even after passing Stage 5's physical audit, a raw disturbed rollout is inefficient for imitation training:

- The **prefix** $[0, k_{\text{start}})$ duplicates an ordinary nominal rollout.
- The **disturbance window** $[k_{\text{start}}, k_{\text{end}})$ contains open-loop perturbed actions that must never be imitated.
- The **long post-recovery suffix** repeats routine nominal completion (such as opening the gripper and withdrawing into free space).

Trimming both prefix and suffix produces a dense **pure recovery clip** containing zero disturbed actions while keeping only a compact chunk-horizon tail past re-convergence. During collection, rollouts run completely headless and record the full simulator joint-position vector (`qpos`) at every step; expensive visual rendering then runs **exclusively over the kept state interval** $[k_{\text{end}}, t_{\text{trim}}]$ by loading each recorded full simulator joint-position vector into fresh MuJoCo data, running forward kinematics (`mj_forward`), and rendering the fixed camera frame.

## Clean-Twin Re-Convergence Trimming

Because collection already ran the same-scene **clean twin** in Stage 4, we have a reference trajectory for how the undisturbed episode behaves on that exact spatial reset.

Trimming starts at handoff $k_{\text{end}}$. Define the **handoff phase** as the phase of the first post-handoff action ($k_{\text{end}}$), and let $\tau$ index candidate clean-twin states restricted to $\tau \ge \tau_0 = \max(0, k_{\text{start}} - 4)$ so recovery states cannot match an unrelated earlier visit. Scanning forward from state $t = k_{\text{end}} + 4$ through the earlier of episode end $T$ and first post-handoff terminal phase entry—and **excluding every state $t \le t_{\text{lastBT}}$ or immediately following a backtracking action** (where $t_{\text{lastBT}}$ is the last pre-terminal backtrack action, resetting streaks so active backtracks are never cut short)—the trimmer tracks two independent consecutive-step counters (at state $t$, the active phase is the phase of action $t - 1$):

1. **Full-pose re-convergence (`reconverged`):** select the nearest clean-twin state minimizing the composite metric $d_{\text{EE}}(t, \tau) + d_{\text{obj}}(t, \tau) + 0.05\,\theta_{\text{EE}}(t, \tau)$ (in metres and radians; no monotonic index or phase-label constraint). Passes when $d_{\text{EE}} \le 4\text{ mm}$, $d_{\text{obj}} \le 3\text{ mm}$, and $\theta_{\text{EE}} \le 3^\circ$ for **three consecutive steps**, recording the third qualifying step as $t_{\text{reconv}}$.
2. **Post-handoff object-only re-convergence (`reconverged_obj`):** independently select the nearest clean-twin state minimizing object position error $d_{\text{obj}}(t, \tau)$. Once the phase of action $t - 1$ differs from the handoff phase **and** the object is active (it moved $\ge 3\text{ mm}$ from its handoff position, or started $> 3\text{ mm}$ from its composite nearest-twin match at handoff), passes when $d_{\text{obj}} \le 3\text{ mm}$ and object local Z-axis tilt $\le 4^\circ$ (invariant to axial spin) for **three consecutive steps**. This handles valid recoveries that leave a small permanent in-hand grasp shift.

The first counter to reach three consecutive qualifying steps stops the search; if both complete on the exact same step, full-pose re-convergence takes priority. If neither pose streak completes before entering a post-task terminal phase or reaching episode end $T$, $t_{\text{reconv}}$ falls back to terminal entry (`terminal_phase`) or $T$ (`episode_end`).

A fixed **chunk-horizon tail buffer** $H_{\text{chunk}} = 8$ steps is appended past $t_{\text{reconv}}$ so the final active recovery actions remain covered by complete training chunks:

:::equation Clean-Twin Trim Boundaries (Actions vs. States)
t_{\text{trim}} = \min\!\big(T,\; t_{\text{reconv}} + H_{\text{chunk}}\big), \qquad
\text{kept actions} = [k_{\text{end}},\; t_{\text{trim}}), \qquad
\text{kept states} = [k_{\text{end}},\; t_{\text{trim}}]
chips:
$k_{\text{end}}$ | handoff index (zero disturbed actions retained)
$t_{\text{reconv}}$ | third consecutive re-convergence step (or fallback)
$H_{\text{chunk}} = 8$ | deliberate tail buffer past re-convergence
$L_{\text{clip}} = t_{\text{trim}} - k_{\text{end}}$ | kept action count ($L_{\text{clip}} + 1$ states/frames)
:::

:::video-sync assets/data/stage6_round_insert_trim.json Flagship Round Peg-in-Hole disturbed rollout alongside its final trimmed clip: 18 kept actions over [87, 105) and 19 kept states over [87, 105], from a rollout with T = 133 executed actions (134 rendered state frames, indexed 0–133).
:::

The empirical distance trace below plots nearest clean-twin end-effector and object distance for this flagship episode, showing divergence across $[75, 87)$, rim-catch lift-and-realign recovery through $t_{\text{reconv}} = 97$, the 8-step tail buffer through $t_{\text{trim}} = 105$, and the discarded nominal suffix.

:::diagram assets/diagrams/stage6-round-insert-reconv.svg Real clean-twin end-effector and object distance trace for the flagship Round Peg-in-Hole episode (18 kept actions out of 133), illustrating the discarded prefix, discarded disturbance window, kept recovery segment, 8-step tail buffer, and discarded suffix.
:::

## Window-Matched Packing & Per-Phase Quotas

Downstream chunk-prediction datasets index valid start positions strictly over $i < N - H_{\text{chunk}}$ (requiring $N \ge H_{\text{chunk}} + 1$), so an episode or clip with $N$ real actions contributes:

:::equation Valid Training Windows per Episode or Clip
W(N) = \max\!\big(0,\; N - H_{\text{chunk}}\big)
chips:
$N$ | real action count in the episode or trimmed clip
$H_{\text{chunk}} = 8$ | training action chunk length
$W(N)$ | count of valid chunk start indices ($0$ for $N \le 8$, $1$ for $N = 9$)
:::

*(Note: this dataset convention—strictly requiring $i < N - H_{\text{chunk}}$—differs by one from the conventional $N - H + 1$ diagnostic chunk count.)*

Because trimmed recovery clips are much shorter than full nominal episodes, mixing by *episode count* would severely under-represent recovery training windows. Instead, offline split packing targets the nominal baseline's total window budget $W_0 = \sum_i W(N_i)$ across whole episodes and whole clips:

1. Compute target recovery windows $R_{\text{target}} = \mathrm{round}(\rho\, W_0)$ and nominal target $W_{\text{nom,target}} = W_0 - R_{\text{target}}$ (for target recovery share $\rho$, e.g., $0.50$).
2. Take clean nominal demonstrations in fixed order until choosing the nearest whole-episode count to $W_{\text{nom,target}}$ (preferring the shorter prefix on a tie), yielding actual nominal windows $W_{\text{nom,actual}}$ and remaining recovery budget $R = W_0 - W_{\text{nom,actual}}$.
3. Roll up Stage 3's calibrated slice probabilities into normalized per-phase probabilities $p_\phi$ and compute per-phase window quotas $Q(\phi) = \mathrm{round}(R \cdot p_\phi)$.
4. Scan collected trimmed clips in deterministic collection-slot order, counting each clip toward its **onset phase** $\phi_{\text{onset}}$ whenever that phase is below $Q(\phi)$ and cumulative recovery windows are below $R$. Because whole clips are checked *before* admission, the first pass can overshoot a phase quota by at most one clip.
5. If cumulative recovery windows remain short of $R$ after the first pass, every remaining positive-window leftover belongs to a phase that has already reached its quota $Q(\phi)$. A single overflow pass sorts those leftovers once by their phase's current fill ratio (lowest fill ratios first) and admits whole clips until reaching $R$, which can add multiple clips beyond an already satisfied phase quota. Packing asserts at least $\lfloor 0.995 R \rfloor$ recovery windows are packed and records achieved totals and shares in the split manifest.

Enforcing per-phase **window** quotas prevents phases with longer average recoveries from crowding out short, high-sensitivity contact bottlenecks.

:::diagram assets/diagrams/stage6-window-packing.svg Whole-episode and whole-clip window-matched packing combining nominal demonstrations and trimmed recovery clips under Stage 3's per-phase window quotas.
:::

## Output Dataset Contract

During collection, raw clip archives store the full simulator joint-position vector (used strictly for offline rendering and reproducibility) alongside extracted **robot-only proprioception**, post-IK executed actions, contact wrenches, spatial/asset seeds, an all-`False` disturbance mask, and rendered RGB frames over $[k_{\text{end}}, t_{\text{trim}}]$.

During offline packing, RGB frames are encoded into visual latents and per-step arrays are padded by one final row so every frame-aligned tensor shares length $N + 1$ per episode (with padded final action/wrench rows excluded when computing normalization statistics). Packed training proprioception copies strictly the robot-only field—no object pose enters policy observations:

| Packed Field | Per-Episode Shape ($N$ real actions) | Description |
| --- | --- | --- |
| **Visual latents** | $(N + 1,\; C_z,\; H_z,\; W_z)$ | Encoded from rendered RGB frames (e.g., `float16` VAE latents) |
| **Robot proprioception** | $(N + 1,\; d_q)$ | Robot-only joint positions (no object pose or privileged state) |
| **Executed actions** | $(N + 1,\; d_a)$ | $N$ post-IK actuator commands executed in MuJoCo + 1 padded final row |
| **Contact wrench** | $(N + 1,\; \dots)$ | MuJoCo simulator contact wrench telemetry (optional auxiliary signal, not a policy input) + 1 padded final row |
| **Disturbance mask** | $(N + 1,)$ boolean | Retained for schema compatibility with untrimmed/mixed loaders; all `False` on nominal and trimmed clips |
| **Auxiliary signals** | $(N + 1,\; \dots)$ | Clip-normalized progress ($0 \to 1$ across the clip) and 6D velocity channel (copied from baseline for nominal episodes, zero-filled for trimmed clips); archived as non-policy metadata, never fed as policy inputs |
| **Episode boundaries** | Scalar per episode | Stored separately as per-episode frame start indices, real action counts $N$, and split provenance |
