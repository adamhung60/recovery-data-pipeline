---
title: 3. Stage-First Phase Budget
eyebrow: Stage 3 · Calibration Part B
subtitle: Two independent language models read clean demonstrations and the expert code to allocate 100% of recovery practice across physical stages first, with zero policy rollouts.
---

## Why Allocate Practice by Stage First?

Some parts of a task are far harder to recover from than others, and even a brief contact step can determine whether the rest of the run succeeds.

Sampling frames uniformly gives long, easy transit moves most of the practice, while giving every controller phase an equal share overweights operations that happen to be split into many sub-phases or repeated strokes. Stage 3 avoids both traps by budgeting across **major physical stages first**, then splitting each stage's budget among its phases.

## Blind Inputs, Zero Policy Rollouts

Gemini and GPT independently analyze where mistakes matter most, without seeing each other's answers and without training any policy or running disturbance sweeps. Both models read the same two inputs:

- **Clean-rollout physics table:** Active phase names in order, median durations at 16 Hz, baseline time shares, motion and contact statistics, and enabled disturbance axes.
- **Expert controller code:** Physical goals, tolerances, contact checks, and how the expert corrects or retries when disturbed.

## Three-Step Stage-First Allocation

Each model works top-down from the whole task to individual phases in three steps.

### Step 1 · Group phases into major physical stages

Partition the active phases into **1 to 4 contiguous physical stages**, each representing one major physical milestone. If the controller repeats the same physical operation across multiple strokes separated by a release, reset, or regrip, all strokes and their intermediate resets belong to **one** stage so the operation is never double-counted.

### Step 2 · Allocate 100% across stages

Assign 100% of the recovery budget across those stages based on physical difficulty, prerequisite risk, and recovery difficulty. Critical earlier stages keep meaningful budget so they are never starved, while the hardest contact stage can still receive the largest share.

:::callout invariant Sub-Phase and Stroke Invariance
A physical stage's total budget depends only on its physical difficulty and risk. Splitting a stage into extra helper phases or repeated strokes never increases its total budget.
:::

### Step 3 · Split each stage budget among its phases

Within a stage of budget $B$ across a task with $N_{\text{ph}}$ active phases:

- **Uniform 10% floor:** Every active phase receives at least $10/N_{\text{ph}}$ percentage points so no phase is completely blind.
- **Cap auxiliary phases:** Routine free-space setup, transit, release, and reset phases together receive at most **15% of $B$** (or their combined mandatory floors, whichever is greater).
- **Focus on primary contact:** Direct the remaining stage budget to the phases where contact is established, clearances are tightest, or active object control happens.

## Blind Agent Consensus

We average the two independent phase budgets to obtain the final sampling probability $P(\phi)$ for each active phase:

:::equation Consensus Phase Sampling Probability
P(\phi) = \frac{1}{2}\Big(P_{\text{Gemini}}(\phi) + P_{\text{GPT}}(\phi)\Big)
chips:
$\phi$ | active task phase
$P_{\text{Gemini}}(\phi)$ | stage-first budget share assigned by Gemini
$P_{\text{GPT}}(\phi)$ | stage-first budget share assigned by GPT
$P(\phi)$ | consensus probability of sampling phase $\phi$ during collection
:::

Stage 4 samples a target phase directly from $P(\phi)$, picks a handoff step uniformly inside it, and applies disturbances bounded by Stage 2's effective caps $\Delta_{\text{eff}}$.

## Example: Round Peg-in-Hole

Lining up the peg and sliding it into the hole dominate recovery practice because small errors there catch the peg on the rim. Across the seven active phases (79 median frames total), Gemini and GPT independently produced closely aligned stage-first budgets:

| Phase | Median frames | Gemini | GPT | Consensus $P(\phi)$ |
| --- | ---: | ---: | ---: | ---: |
| `approach_above_part` | 17 | 2.0% | 1.5% | 1.75% |
| `descend_to_grasp` | 11 | 7.0% | 3.5% | 5.25% |
| `close_grasp` | 8 | 13.0% | 18.0% | 15.5% |
| `lift_part` | 11 | 8.0% | 12.0% | 10.0% |
| `transfer_above_bore` | 12 | 5.0% | 5.0% | 5.0% |
| `align_above_bore` | 8 | 23.0% | 22.0% | 22.5% |
| `insert_into_bore` | 12 | 42.0% | 38.0% | 40.0% |
| **Total** | **79** | **100%** | **100%** | **100%** |

Alignment and insertion together receive **62.5%** of recovery trials, while grasp closure and lifting receive **25.5%**. Even though `transfer_above_bore` and `insert_into_bore` both last 12 frames at the median, insertion receives eight times as much practice (40.0% versus 5.0%).

:::diagram assets/diagrams/stage3-round-insert-sensitivity.svg Round Peg-in-Hole: blind Gemini and GPT stage-first phase budgets, their arithmetic-mean consensus, and uniform phase weighting for comparison.
:::
