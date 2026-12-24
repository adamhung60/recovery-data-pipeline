---
title: Real-World Sim-to-Real Finetuning
eyebrow: Results · Upcoming Experiment
subtitle: Comparing pretraining on diverse plus recovery simulation data against nominal-only demos when finetuned on real-world teleoperation data.
---

:::callout status No Results Yet
This experiment is in progress. Real-world evaluation numbers will be added here once finetuning and physical rollouts finish.
:::

Our next experiment tests whether broader behavioral and contact diversity during simulation pretraining improves real-world transfer. We will pretrain two models in simulation under matched budgets—one on **diverse demonstrations plus recovery data**, and a baseline on **nominal demonstrations only**—then finetune both on real-world teleoperation demonstrations for the same task and compare real-world closed-loop success rates.

## Simulation vs. Real-World Round Insert

:::video-pair assets/data/sim_round_insert_demo.json assets/data/real_round_insert_demo.json
left: Simulation (MuJoCo)
left-sub: Scripted Expert Demo
right: Real World (ZED Camera)
right-sub: Teleoperation Demo
Side-by-side comparison of our simulated YAM Round Insert demonstration (left) and a real-world teleoperation demonstration collected on our physical setup (right).
:::
