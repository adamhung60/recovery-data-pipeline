---
title: Combining Diverse Demos + Recovery
eyebrow: Combining Both Pipelines
subtitle: Running recovery directly on top of diverse demonstrations so the robot fixes mistakes onto its active diverse grasp instead of snapping back to the stiff original path.
---

## Why Naive Combination Breaks

If you inject a recovery push onto a diverse demonstration and hand control back naively, the expert tries to snap the arm straight back to the stiff original path. While holding an object at a rotated grasp or carrying it along a wide arc, snapping back twists the part, drops it, or creates unnatural jumps.

## Three Simple Rules That Make Composition Clean

We compose our diverse engine (**Black-Box v4**) directly with our recovery pipeline using three rules:

1. **Use the diverse demo as the clean twin.** Snapshot the full simulator, adapter, 7-DoF elbow solver, arc smoother, and expert before every step of the diverse rollout. Every push, guard, and re-convergence trim is measured against that **diverse clean twin**—never the stiff original path.
2. **Freeze extra bending during the push, keep the grasp offset locked.** While the open-loop push runs, pause the free-space arc filter so it does not wind up against the push, and keep the sampled grasp offset intact so the fingers never twist the held object.
3. **Repair back onto the active diverse branch at handoff.** When control returns, smoothly re-anchor any remaining approach spline from the live pose toward the sampled diverse grasp target, gently decay extra outward free-space bending without jumps, and let the virtual frame guide recovery right back onto the active diverse grasp. The grasp offset only relaxes smoothly in mid-air if the expert explicitly lets go to re-grasp.

## Diverse + Recovery Branching Overlays

In every video below, **gold** is the stiff original expert, **cyan** is the undisturbed diverse demo, **red** is the artificial push, and **green** is the recovery. Watch each green recovery fix the error and land squarely back on its own cyan diverse branch.

:::video-gallery assets/data/diverse_recovery_gallery.json Four-task Diverse + Recovery overlays: green recoveries consistently rejoin the cyan diverse twin rather than snapping back to the gold original path.
:::

## Verification Summary

| Suite | Clean Recovery Rate | Stays on Diverse Branch (No Snapback) | Fake Prying | Long Stalls |
| --- | --- | --- | --- | --- |
| **Single-Scene (128 rollouts)** | **93.0%** (119 / 128) | **100%** (48 / 48) | 0.0% | 0 |
| **Full Domain Randomization (64 rollouts)** | **93.8%** (60 / 64) | **100%** (24 / 24) | 0.0% | 0 |
