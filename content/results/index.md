---
title: Results
eyebrow: Experiments
subtitle: Early in-distribution simulation results and our upcoming real-world sim-to-real finetuning study.
---

## In-Distribution Success Rate: Nominal Data Only vs. With Recovery Data

We train a three-task world-action model on Round Insert, Push Zone, and Nut on Bolt using a strictly matched data budget (1,000 demos worth of training windows per task) and identical 50,000-step schedules. Replacing half of the clean training windows with recovery clips lifts closed-loop success across unseen test layouts—most sharply on tight-clearance Round Insert (**77.5% vs. 47.5%**) and small-target Push Zone (**99.0% vs. 81.5%**).

:::diagram assets/plots/multitask_3task_curves.png Closed-loop success rate over training steps across the three arm tasks. Dashed grey: Nominal Data Only. Solid teal: 50/50 mix With Recovery Data at the exact same total window budget.
:::

## Sim-to-Real Finetuning on Real-World Teleop Data (Upcoming)

:::callout status No Results Yet
This experiment is next in progress. Results will be added here once real-world finetuning and evaluation finish.
:::

Our next experiment tests whether behavioral and contact diversity during simulation pretraining improves real-world transfer. We will pretrain two models in simulation under matched budgets—one on **diverse demonstrations plus recovery data**, and a baseline on **nominal demonstrations only**—then finetune both on real-world teleoperation demonstrations for the same task and compare real-world closed-loop success rates.

:::diagram assets/figures/real_setup_tulip.jpg Live view from the ZED stereo camera on our real-world YAM left-arm workspace used for teleoperation data collection and upcoming sim-to-real evaluation.
:::
