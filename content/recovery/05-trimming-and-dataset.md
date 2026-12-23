---
title: 5. Trimming & Dataset
eyebrow: Recovery Pipeline · Step 5 of 5
subtitle: Hide the artificial push completely, trim right after full-state recovery finishes, match camera lighting, and pack a 50/50 window-matched training set.
---

## Bottom Line

A recovery rollout contains three parts: ordinary motion before the push, the artificial mistake itself, and the recovery afterward. Training keeps **only the recovery** and mixes it 50/50 by training windows with full clean demonstrations under the exact same total data budget.

## 1. Hide the Artificial Push

Every training window taken from a recovery clip starts at or after the handoff frame $t_{\text{handoff}}$. The model never sees actions from the artificial push as training targets, so it only learns how to fix mistakes and never learns how to cause them.

## 2. Trim When Both Hand and Object Rejoin the Clean Twin

Checking object position alone can stop too early while the robot is still holding the part at a crooked angle. Instead, we compare the recovery rollout against its exact **clean twin** across both robot hand pose and object pose.

Once the recovery matches the clean twin closely (or reaches the point where the object is settled in its goal), we mark the re-convergence step $t_{\text{reconv}}$. We keep one full action chunk of 8 steps after $t_{\text{reconv}}$ so the model sees smooth follow-through, and discard the boring routine tail afterward.

:::callout note Fixing Late-Stage Survivor Bias
We require at least **one valid 8-step window** per kept clip and cap trimming at object settlement plus the action chunk. Earlier rules that demanded longer minimum tails accidentally threw away short, valuable late-stage insertion fixes.
:::

## 3. Match Camera Lighting Exactly

During simulation collection, we render camera images in a single clean pass per scene (Pass-2 RGB) rather than reusing a live renderer across repeated resets. That prevents subtle lighting drift and ensures recovery frames and clean demonstration frames have identical brightness and color.

## 4. Pack 50/50 by Training Windows

Recovery clips are much shorter than full clean demonstrations. Counting episodes would starve recovery practice, so we pack by **actual training windows** instead:

- Fix a shared total window budget equal to the clean-only baseline (for example, 1,000 full clean demonstrations worth of windows).
- Fill **50% of the window budget** with whole clean demonstrations.
- Fill the other **50% of the window budget** with trimmed recovery clips.

Every model sees the same camera views, joint readings, and total number of training windows.

:::diagram assets/diagrams/stage6-window-packing.svg Whole clean demonstrations and short trimmed recovery clips pack directly to a shared 50/50 training-window budget.
:::

## Example: Round Peg-in-Hole Trim

Watch the full 133-action disturbed rollout next to the short 18-action recovery clip kept for training.

:::video-sync assets/data/stage6_round_insert_trim.json Full Round Peg-in-Hole rollout on the left beside its short trimmed recovery clip on the right.
:::

:::diagram assets/diagrams/stage6-round-insert-reconv.svg Distance between the disturbed run and its clean twin during the push, active recovery, 8-step follow-through tail, and discarded suffix.
:::
