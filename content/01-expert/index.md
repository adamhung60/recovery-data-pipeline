---
title: Reactive Expert Controller
eyebrow: Foundation
subtitle: Both pipelines build on a single agent-written, state-aware expert that already knows how to correct drift and recover from physical failures.
---

## How the Expert Is Created

For each simulated task, a coding agent writes a **single scripted expert controller** (code-as-policy) that reads the live simulator state—robot joints, object poses, fixture geometry, and contact forces. Because the script computes targets relative to live object and fixture frames rather than hardcoded coordinates, the same controller generalizes across randomized layouts and object shapes and is qualified on held-out scenes before data collection begins.

## What It Does

The expert runs **closed-loop at every control step**. At each step, it observes, decides what phase of the task it's in, and outputs a smooth motion command toward the next physical sub-goal.

## How It Already Recovers From Failures

Because the expert checks live physical progress before every move, it can already fix mistakes in two ways:

- **Smooth corrections:** If the hand or object drifts slightly—for example, an object is heading towards the wrong placement point—the expert smoothly steers back toward the nominal trajectory without backtracking.
- **Backtracking:** If progress is physically blocked—for example, a completely missed grasp—the expert detects the failure, **pulls back to a safe retry state** (lifting clear or reopening the jaws), and tries again cleanly.

## Why We Still Need the Data Pipelines

Without any perturbations, the experts typically just follow one stiff nominal path, and don't expose the recovery behaviors it is capable of. Our [Diverse Demo Pipeline](diverse/overview.html) wraps this expert to broaden its clean motions, grasps, and timing, while our [Recovery Pipeline](recovery/overview.html) reuses the same physics-based contact slicing and directional calibration to push contact interactions off manifold so the expert demonstrates mistake corrections. [Combining both](combined/index.html) layers those recoveries directly on top of diverse demonstrations.
