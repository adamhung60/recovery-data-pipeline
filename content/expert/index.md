---
title: Reactive Expert Controller
eyebrow: Foundation
subtitle: Both pipelines build on a single agent-written, state-aware expert that already knows how to correct drift and recover from physical failures.
---

## How the Expert Is Created

For each simulated task, a coding agent writes a **single scripted expert controller** (code-as-policy) that reads the live simulator state—robot joints, object poses, fixture geometry, and contact forces. Because the script computes targets relative to live object and fixture frames rather than hardcoded coordinates, the same controller generalizes across randomized layouts and object shapes and is qualified on held-out scenes before data collection begins.

## What It Does

Rather than replaying a fixed open-loop trajectory, the expert runs **closed-loop at every control step**. On every frame, it inspects the physical state of the robot and object, decides which task phase it is in (such as approaching, grasping, aligning, inserting, or threading), and outputs a smooth pre-IK motion command toward the next physical sub-goal.

## How It Already Recovers From Failures

Because the expert checks live physical progress before every move, it can already fix mistakes in two ways:

- **Smooth in-place correction:** If the hand or object drifts slightly—like a block sliding off-center or a peg tilting—the expert continuously steers back toward alignment without stopping or restarting.
- **Explicit backtracking:** If progress is physically blocked—such as catching a peg on a hole rim, missing a grasp, or misaligning a nut on steel threads—the expert detects the failure, **pulls back to a safe retry state** (lifting clear or reopening the jaws), and tries again cleanly.

## Why We Still Need the Data Pipelines

On clean scenes, this expert finishes cleanly with **zero backtracks**, so nominal demonstrations never expose its recovery behaviors and always follow one stiff path. Our [Recovery Pipeline](recovery/overview.html) deliberately perturbs the robot so the reactive expert demonstrates how to recover from contact errors, while our [Diverse Demo Pipeline](diverse/overview.html) wraps the exact same expert to generate varied, human-like trajectories.
