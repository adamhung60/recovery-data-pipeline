---
title: Project Summary
eyebrow: Abstract
subtitle: Scaling behavioral and contact-dynamics diversity in procedural simulation for robot-native pretraining.
---

Robot-native pretraining is the future, and procedural simulation is its most scalable source of data. Yet data quantity means little without diversity. Procedural simulation has largely solved visual diversity through rich asset libraries and task diversity through agent-written scripts, but it still lacks **behavioral and contact-dynamics diversity**. Typical scripted demonstrations follow a narrow slice of states for each task, failing to capture the wide range of paths, grasps, speeds, and contact interactions seen in the real world.

Covering a broader set of states and actions is essential for generalizing across new tasks, robots, demonstrators, and scenes—and for giving downstream reinforcement learning a diverse action base to build on. To unlock this diversity scalably for any task, we propose a task-agnostic simulation pipeline built around two complementary strategies:

- **[Diverse Demonstrations](diverse/overview.html):** turn a single scripted expert into a wide fan of smooth, human-like trajectories by varying free-space arcs, object-frame grasp poses, arm posture, and timing directly from physics.
- **[Perturbation & Recovery](recovery/overview.html):** smoothly push nominal runs off course into realistic contact errors and record reactive recoveries, exposing contact-rich states that clean demonstrations never visit.
- **[Combining Both](combined/index.html):** run recovery directly on top of diverse demonstrations so the robot fixes mistakes onto its active diverse grasp rather than snapping back to one rigid path.

Our goal is to show that broader behavioral coverage during pretraining makes downstream post-training—such as sim-to-real fine-tuning via SFT or RL—substantially more effective. Unlike prior agentic DAgger methods that use recovery data mainly as a post-training boost, we expect RL to dominate post-training. The real pretraining bottleneck is no longer raw data volume, but **data quality, state coverage, and efficiency per FLOP**.
