---
title: Recovery Pipeline: Method
eyebrow: Recovery Pipeline
subtitle: Five simple physical steps that generate, filter, trim, and pack recovery data with no task-specific rules.
---

## 1. Find Safe Push Sizes

A large push is safe in open air, while the same push jams violently inside a tight hole. Rather than writing cap tables by hand, we measure safe push limits directly in the simulator.

- **10 equal time slices, no stage labels.** Take the active task (from start until the object settles in its goal) and split it into 10 equal progress slices.
- **One shared 4-step ladder.** In every slice, climb the same small-to-large ladder across all 7 robot directions (X, Y, Z, roll, pitch, yaw, and gripper). Stop climbing a direction as soon as clean recovery drops below 80% or pushes turn into fake prying.
- **Useless or locked axes turn off automatically.** Open-air slices get wide limits, tight insertion slices shrink automatically, spinning a round peg turns off because it does nothing, and pushing sideways on a seated nut turns off because the nut is locked on the bolt.

:::diagram assets/figures/step1_ladder.png Real limits discovered automatically across the 10 time slices without any task or stage labels.
:::

## 2. Choose When to Push

Most of a task is easy transit; failures cluster around brief contact moments. We support two ways to focus pushes on hard moments:

### No-Policy Method (Zero Extra Training)
Reuse Step 1 directly: keep a **35% even floor** across all 10 slices so nothing is starved, and put **65% extra weight** on slices where Step 1 pushes actually caused retries or failures.

:::diagram assets/figures/step2_no_policy_dist.png No-Policy timing: 35% even coverage plus 65% focus on slices where Step 1 triggered real retries or failures.
:::

### Policy-Guided Method (Using a Clean-Demo Baseline)
Run a baseline policy trained on clean demos alongside the ideal clean twin on hundreds of unseen layouts. For every failed run, mark the furthest step where the robot was still on track, ignore everything after it went off course, and focus **75% of pushes** right around those slip points plus a **25% even floor**.

:::diagram assets/figures/step2_policy_dist.png Policy-Guided timing: red dots show the last on-track moment of failed baseline rollouts. Pushes concentrate directly around those slip points.
:::

## 3. Push the Arm Off Course

If the live expert stays in charge during a nudge, it fights back right away and cancels the mistake. Instead:

- **Sample position, rotation, and gripper separately.** Picking translation, rotation (half the time, with tilt kept gentle when combined with translation), and gripper (when active) independently ensures realistic combined mistakes instead of sideways pushes drowning out tilts and grip errors.
- **Smooth open-loop ramp.** Step backward 0.25 to 0.75 seconds from the target handoff, restore the exact clean snapshot, and ease the offset smoothly into peak error before inverse kinematics. The live expert watches real frames to keep its memory current, but its corrections are ignored during the push.
- **Instant handoff.** At peak error, drop the artificial push immediately with no pull-back and return full control to the expert. Live force, penetration, and collision guards end the push early if anything gets unsafe.

:::diagram assets/figures/step3_ramp.png The artificial push eases in smoothly over 0.25 to 0.75 seconds, then stops abruptly at peak error so the expert must recover on its own.
:::

## 4. Filter Out Bad or Fake Clips

Every recovery rollout must pass four physical checks before entering the dataset:

1. **Clean completion:** Task succeeds cleanly within time limits and with at most one full retry.
2. **Physics safety:** No unsafe penetration, extreme force spikes, table or self-collisions, joint jumps, or wild wrist spins.
3. **No stalls or slow crawls:** No long freezes, rejoins the clean path promptly, and leaves at least one valid training window.
4. **Drop fake prying, keep real retries:** Pushing sideways against a locked bolt builds high force without moving the part and triggers zero backtracking—we drop that. Real peg rim jams also spike force, but the expert genuinely lifts and backtracks to escape, so we keep those.

:::video assets/videos/vid_prying_vs_rimjam.mp4
fps: 4
steps: 41
4x slow motion: fake prying against a locked nut (dropped) versus a genuine peg rim-jam escape (kept).
:::

## 5. Trim and Pack the Training Set

- **Hide the artificial push:** Training windows begin at or after handoff, so the policy only learns how to fix mistakes and never how to cause them.
- **Trim on full-state re-convergence:** Compare both robot hand and object against the clean twin. Once motion rejoins (capped at object settlement), keep one short 8-step action chunk of smooth follow-through and drop the routine tail.
- **Match camera lighting:** Render each kept scene in a single fresh pass so recovery frames match clean demonstrations identically.
- **Pack 50/50 by training windows:** Fill half of the fixed total training-window budget with whole clean demos and half with trimmed recovery clips.

:::video-sync assets/data/recovery_round_insert.json Full Round Peg-in-Hole rollout showing which slice gets kept (green recovery + indigo follow-up tail) and what gets hidden (grey prefix, red perturbation, and light-grey suffix).
:::

:::video-sync assets/data/recovery_round_insert_trimmed.json The exact trimmed 18-action training clip cut from the rollout above. Click 0.25x or drag the bar to inspect every recovery step.
:::
