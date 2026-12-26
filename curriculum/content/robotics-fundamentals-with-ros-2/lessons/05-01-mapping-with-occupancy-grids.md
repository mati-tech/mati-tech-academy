---
title: Mapping with occupancy grids
module: 5
position: 1
minutes: 40
objectives:
  - Build an occupancy grid from scans
  - Use probabilistic updates
  - Explain SLAM
skills: [robot-estimation-navigation]
sources:
  - title: "Thrun, Burgard and Fox: Probabilistic Robotics, chapter 9 (occupancy grid mapping)"
    url: https://mitpress.mit.edu/9780262201629/probabilistic-robotics/
  - title: "slam_toolbox (Steve Macenski)"
    url: https://github.com/SteveMacenski/slam_toolbox
  - title: "ROS 2: nav_msgs/OccupancyGrid message"
    url: https://docs.ros.org/en/jazzy/p/nav_msgs/msg/OccupancyGrid.html
---

## Why this matters

A robot that knows the layout of its environment can plan routes, localise itself and recognise when something has changed. The most common map for mobile robots is the **occupancy grid**: the world divided into cells (typically 5 cm), each holding the probability that it's occupied. Building it from noisy scans needs probabilistic updates, and building it while the robot's own position is uncertain is the famous **SLAM** problem (simultaneous localisation and mapping).

## Occupancy grids and log-odds

For each scan beam from a known robot pose:

- Cells along the beam **before** the hit are probably **free**.
- The cell at the hit is probably **occupied**.
- Cells beyond the hit are **unknown** (not observed).

Rather than storing probabilities directly, each cell stores **log-odds** l = log(p / (1 − p)), so repeated observations simply add: l ← l + l_occ or l ← l + l_free, clamped to limits. One wrong reading barely changes a well-observed cell; consistent readings make the map confident. ROS publishes maps as `nav_msgs/OccupancyGrid` with values 0 (free) to 100 (occupied) and −1 (unknown).

## Building a map from scans

The example drives a robot through a simulated room with a pillar, ray-traces each lidar beam into a grid with log-odds updates (including some noisy readings), and prints the resulting map:

```python
import numpy as np
rng = np.random.default_rng(8)
res, W, H = 0.1, 60, 30                                           # 10 cm cells, 6 m x 3 m area
truth = np.zeros((H, W), bool); truth[0, :] = truth[-1, :] = truth[:, 0] = truth[:, -1] = True
truth[12:16, 28:32] = True                                         # a pillar in the middle
logodds = np.zeros((H, W)); L_OCC, L_FREE = 0.85, -0.4
def cast(x, y, angle, max_r=4.0):
    for r in np.arange(0, max_r, res / 2):
        cx, cy = int((x + r * np.cos(angle)) / res), int((y + r * np.sin(angle)) / res)
        if truth[cy, cx]: return r
    return None
for x in np.arange(0.5, 5.6, 0.25):                                # robot drives along y = 0.8 m
    y = 0.8
    for angle in np.deg2rad(np.arange(0, 360, 3)):
        r = cast(x, y, angle)
        if r is None: continue
        r_meas = r + rng.normal(0, 0.03)
        if rng.random() < 0.02: r_meas = rng.uniform(0.2, r)       # occasional spurious short reading
        for rr in np.arange(0, r_meas - res / 2, res / 2):         # free cells along the beam
            logodds[int((y + rr * np.sin(angle)) / res), int((x + rr * np.cos(angle)) / res)] += L_FREE
        hx, hy = int((x + r_meas * np.cos(angle)) / res), int((y + r_meas * np.sin(angle)) / res)
        if 0 <= hx < W and 0 <= hy < H: logodds[hy, hx] += L_OCC
logodds = np.clip(logodds, -6, 6)
p = 1 - 1 / (1 + np.exp(logodds))
grid = np.where(np.abs(logodds) < 0.5, -1, np.where(p > 0.65, 100, 0))   # ROS convention
for row in grid[::-1][::2]: print("".join("#" if c == 100 else "." if c == 0 else " " for c in row))
known = grid != -1
print(f"cells known {known.mean():.0%}; agreement with ground truth where known {np.mean((grid[known] == 100) == truth[known]):.1%}")
```

```text
############################################################
#..........................................................#
#..........................................................#
#..........................................................#
#..........................................................#
#..........................................................#
#..........................................................#
#...........................#  #...........................#
#...........................# ##...........................#
#..........................................................#
#..........................................................#
#..........................................................#
#..........................................................#
#..........................................................#
#..........................................................#
cells known 99%; agreement with ground truth where known 100.0%
```

Walls (#) and free space (.) emerge clearly (every second row is printed). The pillar's faces are marked occupied, while its inside stays unknown (blank) because no beam ever reaches it; behind the pillar, the area was still observed because the robot drove past it and saw it from both sides. A robot that only looked from one spot would leave a large unknown shadow there. Spurious short readings are outvoted by many consistent beams, so the map agrees with the ground truth almost everywhere it's known. Here the robot's poses were known exactly; in reality they come from drifting odometry, which is where SLAM comes in.

## SLAM

SLAM estimates the robot's trajectory and the map together. Modern 2D SLAM (for example **slam_toolbox**, the default in Nav2, or Cartographer) uses **pose graphs**: nodes are robot poses, edges are constraints from odometry and from matching scans; when the robot recognises a place it visited before (**loop closure**), a constraint links the two poses and optimisation corrects the accumulated drift across the whole map. Visual SLAM (ORB-SLAM3, RTAB-Map) does the same with cameras, and 3D lidar SLAM (LIO-SAM, KISS-ICP-based pipelines) with point clouds.

Typical workflow: drive the robot around (teleoperation) with `slam_toolbox` running, watch the map in RViz, revisit areas for loop closures, then save the map (`ros2 run nav2_map_server map_saver_cli -f warehouse`) for later localisation (lesson 5.3).

## Common mistakes

- **Driving too fast** during mapping (motion blur in scans, odometry slip).
- **No loop closures**, so long corridors bend.
- **Mapping with people and moving objects** present.
- **Too coarse or too fine resolution** for the robot and space.
- **Ignoring glass and reflective surfaces** that lidar misses.

## Try it

After mapping a long hospital corridor, the saved map shows the corridor curving by 3 metres over 80 metres. What happened and how would you remap it?

Possible answer: accumulated odometry heading drift wasn't corrected because there were no loop closures in a long straight corridor with few distinct features (scan matching can slide along featureless corridors). Remap: drive slowly, include loops (return through a parallel corridor), calibrate odometry and fuse an IMU, tune scan-matching parameters, and if needed add distinctive features or markers; check the result against the building's floor plan.

## Summary

- Occupancy grids store the probability that each cell is occupied; beams mark free cells along their path and occupied cells at hits.
- Log-odds updates make maps robust to occasional wrong readings; unobserved cells stay unknown.
- SLAM estimates map and trajectory together; pose graphs with loop closures correct drift; slam_toolbox is Nav2's default.

## Key terms

- **Occupancy grid:** A map of cells with occupancy probabilities.
- **Log-odds:** log(p / (1 − p)), allowing additive updates.
- **Ray tracing:** Marking cells along a sensor beam.
- **SLAM:** Simultaneous localisation and mapping.
- **Loop closure:** Recognising a revisited place to correct drift.
