---
title: 6. Clean-Twin Trimming & Dataset Packing
eyebrow: Stage 6 · Data Finalization
subtitle: Isolating pure recovery behavior with same-scene clean-twin re-convergence detection and packing window-matched datasets with per-phase quotas.
---

## Why Trim Both Prefix and Suffix?

- Placeholder outline: an untrimmed recovery episode contains an undisturbed nominal prefix, corrupted open-loop disturbance steps, the active recovery segment, and a long undisturbed nominal tail. Keeping only the recovery segment maximizes recovery density and guarantees zero disturbed actions enter supervision.

## Clean-Twin Re-Convergence Trimming

Each disturbed rollout is paired with its exact same-scene clean nominal rollout (the **clean twin**). The trimmed clip starts strictly at handoff $k_{\text{end}}$ and scans forward after any backtracking completes until one of three clean termination conditions holds:

1. **Full pose re-convergence:** end-effector position, end-effector orientation, and object position all stay within tolerance of the clean twin for consecutive steps.
2. **Object-only re-convergence (post-handoff phase):** once the robot leaves the handoff phase with an actively manipulated object, matching the clean twin's object position and axis tilt handles valid permanent in-hand grasp offsets.
3. **Terminal-phase entry:** entering post-task release, withdraw, or settle phases cleanly bounds active recovery.

A fixed chunk-horizon tail buffer $H_{\text{chunk}}$ is appended after $t_{\text{reconv}}$ so the final recovery actions remain covered by full training windows:

$$
t_{\text{trim}} = \min\!\big(T,\; t_{\text{reconv}} + H_{\text{chunk}}\big), \qquad \text{kept interval} = \big[k_{\text{end}},\; t_{\text{trim}}\big]
$$

:::video-sync assets/data/stage6_round_insert_trim.json Synchronized Round Peg-in-Hole video and clean-twin distance curve showing discarded prefix, discarded disturbance window, kept recovery segment, re-convergence point, tail buffer, and discarded suffix.
:::

## Window-Matched Packing & Per-Phase Quotas

Training consumes fixed-length $H_{\text{chunk}}$-step action chunks, so an episode of length $L$ contributes:

$$
W(L) = \max\!\big(0,\; L - H_{\text{chunk}}\big)
$$

valid training windows. Packing matches exact total valid windows across clean nominal demonstrations and trimmed recovery clips while enforcing per-phase window quotas derived from Stage 3's calibrated probabilities—preventing long recoveries in one phase from crowding out short, high-sensitivity phases.

:::diagram assets/diagrams/stage6-window-packing.svg Window-matched dataset packing and per-phase quota allocation across nominal demonstrations and trimmed recovery clips.
:::

## Output Dataset Contract

- Placeholder outline: clean high-level schema (robot-only proprioception excluding object freejoint poses, executed actions, zeroed disturbance mask on trimmed recovery clips, wrench/contact telemetry, and rendered visual observations or encoded latents).
