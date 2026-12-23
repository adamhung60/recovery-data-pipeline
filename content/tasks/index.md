---
title: Four Benchmark Tasks
eyebrow: Benchmark Reference
subtitle: Four contact-rich manipulation tasks spanning two robots, rigid grasps, non-prehensile pushing, multi-stroke threading, and four-finger dexterous control.
---

## One Set of Tasks Across Both Pipelines

Both the **Recovery Pipeline** and the **Diverse Demo Pipeline** run unchanged across the same four MuJoCo manipulation tasks, using zero task-specific rules or phase-name lists.

| Task | Robot | Physical Challenge | Why Recovery & Diversity Matter |
| --- | --- | --- | --- |
| **Round Peg-in-Hole** | YAM 6-DoF arm + parallel jaws | Tight cylindrical insertion | A 2 mm offset catches the hole rim; requires lifting clear and re-centering. |
| **Planar Push-to-Zone** | YAM 6-DoF arm (closed jaws) | Non-prehensile sliding | Off-center contact spins the block away; requires re-approaching behind its center. |
| **Hex Nut Threading** | YAM 6-DoF arm + parallel jaws | Two-stroke threaded seating | Must seat squarely on steel threads, twist, release, unwind the wrist, and regrip. |
| **LEAP Dexterous Peg-in-Hole** | xArm7 + 16-DoF LEAP Hand (23 DoF) | Three-finger tripod insertion | Must keep palm pose and finger grip balanced across 23 joints without dropping the peg. |

:::task-cards
