---
title: 3. Open-Loop Sensitivity Calibration
eyebrow: Stage 3 · Calibration Part B
subtitle: We find the brief, fragile moments where small mistakes spoil the task so the robot practices recovering where it matters most.
---

## Why Timing Matters

Even with Stage 2's validated limits, picking disturbance times at random wastes most of the data budget on long, forgiving motions in open air. The brief moments that decide success—like initial contact or tight alignment—get barely any practice.

Stage 3 automatically maps where small errors cause failure. The resulting distribution guides both when Stage 4 injects disturbances and how Stage 6 balances training data across phases.

## Progress Slices and Starting Points

The same movement can run slightly faster or slower from one scene to the next. To compare attempts fairly, we split each enabled phase by relative progress rather than raw clock time.

Within a phase's first visit, calibration keeps only starting points with enough consecutive allowed control steps ahead for a disturbance to develop. Those eligible starting points are then divided into chronological **progress slices**.

## Open-Loop Sensitivity Probes

To measure how fragile the task itself is—without mixing in how clever the expert is at recovering—we replay a clean run's recorded commands with a small horizontal nudge added and no live correction.

:::callout invariant Zero-Offset Sanity Check
Before testing any nonzero error, calibration replays slice midpoints on a reference clean scene with zero offset. Every replay must succeed, confirming that snapshot restoration and open-loop playback do not alter task outcomes.
:::

Each **open-loop probe** works in three steps:

1. Pick an eligible starting point inside a slice.
2. Replay the clean commands with horizontal offsets in opposite directions across several error sizes.
3. Ramp the offset smoothly up, hold it until the phase exits, and smoothly remove it.

A probe passes if physics stays valid and the task succeeds. Removing the offset after phase exit checks whether the error left a consequence that persists even after commands return to normal (though an open-loop failure does not rule out closed-loop recovery). These probes measure planar spatial sensitivity as a fast proxy across phases; other control groups may behave differently.

## The 80/20 Sensitivity Blend

We want most practice concentrated on fragile bottlenecks, while still giving easier phases a chance to appear. Each slice's sensitivity score $\eta(\phi, s)$ weights failures under smaller offsets more heavily than failures under large ones.

:::equation 80/20 Sensitivity Blend
P(\phi, s) = 0.80 \cdot \frac{\eta(\phi, s)}{\sum_{\phi', s'} \eta(\phi', s')} + 0.20 \cdot \frac{1}{|\Phi_{\text{enabled}}| \cdot K_\phi}
chips:
$\phi$ | task phase
$s$ | progress slice within $\phi$
$\eta(\phi, s)$ | slice sensitivity score
$\Phi_{\text{enabled}}$ | set of enabled phases
$K_\phi$ | number of slices in phase $\phi$
:::

The 20% uniform floor divides evenly across enabled phases first and then across each phase's slices, preventing longer phases from getting an unfair baseline share. If all sensitivity scores are zero, the 80% term falls back to uniform sampling across all slices while the 20% floor stays intact. At collection time, Stage 4 renormalizes $P(\phi, s)$ over the enabled phases the scene actually visits; Stage 6 sums slice probabilities by onset phase to set dataset quotas.

## Example: Round Peg-in-Hole

Small errors matter most while reaching down to grab the peg and while lining it up with the hole. Calibration concentrates practice on those two bottlenecks (`descend_to_grasp`, `close_grasp`, and `align_above_bore`), while every other eligible slice retains a nonzero chance of selection.

:::diagram assets/diagrams/stage3-round-insert-sensitivity.svg Round Peg-in-Hole: 80/20 sensitivity blend compared against uniform time sampling across progress slices.
:::
