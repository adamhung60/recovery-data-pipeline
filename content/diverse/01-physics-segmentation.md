---
title: 1. Reading the Task from Physics
eyebrow: Diverse Demo Pipeline · Step 1 of 4
subtitle: Run one silent dry-run of the original expert, then slice the task into free-space moves and contact segments purely from contact forces and object motion.
---

## Bottom Line

To vary a demonstration safely without knowing the task's name or stage labels, we first watch the original expert solve the scene once silently. Then we reset the simulator back to the exact starting frame and build a physics map of the entire task.

## One Silent Dry-Run and Exact Restore

Before generating any diverse rollout on a layout, we take a full snapshot of the simulator and the expert, run the original expert once from start to finish, and immediately restore the snapshot back to step zero.

From that single dry-run, we record hand poses, object poses, contact forces, and gripper readings at every step.

## Splitting Free Motion from Contact Purely from Physics

At every frame of the dry-run, we look only at two physical signals: whether the robot is touching the object (contact force above 0.25 N) and whether the object is lifted off the table.

That automatically breaks any manipulation task into an alternating chain of physical segments:

- **Initial free reach:** Moving from the fixed robot home pose to the first object interaction.
- **Contact epochs:** Periods where the robot touches, grasps, pushes, or threads the object. Multi-step tasks like Hex Nut Threading automatically split into two contact epochs when the robot releases, unwinds, and regrips.
- **Interior free segments:** Moving while carrying a lifted object in mid-air, or moving empty-handed between two contact epochs.
- **Final retreat tail:** Pulling away after final contact ends and the object has settled.

:::callout insight Automatic Task Detection Without Task Names
By checking whether the object ever lifts more than 3.5 cm off the table, the pipeline automatically tells **sliding tasks** like Push-to-Zone apart from **pick-and-place tasks** like peg insertion or nut threading. It also locates the physical contact pivot on the object from live contact wrenches and reads exact workspace and camera borders directly from the scene.
:::

## What This Physics Map Gives Us

| Discovered Automatically | How It Is Used Next |
| --- | --- |
| **Contact epochs and pivots** | Tells Step 2 where to test safe grasp and contact pose variations in the object's own frame. |
| **Free-space segments (reach, carry, gap, retreat)** | Tells Step 2 where to test sideways bows, height arches, and speed variations without disturbing tight contact. |
| **Camera and workspace margins** | Keeps every curved path strictly inside the camera frame and robot reach limits. |
| **Pre-contact jaw width or finger spread** | Sets the baseline gripper opening before adding realistic opening variation. |
