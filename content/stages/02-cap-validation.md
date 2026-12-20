---
title: 2. Cap Validation & Combined Stress
eyebrow: Stage 2 · Calibration Part A
subtitle: Verifying physical disturbance ceilings before data collection through matched single-group ladder probes and combined-group stress tests.
---

## Why Engineering Priors Need Physical Verification

The nominal bounds defined in Stage 1 are engineering priors, not guarantees under MuJoCo contact dynamics and inverse kinematics. An offset that looks reasonable on paper can wedge a peg into a fixture wall or saturate arm joints when combined with simultaneous tilt and vertical error.

Stage 2 tests every default-enabled `(phase, group)` pair in simulation to compute a validated cap fraction $\lambda_{g,\phi} \in [0, 1]$. Pairs with $\lambda_{g,\phi} > 0$ remain **enabled**; pairs reduced to $\lambda_{g,\phi} = 0$ are disabled.

:::equation Validated Effective Cap
\Delta_{\text{eff}}(g, \phi; \mathcal{Q}) = \lambda_{g,\phi} \cdot \Delta_{\text{nom}}(g, \phi; \mathcal{Q})
chips:
$\lambda_{g,\phi} \in [0, 1]$ | validated fraction ($\lambda > 0$ for enabled pairs)
$\Delta_{\text{nom}}$ | Stage 1 nominal cap
$\Delta_{\text{eff}}$ | verified upper bound used during sampling
:::

### Calibration Pool & Phase Coverage Warning

Calibration begins by collecting a pool of passing clean scenes (default 24 scenes, minimum 16; each succeeding with zero backtracks and passing the Stage 5 physical audit). When calibrating on a single fixed geometry, scenes vary only in spatial placement; under geometric variation, calibration draws from the task's scene distribution.

Before probing caps, an automatic **coverage check** scans all observed phases and logs a warning for any phase outside the terminal set whose integer median duration is at least 4 steps yet has zero default-enabled control groups. The check records these uncovered phases as a diagnostic warning rather than halting calibration.

## Single-Group Matched Ladder

For every default-enabled `(phase, group)` pair, calibration selects eight distinct probe scenes reaching phase $\phi$ and tests four ladder severity rungs $\sigma \in \{0.25, 0.50, 0.75, 1.00\}$ under **matched conditions**: the same scene, runway-safe onset (Stage 3), random direction seed, and **full-strength planned horizon** (the Stage 4 horizon computed at $\sigma = 1.00$ for that onset) are held constant across all four rungs so severity is the only variable.

