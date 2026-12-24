---
title: In-Distribution Success Rate
eyebrow: Results · Nominal Data Only vs. With Recovery Data
subtitle: Closed-loop success rate on unseen layouts (500 demos/task).
---

We train a **multi-task** world-action model on Round Insert, Push Zone, and Nut on Bolt with **500 demos/task** worth of training windows. **Replacing half of the clean training windows with recovery clips** improves SR on all tasks.

:::diagram assets/plots/multitask_3task_curves.png Closed-loop success rate over training steps (500 demos/task). Dashed grey: Nominal Data Only. Solid teal: 50/50 mix With Recovery Data at the exact same window budget.
:::
