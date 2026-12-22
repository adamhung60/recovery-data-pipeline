---
title: Four Benchmark Tasks
eyebrow: Tasks Reference
subtitle: Four manipulation tasks show how the v4 recovery pipeline adapts across different robots, object shapes, and contact regimes.
---

## One Pipeline, Four Tasks

Each task provides its own reactive expert, task phases, and mistake directions (Stage 1). Stages 2–6 run the same procedures across every task, using per-task safety thresholds such as contact force limits, slip guards, and rotation bounds.

| Task | Robot | Geometric scale $D$ | Key adaptation |
| --- | --- | --- | --- |
| **Round Peg-in-Hole** | YAM (6-DoF + jaws) | Peg diameter | Stage 2 slip guard active on carry phases and off at the bore |
| **Planar Push-to-Zone** | YAM (6-DoF + jaws) | Footprint circumdiameter | Tool heading perturbed; non-prehensile sliding contact |
| **Hex Nut Threading** | YAM (6-DoF + jaws) | Outer nut diameter | Yaw kept well below $30^\circ$ hex half-period; continuous mid-stroke recovery |
| **LEAP Dexterous Peg-in-Hole** | xArm7 + LEAP (23 DoF) | Peg diameter | World-frame palm and palm-frame tripod aperture perturbed separately; gentler force limits |

## Rules Shared Across Every Task

- **Geometry scaling:** Length caps scale with per-episode dimension $D$ up to a fixed ceiling, then Stage 2 validates them.
- **Phase weighting:** Stage 3 assigns each enabled phase a sampling probability $P(\phi)$ based on duration and sensitivity to small errors. The v4 benchmark study below compares two earlier v4 weighting schemes—closed-loop policy calibration and multi-axis simulator sensitivity.
- **Handoff-anchored timing:** Stage 4 picks $t_{\text{handoff}}$ inside the target phase and counts backward so each active group ramps smoothly over its contiguous allowed suffix, peaking right at handoff.
- **Pre-collection verification:** Every profile runs through Stage 5's pilot verification gate (storyboards, phase alignment, and task-applicable conflict checks) before full collection.
- **Full-state trimming & 50/50 packing:** Stage 6 requires sustained clean-twin agreement across object position and tilt, end-effector pose, and gripper or finger joint state (bounded before terminal phases, with a 48-step active ceiling) and targets a 50/50 window-matched split.

## Empirical Results & Key Lessons

Across 18 matched training runs (two seeds × 200 unseen resets per seed = 400 resets per arm per task), both v4 calibration arms beat clean nominal demonstrations by roughly 15 percentage points and improve macro average over the earlier v2 pipeline:

| Task | Clean Nominal | v2 (50/50) | v4 Multi-Axis Sim | v4 Policy-Calibrated |
| --- | ---: | ---: | ---: | ---: |
| **Round Peg-in-Hole** | 72.0% | **92.5%** | 88.2% | 77.8% |
| **Planar Push-to-Zone** | 91.5% | **99.0%** | **99.0%** | 98.5% |
| **Hex Nut Threading** | 36.5% / 47.5%† | 39.0% | 53.8% | **59.0%** |
| **LEAP Dexterous Peg-in-Hole** | 73.2% | 96.2% | 95.0% | **97.5%** |
| **4-Task Macro Mean** | **68.3%** | **81.7%** | **84.0%** | **83.2%** |

† On Hex Nut Threading, fixing concrete expert controller bugs lifted clean nominal from 36.5% to 47.5% (+11.0 pts) before adding recovery data; the macro mean uses the original 36.5% baseline for a fair cross-version comparison.

Three practical lessons stand out from the 18-run study:

- **Neither v4 weighting method dominates everywhere:** Policy calibration won both seeds on Hex Nut Threading (+5.3 pts over Sim, **59.0%** total, +20.0 pts over v2) and LEAP (**97.5%**, +2.5 pts over Sim), whereas Multi-Axis Sim won both seeds on Round Peg-in-Hole (+10.5 pts over Policy) and led slightly on macro average (**84.0%** vs. **83.2%**).
- **Multi-axis simulator calibration delivers strong gains at zero policy pre-training cost for calibration:** Testing every active axis in simulation tied the **99.0%** ceiling on Push-to-Zone and beat v2 on macro average without training a calibration policy first.
- **Contact anchoring and stage boundaries are critical on insertion tasks:** Round Peg-in-Hole regressed from v2 (92.5% → 88.2% Sim / 77.8% Policy) because backward handoffs inside an 8-step open-air hover (`align_above_bore`) ended before rim contact, and excluding `insert_into_bore` from the alignment failure stage starved both insertion and grasping in policy calibration.

## Explore Individual Tasks

:::task-cards
