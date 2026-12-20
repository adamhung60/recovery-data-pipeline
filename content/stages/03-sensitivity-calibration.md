---
title: 3. Open-Loop Sensitivity Calibration
eyebrow: Stage 3 · Calibration Part B
subtitle: Measuring where small perturbations cause task failure across progress slices and constructing an 80/20 sensitivity-blend sampling distribution.
---

## Why Uniform Time Sampling Wastes Data Budget

Even with validated caps from Stage 2, sampling disturbance onsets uniformly over time allocates most episodes to forgiving free-space motion. A peg-insertion rollout spends dozens of steps cruising above the table—where a 15 mm displacement rarely prevents success—and only brief spans descending onto the peg or aligning over the bore rim, where a 4 mm error determines the outcome.

Stage 3 maps **when small perturbations actually break the task**, producing a per-slice sampling distribution shared by Stage 4 collection and Stage 6 dataset packing.

## Runway-Safe Candidate Onsets & Progress Slicing

Starting a disturbance one step before a disallowed or terminal phase exit truncates the perturbation before meaningful state departure develops. Candidate onsets within an enabled phase $\phi \in \Phi_{\text{enabled}}$ are therefore drawn from the phase's **first contiguous visit** in a clean rollout and filtered for sufficient runway ahead.

For each candidate onset $o$ inside that first visit, let $A(o)$ count consecutive steps starting at $o$ (including subsequent phases) during which at least one applicable control group remains allowed. The required runway adapts gracefully on short phases:

:::equation Runway-Safe Onset Requirement
R_\phi = \min\!\big(6,\; \max_o A(o)\big), \qquad \text{keep } o \text{ iff } A(o) \ge R_\phi
chips:
$A(o)$ | consecutive allowed steps starting at candidate onset $o$
$R_\phi$ | minimum runway (6 steps, or maximum available on short phases)
:::

Across a fresh pool of passing calibration scenes (default 20 scenes, minimum 12), let $m_\phi$ be the integer median count of runway-safe onsets across scenes that visit phase $\phi$ (falling back to $1$ if no scene visits it). Each enabled phase is divided into $K_\phi \in \{1, \dots, 5\}$ progress slices:

:::equation Progress Slice Count
K_\phi = \min\!\Big(5,\; \max\!\big(1,\; \mathrm{round}(m_\phi / 5)\big)\Big)
chips:
$m_\phi$ | integer median runway-safe onset count across scenes visiting $\phi$
$K_\phi$ | slice count (roughly 1 slice per 5 steps, capped at 5)
:::

To transfer progress slices to **any new scene** whose runway-safe onset count $n_{\text{valid}}$ varies at collection time, the $n_{\text{valid}}$ sorted runway-safe onsets on that scene are mapped into $K_\phi$ contiguous fractional quantile bins $[\lfloor i\, n_{\text{valid}} / K_\phi \rfloor,\; \lfloor (i+1)\, n_{\text{valid}} / K_\phi \rfloor)$ for $i \in \{0, \dots, K_\phi - 1\}$. If a very short scene would leave a bin empty while valid onsets exist, that bin falls back to the nearest valid onset index (so onsets can repeat across adjacent bins on unusually short phases). Throughout prose and plots below, slices are displayed **1-indexed** ($1/K_\phi$ through $K_\phi/K_\phi$).

## Phase-Exit-Hold Open-Loop Probing

To isolate pure task fragility without conflating it with the reactive expert's closed-loop skill, calibration first records reactively generated clean command sequences, then replays perturbed versions **open-loop**:

1. Run the reactive expert undisturbed to capture clean rollouts along with per-step simulator snapshots and pre-IK commands.
2. For every scene, enabled phase $\phi$, and nonempty slice $s$, sample one candidate onset $t_0$ inside the slice and one random planar direction $\theta \sim \mathrm{Uniform}[0, 2\pi)$.
3. Restore the snapshot at $t_0$ and replay the clean pre-IK commands open-loop along both $\theta$ and its opposite $\theta + \pi$ across a standardized **positive millimeter error grid** $\mathcal{D} = \{2, 4, 6, 10, 15, 22\}\text{ mm}$.
4. Scale the planar `XY` offset using a **phase-exit-hold** smoothstep envelope: 6-step smoothstep ramp up, full-strength hold until the exclusive end $e$ of the clean phase's first contiguous visit (with at least a 2-step hold floor, so $b = \max(t_0 + 8, e)$), and 4-step smoothstep decay back onto the clean command sequence:

:::equation Phase-Exit-Hold Open-Loop Envelope
a(t) =
\begin{cases}
\psi\!\left(\frac{t - t_0 + 1}{6}\right), & t_0 \le t < t_0 + 6 \\[4pt]
1, & t_0 + 6 \le t < b \\[4pt]
\psi\!\left(1 - \frac{t - b + 1}{4}\right), & b \le t < b + 4 \\[4pt]
0, & \text{otherwise}
\end{cases}
\qquad \psi(u) = 3u^2 - 2u^3,\quad b = \max(t_0 + 8, e)
chips:
$t_0$ | sampled probe onset step
$e$ | exclusive end of the clean phase's first visit
$b$ | hold-end index ($\max(t_0 + 8, e)$)
$\psi(u)$ | cubic smoothstep function $3u^2 - 2u^3$
$a(t)$ | scalar envelope multiplying the planar `XY` offset
:::

Why does Stage 3 decay back onto the clean trajectory while Stage 4 explicitly forbids ramp-back? Because Stage 3 runs **open-loop** with no reactive expert taking over: decaying back tests whether holding the displacement through phase exit left an **irreversible physical consequence** (such as a missed grasp or jammed rim) even after commands return to nominal.

