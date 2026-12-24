---
title: In-Distribution Success Rate
eyebrow: Results · Nominal Data Only vs. With Recovery Data
subtitle: Closed-loop success rate on unseen layouts under a strictly matched 1,000-demo training-window budget per task.
---

We train a {red:multi-task} world-action model on Round Insert, Push Zone, and Nut on Bolt with 1,000 demos worth of training windows per task. {red:Replacing half of the clean training windows with recovery clips} improves SR on all tasks.

:::diagram assets/plots/multitask_3task_curves.png Closed-loop success rate over training steps across the three arm tasks. Dashed grey: Nominal Data Only. Solid teal: 50/50 mix With Recovery Data at the exact same total window budget.
:::
