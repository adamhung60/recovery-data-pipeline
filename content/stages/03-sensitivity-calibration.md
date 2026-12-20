---
title: 3. Open-Loop Sensitivity Calibration
eyebrow: Stage 3 · Calibration Part B
subtitle: Locating where small errors cause task failure using phase-exit-hold open-loop nudges and constructing an 80/20 hybrid sampling distribution.
---

## Why Uniform Time Sampling Wastes Data

- Placeholder outline: a task spends many steps in forgiving transit phases where a small offset barely matters, and only a few steps at critical contact bottlenecks (such as grasp closure or bore rim alignment) where a few millimeters determines success or failure.

## Runway-Safe Offsets & Progress Slicing

- Placeholder outline: restricting onset candidates to the first contiguous visit of each phase with sufficient allowed runway ahead, then partitioning those offsets into contiguous progress slices.

## Phase-Exit-Hold Open-Loop Probing

- Placeholder outline: probing clean scenes across opposite planar directions and an error-magnitude grid using an open-loop smoothstep nudge held until the current phase exits (with a minimum hold and decay), checked against exact task success.
- **Zero-offset sanity invariant:** a $0\text{ mm}$ perturbation must produce $0\%$ failure on every slice.

## Weighted Failure Score & 80/20 Hybrid Allocation

Each slice $( \phi, s )$ receives an inverse-magnitude weighted failure score that rewards sensitivity to small, realistic errors over extreme displacements:

$$
\bar{f}(\phi, s) = \frac{\sum_{\delta \in \mathcal{D}} \delta^{-0.75}\, r(\phi, s, \delta)}{\sum_{\delta \in \mathcal{D}} \delta^{-0.75}}
$$

The final sampling probability blends sensitivity-proportional focus ($80\%$) with a uniform diversity floor ($20\%$) split evenly across enabled phases and their slices:

$$
P(\phi, s) = 0.80 \cdot \frac{\bar{f}(\phi, s)}{\sum_{\phi', s'} \bar{f}(\phi', s')} + 0.20 \cdot \frac{1}{|\Phi| \cdot K_\phi}
$$

## Running Example: Round Peg-in-Hole

:::diagram assets/diagrams/stage3-round-insert-sensitivity.svg Open-loop failure sensitivity across task progress on Round Peg-in-Hole, contrasting critical contact bottlenecks against forgiving transit phases.
:::
