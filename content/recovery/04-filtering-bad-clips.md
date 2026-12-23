---
title: 4. Filtering Bad Clips
eyebrow: Recovery Pipeline · Step 4 of 5
subtitle: Drop failed runs, physics glitches, freezes, and fake prying against locked objects while keeping genuine rim-jam recoveries.
---

## Bottom Line

Bad recovery data is worse than no recovery data. Before any recovery episode enters the dataset, it must clear four simple physical checks. Most importantly, we separate **fake prying** (pushing sideways on a stuck object without moving it) from **real rim jams** (where force also spikes, but the robot genuinely backs up and escapes).

## Four Physical Checks

1. **The task actually finishes cleanly.** The episode must pass every task physical check, never abort, finish within the normal duration plus a 10-second cap, and require at most one full backtrack retry.
2. **No physics or motion red flags.** We drop any clip with unsafe penetration (more than 3.1 mm overall, 2.5 mm during the push, or 2.0 mm worse than its clean twin), extreme force spikes (above 70 N peak or 35 N sustained), forbidden table or self-collisions, violent joint jumps (above 0.12 rad in one step), wild wrist spins (above 105°), or out-of-bounds object motion.
3. **No freezes, crawls, or empty clips.** We drop any clip where the arm stalls in place for more than 1.25 seconds (20 frames), takes longer than 4 seconds (64 frames) to rejoin the clean path, or leaves fewer than one valid 8-step training window after trimming.
4. **No fake prying — while keeping real retries.** This distinction is crucial for tight contact tasks.

## Fake Prying vs. Genuine Rim-Jam Escape

A naive force threshold would throw away some of the most valuable recovery clips, because catching a peg on a hole rim naturally causes a sharp contact spike too.

Our rule looks at three facts together:

- **High sustained force near the end of the push:** contact force stays above 10 N and at least 6 N higher than the clean twin for at least 3 of the final 4 push steps.
- **Object barely moves:** the object moves less than 20% of the distance the robot tried to push it.
- **Zero post-handoff backtracking:** once control returns, the expert never actually pulls back to retry.

If all three happen together, the clip is **fake prying** and gets dropped. If the expert actively backtracks after handoff to lift clear and re-align, the clip is a **genuine recovery** and we keep it.

:::video assets/videos/vid_prying_vs_rimjam.mp4
4x slow-motion comparison: fake prying against a locked nut (dropped) versus a genuine peg rim-jam where the robot lifts clear and re-inserts (kept).
:::

## More Accepted vs. Rejected Examples

:::video-gallery assets/data/stage5_round_insert_gallery.json Comparing a rejected contact violation clip against an accepted rim-catch recovery on Round Peg-in-Hole.
:::
