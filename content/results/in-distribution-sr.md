---
title: In-Distribution Success Rate
eyebrow: Results · Nominal Data Only vs. With Recovery Data
subtitle: Closed-loop success rate on unseen layouts under a strictly matched 1,000-demo training-window budget per task.
---

We train a three-task world-action model on Round Insert, Push Zone, and Nut on Bolt using a strictly matched data budget (1,000 demos worth of training windows per task) and identical 50,000-step schedules. Replacing half of the clean training windows with recovery clips lifts closed-loop success across unseen test layouts—most sharply on tight-clearance Round Insert (**77.5% vs. 47.5%**) and small-target Push Zone (**99.0% vs. 81.5%**).

:::diagram assets/plots/multitask_3task_curves.png Closed-loop success rate over training steps across the three arm tasks. Dashed grey: Nominal Data Only. Solid teal: 50/50 mix With Recovery Data at the exact same total window budget.
:::
