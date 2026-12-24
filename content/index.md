---
title: Project Summary
eyebrow: Abstract
subtitle: Scaling behavioral and contact-dynamics diversity in procedural simulation for robot-native pretraining.
---

Robotics foundation models require large amounts of pretraining data to be able to quickly adapt to new tasks and environments. Due to recent improvements in agentic real2sim and code-as-policy, procedural simulation is becoming an increasingly scalable source of such high-quality robotics data. 
Thus, the bottleneck for pretraining is no longer raw data volume, but rather **data quality, state coverage, and efficiency per FLOP**.

In particular, data quantity means little without diversity. Procedural simulation has largely solved visual diversity through rich asset libraries and task diversity through agent-written scripts, but it still lacks **behavioral and contact-dynamics diversity**. Typical scripted demonstrations fill a thin manifold of states and actions for a given task, failing to capture the wide range of paths, grasps, speeds, and contact interactions seen in the real world.

Covering a broader set of states and actions is essential for generalizing or adapting quickly to new tasks, robots, demonstrators, and scenes. For example, if we finetune a model trained in simulation on real-world teleoperation data, we want the pretrained model to have already seen a range of behaviors similar to what the human teleoperator might produce. Posttraining with reinforcement learning also benefits greatly from a base model that can produce diverse actions, as this aids in exploration. To unlock this diversity scalably for any task, we propose a task-agnostic simulation pipeline built around two complementary strategies:

- **[Diverse Demonstrations](diverse/overview.html):** turn a single scripted expert into a wide fan of smooth trajectories by varying free-space arcs, object-frame grasp poses, arm posture, and timing.
- **[Perturbation & Recovery](recovery/overview.html):** smoothly push nominal demonstrations off course into realistic contact error states, then record reactive recoveries, exposing a wider manifold of contact-rich states that perfect demonstrations never visit.
- **[Combining Both](combined/index.html):** run recovery directly on top of diverse demonstrations so the robot fixes mistakes onto its active diverse grasp rather than snapping back to one rigid path.

Our goal is to show that broader behavioral coverage during pretraining makes downstream post-training—such as sim-to-real fine-tuning via SFT or RL—substantially more effective. 
<!-- Unlike prior agentic DAgger methods that use recovery data mainly as a post-training boost, we expect RL to dominate post-training.  -->