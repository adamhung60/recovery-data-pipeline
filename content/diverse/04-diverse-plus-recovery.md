---
title: 4. Diverse Demos + Recovery
eyebrow: Diverse Demo Pipeline · Step 4 of 4
subtitle: Treat each diverse demonstration as its own clean twin so recoveries fix the active diverse grasp instead of snapping back to the stiff original path.
---

## Bottom Line

A subtle bug happens if you naively inject recovery pushes onto diverse demonstrations: as soon as the expert takes over, it tries to snap the arm all the way back to the original stiff path, twisting the part or dropping it mid-grasp.

Our composition contract prevents snapback completely. Across **100% of non-trivial diverse recoveries** (48 of 48 single-scene cases and 24 of 24 full-DR cases), the robot fixes the mistake and rejoins **its own active diverse branch**, achieving **93.0% clean recovery on single-scene** and **93.8% on full domain randomization**.

## How Composition Works

We compose **Black-Box v4** directly with the five-step recovery stack with three simple rules:

1. **Use the diverse rollout as the clean twin.** Instead of comparing against the stiff original expert, we snapshot the diverse rollout itself before every step — including the simulator, adapter, 7-DoF elbow nullspace solver, smooth arc filter, and expert state — giving exact 0.00-error replay parity.
2. **Freeze extra bending during the push, never drop the grasp offset.** While the open-loop push runs, we freeze the free-space arc filter so it does not wind up against the push, and we keep the sampled grasp offset locked so the robot never twists the part inside its fingers.
3. **Repair smoothly onto the diverse branch at handoff.** When control returns, any remaining initial spline smoothly re-anchors from the robot's live pose toward the sampled diverse grasp target. Extra outward free-space bending decays smoothly to zero without acceleration spikes, while the virtual frame keeps the base expert repairing onto the active diverse grasp. Only if the expert explicitly lets go to re-grasp does the grasp offset relax smoothly in mid-air.

## Diverse + Recovery Branching Overlays

In each video below, **gold** is the stiff original expert, **cyan** is the undisturbed diverse demonstration, **red** is the artificial off-course push, and **green** is the reactive recovery. Watch the green path fix the mistake and land right back on the cyan diverse branch — often 25 to 35 millimeters away from the old gold path.

:::video-gallery assets/data/diverse_recovery_gallery.json Diverse + Recovery overlays across all four benchmark tasks. Green recoveries consistently rejoin the cyan diverse twin rather than snapping back to the gold original path.
:::

## Verification Summary

| Benchmark Suite | Clean Recovery Rate | Clean Recovery Given Diverse Nominal OK | Fake Prying Rejected | Stays on Diverse Branch (No Snapback) | Long Stalls |
| --- | --- | --- | --- | --- | --- |
| **Single-Scene (128 rollouts)** | **93.0%** (119 / 128) | **93.7%** (119 / 127) | 0.0% | **100%** (48 / 48) | 0 |
| **Full Domain Randomization (64 rollouts)** | **93.8%** (60 / 64) | **96.8%** (60 / 62) | 0.0% | **100%** (24 / 24) | 0 |