At each rung $\sigma$, let $n_\sigma$ be the number of **applied trials** (trials where onset was reached and at least one disturbance action executed, including trials stopped early by an online guard) and let $I_\sigma$ be the number of applied trials with a **physical audit violation during the injection window** (Stage 5's physical and contact checks evaluated exclusively over $[k_{\text{start}}, k_{\text{end}})$). Zero applied trials at any rung raises an error.

A rung fails if repeated injection violations occur: $I_\sigma \ge 2$ **and** $3 I_\sigma \ge n_\sigma$ (at least two violations and at least one-third of applied trials). Letting $\sigma_{\text{prev}}$ denote the immediately preceding ladder rung (with $\sigma_{\text{prev}} = 0$ before $0.25$), the pair's initial validated fraction is:

:::equation Single-Group Ladder Selection Rule
\lambda_{g,\phi} = \min\!\Big(\{1\} \cup \big\{\sigma_{\text{prev}} \mid I_\sigma \ge 2 \;\land\; 3 I_\sigma \ge n_\sigma\big\}\Big)
chips:
$\sigma \in \{0.25, 0.50, 0.75, 1.00\}$ | tested severity rung
$n_\sigma$ | applied trials at rung $\sigma$
$I_\sigma$ | trials with injection-window physical violations
$\sigma_{\text{prev}}$ | preceding rung ($0$ if $0.25$ fails, disabling the pair)
:::

Notice two consequences of this rule:

- A single isolated violation ($I_\sigma = 1$) does not shrink the cap, so a retained $\lambda_{g,\phi} = 1$ may coincide with a single isolated injection fault without over-shrinking bounds.
- A pair disabled at $\sigma = 0.25$ receives $\lambda_{g,\phi} = 0$ and is excluded from downstream sampling.

:::callout invariant Single-Group Ladder Invariant: Physical Validity vs. Task Difficulty
In the single-group ladder, **only repeated physical violations during injection** can shrink a cap. Valid task failures after handoff, early online safety guards returning control to the expert, or hard-to-recover states never reduce a single-group bound. This prevents calibration from silently erasing difficult, high-value recovery states simply because the expert failed some attempts.
:::

:::diagram assets/diagrams/stage2-cap-ladder.svg Stage 2 cap validation: matched single-group ladder probing sets initial per-pair fractions, followed by combined-group stress checks with geometric step-down.
:::

## Combined-Group Stress Test & Step-Down

Passing isolated single-group probes does not guarantee that activating every enabled group simultaneously is physically manageable. In tight contact phases, simultaneous lateral, vertical, and rotational errors can compound into unrecoverable jamming.

For every phase with two or more enabled groups, calibration runs **combined-group stress trials** (default 8 distinct probe scenes per phase) activating all enabled groups simultaneously at $100\%$ of their current validated fractions $\lambda_{g,\phi}$. Let $n_{\text{stress}}$ be applied trials, $I_{\text{stress}}$ be trials with injection-window physical violations, and $C$ be **clean recoveries**—trials that succeed, pass Stage 5's full physical audit, and pass all five of Stage 5's clip-level recovery guards (with only the minimum-window threshold relaxed from 5 to 1).

A phase is flagged for review if any of three conditions holds:

:::equation Combined-Group Stress Review Condition
\text{review}(\phi) \;=\; (n_{\text{stress}} = 0) \;\lor\; (I_{\text{stress}} \ge 2 \land 3 I_{\text{stress}} \ge n_{\text{stress}}) \;\lor\; (n_{\text{stress}} \ge 4 \land C = 0)
chips:
$n_{\text{stress}}$ | applied combined-group trials in phase $\phi$
$I_{\text{stress}}$ | trials with injection-window physical violations
$C$ | physically valid recoveries passing all five clip guards ($\ge 1$ window)
:::

Unlike the single-group ladder, combined-group stress checks treat **zero clean recoveries across at least four trials** ($n_{\text{stress}} \ge 4 \land C = 0$) as evidence of a pathological compound state—not merely a difficult valid recovery. Individual slow or stalled recoveries reduce $C$ but do not trigger step-down on their own if other trials recover cleanly.

After the initial combined stress pass, any flagged phase steps all of its enabled groups down geometrically and re-tests with newly sampled trials for up to three rounds:

:::equation Combined-Group Geometric Step-Down
\lambda_{g,\phi} \leftarrow \mathrm{round}\!\Big(\max\!\big(0.25,\; 0.75 \cdot \lambda_{g,\phi}\big),\; 3\Big)
chips:
$0.75$ | multiplicative step-down factor per flagged round
$0.25$ | lower step-down floor
$\mathrm{round}(\cdot, 3)$ | three-decimal rounding; up to 3 step-down rounds
:::

Retesting continues for up to three rounds even if a flagged phase has already reached the $0.25$ floor, stopping only when all review flags clear or three rounds are exhausted. If a phase remains flagged after round 3, its `review` flag is preserved in the output profile for engineering inspection before collection.

## Running Example: Round Peg-in-Hole

On **Round Peg-in-Hole**, the pre-ladder coverage check surfaces `clear_start` (the initial pre-approach clearance lift) as intentionally uncovered. Across all 15 enabled `(phase, group)` pairs, every single-group ladder retains $\lambda_{g,\phi} = 1.0$ with zero repeated injection violations (only one isolated violation occurs at $100\%$ on `approach_above_part` `XY`, well below the shrink rule). All six multi-group phases then pass combined-group stress checks on the first pass (`review = False`, zero step-down rounds, 6 to 8 clean recoveries out of 8 trials per phase).
