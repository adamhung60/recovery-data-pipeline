---
title: In-Distribution Success Rate
eyebrow: Results · Clean Demos Only vs. Simple Recovery
subtitle: Multi-task closed-loop success rates on unseen layouts under matched training window budgets.
---

We train multi-task world-action models on both a 7-DoF parallel-jaw arm (YAM) and a 23-DoF four-finger dexterous hand (xArm7 + LEAP Hand). Replacing half of the clean training windows with recovery clips at the exact same window budget produces large closed-loop gains across both embodiments.

## YAM Arm (3 Tasks · 1,000 Demos/Task · 3 Seeds)

We train across Peg Insertion (0.88 mm tight fit), Block Pushing (10 mm target), and Nut Threading for 50,000 steps over three independent seeds, testing each seed on 200 unseen layouts per task. Adding our simplified recovery clips lifts every task and cuts seed-to-seed variance in half: Peg Insertion rises from 50.3% to 67.7%, Block Pushing reaches 99.7% (598 of 600 trials), and Nut Threading rises from 43.7% to 48.5%.

:::diagram assets/plots/yam_3task_1k_bars.png Closed-loop success rate on unseen layouts (1,000 demos/task, 50,000 steps, 3 seeds × 200 layouts per task). Grey: Clean demos only. Teal: 50/50 mix with simple recovery at the exact same window budget. Error bars show standard deviation across seeds and circles mark individual seeds.
:::

## Dexterous Hand (3 Tasks · 500 Demos/Task · 1 Seed)

Using the exact same task-agnostic recovery recipe with no finger-versus-palm mode splits, we train on Peg in Hole (0.75 mm tight fit), In-Hand Reorient, and Hand Stop-Bar Flip for 70,000 steps and test on 200 unseen layouts per task with physical goal-only checkers. Simple recovery delivers large gains on the two harder multi-finger contact tasks—lifting In-Hand Reorient from 65.0% to 86.0% and Hand Stop-Bar Flip from 62.0% to 99.0%—while Peg in Hole reaches 85.5% versus 99.0% for clean demos only.

:::diagram assets/plots/leap_3task_500_bars.png Closed-loop success rate on unseen layouts (500 demos/task, 70,000 steps, 200 unseen layouts per task, physical goal-only checkers). Grey: Clean demos only. Teal: 50/50 mix with simple recovery at the exact same window budget.
:::
