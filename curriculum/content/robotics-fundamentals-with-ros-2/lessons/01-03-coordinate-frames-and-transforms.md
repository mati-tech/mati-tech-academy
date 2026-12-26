---
title: Coordinate frames and transforms
module: 1
position: 3
minutes: 40
objectives:
  - Use rotation matrices and homogeneous transforms
  - Chain transforms between frames
  - Understand the ROS TF tree
skills: [ros2-development, robot-motion-control]
sources:
  - title: "ROS 2 documentation: tf2 tutorials"
    url: https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Tf2/Tf2-Main.html
  - title: "REP 105: Coordinate frames for mobile platforms"
    url: https://www.ros.org/reps/rep-0105.html
  - title: "Lynch and Park: Modern Robotics, chapter 3 (rigid-body motions)"
    url: https://hades.mech.northwestern.edu/index.php/Modern_Robotics
---

## Why this matters

Every measurement a robot makes is relative to something: the lidar sees an obstacle 2 m in front of **the lidar**, the camera sees a box in **camera** coordinates, the map stores walls in **map** coordinates. To avoid the obstacle or pick up the box, the robot must convert between these **frames** correctly, many times per second. Frame mistakes (wrong sign, swapped axes, missing offset) are among the most common bugs in robotics, and ROS 2's **tf2** library exists to manage them.

## Rotations and homogeneous transforms

In 2D, a frame's pose is a position (x, y) and heading θ. A point p in frame B is expressed in frame A by rotating and translating:

p_A = R(θ) p_B + t, with R(θ) = [[cos θ, −sin θ], [sin θ, cos θ]].

A **homogeneous transform** packs rotation and translation into one 3×3 matrix (4×4 in 3D), so chains of frames become matrix products: T_map_laser = T_map_odom · T_odom_base · T_base_laser. The inverse transform goes the other way. In 3D, rotations are usually stored as **quaternions** (four numbers, no gimbal lock) and shown as roll, pitch and yaw.

## Standard frames (REP 105)

- `map`: fixed world frame, globally consistent, may jump when localisation corrects.
- `odom`: continuous, smooth frame from odometry; drifts over time.
- `base_link`: attached to the robot body.
- Sensor frames such as `laser`, `camera_link`, fixed relative to `base_link` (from the robot's URDF description).

The **TF tree** links them: `map → odom → base_link → laser`. Localisation publishes map→odom, odometry publishes odom→base_link, and the robot description publishes base_link→laser.

## Transforming a lidar point to the map

The example builds this chain for a robot and converts an obstacle seen by the lidar into map coordinates, then checks the result by transforming back:

```python
import numpy as np
def T(x, y, theta_deg):
    th = np.deg2rad(theta_deg); c, s = np.cos(th), np.sin(th)
    return np.array([[c, -s, x], [s, c, y], [0, 0, 1.0]])
T_map_odom = T(0.30, -0.10, 2.0)          # localisation's correction of odometry drift
T_odom_base = T(4.00, 2.00, 90.0)          # odometry: robot at (4, 2) facing +y in the odom frame
T_base_laser = T(0.20, 0.00, 180.0)        # lidar mounted 20 cm ahead, facing backwards
p_laser = np.array([1.5, 0.0, 1.0])        # obstacle 1.5 m straight ahead of the lidar
T_map_laser = T_map_odom @ T_odom_base @ T_base_laser
p_map = T_map_laser @ p_laser
print("obstacle in base_link frame:", (T_base_laser @ p_laser)[:2].round(3))
print("obstacle in map frame:      ", p_map[:2].round(3))
back = np.linalg.inv(T_map_laser) @ p_map
print("transformed back to laser:  ", back[:2].round(3))
wrong = T_map_odom @ T_odom_base @ T(0.20, 0.0, 0.0) @ p_laser      # forgot the lidar faces backwards
print(f"if the lidar's 180 deg mounting is forgotten, the obstacle lands {np.linalg.norm(wrong[:2] - p_map[:2]):.2f} m away from the truth")
```

```text
obstacle in base_link frame: [-1.3  0. ]
obstacle in map frame:       [4.273 0.739]
transformed back to laser:   [1.5 0. ]
if the lidar's 180 deg mounting is forgotten, the obstacle lands 3.00 m away from the truth
```

The lidar faces backwards, so an obstacle "ahead of the lidar" is behind the robot; the robot faces +y in the odom frame, so "behind" is towards −y; then the small map correction shifts it slightly. Forgetting the 180° mounting puts the obstacle on the wrong side of the robot by about three metres: exactly the kind of bug that makes robots drive into things they "saw". In ROS 2, you don't multiply these by hand: tf2 keeps the tree, interpolates over time, and answers queries like `lookup_transform("map", "laser", time)`.

## Common mistakes

- **Mixing up transform direction** (T_A_B versus T_B_A).
- **Wrong sensor mounting** in the robot description.
- **Using the wrong timestamp** for a moving robot (transform at the time of the measurement, not now).
- **Degrees versus radians.**
- **Treating `odom` as globally correct** when it drifts.

## Try it

A camera mounted 0.5 m above and 0.1 m behind the robot's centre, tilted down 30°, sees a ball. Which frames and transforms do you need to know where the ball is in the map, and which ROS 2 components provide them?

Possible answer: camera optical frame → camera_link (fixed, from URDF; note optical frames use z forward), camera_link → base_link (fixed mounting: translation (−0.1, 0, 0.5), pitch 30° down, from URDF via robot_state_publisher), base_link → odom (from odometry), odom → map (from localisation, e.g. AMCL). Chain them at the image's timestamp with tf2 to get the ball's map position.

## Summary

- Measurements are relative to frames; homogeneous transforms rotate and translate points between them, and chains multiply.
- ROS uses standard frames (map, odom, base_link, sensor frames) linked in a TF tree.
- tf2 manages transforms over time; most frame bugs come from wrong direction, mounting or timestamps.

## Key terms

- **Frame:** A coordinate system attached to something (world, robot, sensor).
- **Homogeneous transform:** A matrix combining rotation and translation.
- **Quaternion:** A four-number representation of 3D rotation.
- **TF tree:** The tree of frames and transforms in ROS.
- **URDF:** Unified Robot Description Format, describing a robot's links and joints.