Using planar `XY` on a fixed millimeter grid $\mathcal{D}$ serves as a fast, uniform **spatial-sensitivity proxy** across all enabled phases (phases whose only enabled errors are non-`XY` still receive baseline sampling via the 20% uniform floor below). Note that this open-loop probe mechanism is separate from Stage 4's per-group phase clamping.

Each probe passes iff it avoids physical breakdown **and** satisfies a task-specific physical completion check (for example, full insertion checks on Round Peg-in-Hole, `thread_progress` on Hex Nut Threading, or final XY error $\le 4\text{ mm}$, absolute height error $\le 4\text{ mm}$, and tilt $\le 6^\circ$ on LEAP):

$$\text{passed} = (\neg\,\text{broken}) \;\land\; \text{physical\_probe\_pass}$$

where `broken` triggers immediately if physics becomes nonfinite, the object leaves workspace bounds, or step interpenetration exceeds **8 mm** (a coarse probe-safety cutoff distinct from Stage 4's 2.5 mm soft guard and Stage 5's 3.1 mm default admission ceiling).

:::callout invariant Zero-Offset Replay Sanity Check
Before running any nonzero grid level in $\mathcal{D}$, calibration runs a separate $0.0\text{ mm}$ sanity probe on the first accepted open-loop clean scene, testing the midpoint onset of every nonempty slice of every enabled phase present in that scene. Every $0.0\text{ mm}$ probe must preserve physical task success, confirming that snapshot restoration and open-loop replay do not corrupt task outcomes.
:::

## Weighted Failure Score & 80/20 Sensitivity Blend

A slice that already fails at 2–4 mm is far more fragile than one that fails only at 22 mm. Each slice $(\phi, s)$ aggregates its empirical failure-rate curve $r(\phi, s, \delta)$ across the positive grid $\mathcal{D}$ (strictly excluding $0.0\text{ mm}$) via an inverse-magnitude weighted score:

:::equation Inverse-Magnitude Weighted Sensitivity Score
\eta(\phi, s) = \frac{\sum_{\delta \in \mathcal{D}} \delta^{-0.75}\, r(\phi, s, \delta)}{\sum_{\delta \in \mathcal{D}} \delta^{-0.75}}
chips:
$\mathcal{D} = \{2, 4, 6, 10, 15, 22\}\text{ mm}$ | positive error grid (excludes $0.0\text{ mm}$)
$r(\phi, s, \delta)$ | empirical open-loop failure rate at offset $\delta$
$\delta^{-0.75}$ | heavier weight on small, realistic errors
:::

Purely sensitivity-proportional sampling would starve forgiving transport phases of recovery examples. The calibrated sampling probability $P(\phi, s)$ therefore blends **80% sensitivity-proportional focus** with a **20% uniform diversity floor** split evenly across all enabled phases $\Phi_{\text{enabled}}$ and evenly across each phase's $K_\phi$ slices:

:::equation 80/20 Sensitivity-Blend Slice Distribution
P(\phi, s) = 0.80 \cdot \frac{\eta(\phi, s)}{\sum_{\phi' \in \Phi_{\text{enabled}}} \sum_{s'} \eta(\phi', s')} + 0.20 \cdot \frac{1}{|\Phi_{\text{enabled}}| \cdot K_\phi}
chips:
$\Phi_{\text{enabled}}$ | set of calibrated enabled phases
$K_\phi$ | slice count in phase $\phi$
$0.80 / 0.20$ | sensitivity focus vs. uniform phase diversity floor
:::

If all sensitivity scores vanish ($\sum \eta \le 10^{-9}$), the **80% sensitivity component** falls back to uniform probability across all slices while the 20% phase-balanced diversity floor remains intact. Weighted scores are rounded to four decimal places before blending; final probabilities are rounded to five decimal places, normalized, and rounded again (so stored probabilities sum to approximately 1, e.g., $0.99999$). At collection time on a new scene whose clean twin visits $\Phi_{\text{scene}} \subseteq \Phi_{\text{enabled}}$ (or the nonempty intersection with currently under-filled collection-quota phases in Stage 4), probabilities renormalize over the eligible phase set:

$$P_{\text{scene}}(\phi, s) = \frac{P(\phi, s)}{\sum_{\phi' \in \Phi_{\text{scene}}} \sum_{s'} P(\phi', s')}$$

This calibrated slice table serves as the single source of truth for both Stage 4 onset sampling and Stage 6 per-phase recovery quotas. Note that the 20% floor guarantees positive sampling probability across every enabled phase, though realized counts in any finite dataset still reflect sampling and admission yield.

## Running Example: Round Peg-in-Hole

The chart below compares **Round Peg-in-Hole's** calibrated 80/20 sensitivity-blend allocation against uniform-time sampling across chronological progress slices (1-indexed). Uniform time spends heavy budget on `approach_above_part` and `lift_part` where small displacements almost never cause failure. Open-loop calibration automatically concentrates budget on the two physical bottlenecks—**grasp descent/closure** (`descend_to_grasp` slice 2 and `close_grasp` slice 1) and **bore rim alignment** (`align_above_bore` slices 1–2)—while preserving diversity-floor coverage throughout transit.

:::diagram assets/diagrams/stage3-round-insert-sensitivity.svg Real Round Peg-in-Hole phase-exit-hold sensitivity allocation across chronological progress slices compared against uniform-time sampling.
:::
