---
title: 3. Pushing Off Course
eyebrow: Recovery Pipeline · Step 3 of 5
subtitle: Pick position, rotation, and gripper nudges separately, ease the arm smoothly off the clean path for 0.25 to 0.75 seconds, and hand full control straight back to the expert.
---

## Bottom Line

If you nudge a robot while its live controller is in charge, the controller immediately pushes back and cancels the mistake. Instead, we freeze a short open-loop command strip from the clean twin, smoothly bend it away from the clean path, and drop the offset completely at handoff so the expert must fix the real error on its own.

## Pick Position, Rotation, and Gripper Separately

Earlier versions picked one or two random axes out of seven, which meant sideways pushes often drowned out tilts and gripper mistakes. Now we sample the three physical motion groups independently inside Step 1's safe limits:

- **Position nudge:** Pick a random 3D direction in left-right, forward-back, and up-down, scaled between 40% and 100% of each active direction's safe limit.
- **Rotation nudge:** Half the time, independently add a random roll, pitch, or yaw twist. When combined with a position push, roll and pitch stay capped at 0.12 radians (about 7°) so the part never jams wildly.
- **Gripper nudge:** When fingers are active in that slice, add a small open or close offset 30% of the time so the robot practices fixing imperfect grasps.

## Smooth Ramp Into Peak Error

Once we pick the target handoff moment $t_{\text{handoff}}$ from Step 2, we step backward by a random push length $H$ between **4 and 12 control steps** (0.25 to 0.75 seconds at 16 Hz).

1. **Restore the exact clean snapshot** at push start $t_{\text{start}} = \max(0, t_{\text{handoff}} - H)$.
2. **Apply offsets before inverse kinematics** using a smooth cubic curve from 0% to 100% of the sampled offset over the $H$ steps. This keeps accelerations natural and places peak error right at the chosen moment.
3. **Keep the expert's memory current** by letting it observe real frames during the push while ignoring its proposed corrections.
4. **Hand full control back immediately** at $t_{\text{handoff}}$ with no ramp-back. The expert sees the real disturbed state and must recover on its own.

:::diagram assets/figures/step3_ramp.png The artificial push eases smoothly away from the clean path over 0.25 to 0.75 seconds. At peak error, full control returns to the expert with no pull-back. Only the green recovery segment is kept for training.
:::

## Safety Guards During the Push

Even inside calibrated limits, an unlucky combination of layout and push can scrape too hard. Live guards monitor every ramp step and end the push early (handing control straight back to the expert) if contact force exceeds 25 N, penetration exceeds 2.5 mm, or a forbidden table or self-collision occurs.

## Example: Round Peg-in-Hole Injection

Watch the push ease the peg onto the rim of the hole, then stop at handoff while the reactive expert lifts clear, re-centers, and finishes the insertion.

:::video-sync assets/data/stage4_round_insert_injection.json Synchronized Round Peg-in-Hole comparison: clean twin on the left, disturbed rollout on the right. Click the timeline bar to scrub through the smooth push and reactive recovery.
:::
