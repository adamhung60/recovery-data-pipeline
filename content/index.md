---
title: Recovery Data Pipeline
eyebrow: Technical Reference
subtitle: A conceptual and formal guide to generating physically valid, sensitivity-calibrated disturbance-recovery demonstrations in simulation.
---

:::callout status Scaffold Preview — Pending Pipeline Sync
This site scaffold defines the complete multi-page architecture, equations framework, and interactive visual slots. Full prose, settled formulas, high-resolution simulation videos, and multi-model editorial passes will populate once the active pipeline adjustments conclude.
:::

## The Core Idea

Generating useful recovery demonstrations in simulation is harder than adding random noise to a scripted controller. Adding noise online lets a reactive expert immediately fight back against the perturbation; adding unconstrained open-loop noise violates contact physics or creates impossible states; and sampling uniformly over time spends most of the data budget on forgiving free-space transit rather than tight contact bottlenecks.

This pipeline solves all three issues with a single coherent mechanism:

1. **One reactive expert** handles both clean demonstrations and recoveries from arbitrary physical states.
2. **Offline calibration** verifies physical disturbance ceilings and maps where small errors actually cause failure.
3. **Causal open-loop injection** forks the simulator at onset, freezes a short clean command reference, applies a smoothstep offset with online safety guards, and hands control back immediately.
4. **Full-trajectory filtering and clean-twin trimming** retain only physically valid active recoveries, discarding disturbed actions and redundant nominal prefixes and tails.

:::diagram assets/diagrams/pipeline-overview.svg End-to-end architecture of the six-stage recovery data pipeline and the resulting trimmed episode structure.
:::

## Flagship Example: Round Peg-in-Hole

Throughout Stages 1 through 6, we trace one running example task—**Round Peg-in-Hole** (`round_insert`)—to keep the mechanics concrete before examining all four benchmark tasks in the [Tasks Reference](tasks/index.html).

:::video-triptych assets/data/overview_triptych.json Side-by-side comparison on the same spatial reset: clean nominal rollout, disturbed recovery rollout, and the final trimmed recovery clip kept for training.
:::

## Pipeline Stages

:::stage-cards

## Benchmark Tasks

:::task-cards
