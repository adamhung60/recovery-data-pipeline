---
title: Real-World Sim-to-Real Finetuning
eyebrow: Results · Upcoming Experiment
subtitle: Comparing pretraining on diverse plus recovery simulation data against nominal-only demos when finetuned on real-world teleoperation data.
---

:::callout status No Results Yet
This experiment is in progress. Real-world evaluation numbers will be added here once finetuning and physical rollouts finish.
:::

Our next experiment tests whether broader behavioral and contact diversity during simulation pretraining improves real-world transfer. We will pretrain two models in simulation under matched budgets—one on **diverse demonstrations plus recovery data**, and a baseline on **nominal demonstrations only**—then finetune both on real-world teleoperation demonstrations for the same task and compare real-world closed-loop success rates.

## Real-World Workspace

:::diagram assets/figures/real_setup_tulip.jpg Live view from the ZED stereo camera on our real-world YAM left-arm workspace used for teleoperation data collection and upcoming sim-to-real evaluation.
:::
