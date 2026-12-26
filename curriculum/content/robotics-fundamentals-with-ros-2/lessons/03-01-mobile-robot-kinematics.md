---
title: Mobile robot kinematics
module: 3
position: 1
minutes: 40
objectives:
  - Model a differential drive robot
  - Convert velocity commands to wheel speeds
  - Simulate robot motion
skills: [robot-motion-control]
sources:
  - title: "Siegwart, Nourbakhsh and Scaramuzza: Introduction to Autonomous Mobile Robots, chapter 3"
    url: https://mitpress.mit.edu/9780262015356/introduction-to-autonomous-mobile-robots/
  - title: "ros2_control: diff_drive_controller"
    url: https://control.ros.org/jazzy/doc/ros2_controllers/diff_drive_controller/doc/userdoc.html
  - title: "Lynch and Park: Modern Robotics, chapter 13 (wheeled mobile robots)"
    url: https://hades.mech.northwestern.edu/index.php/Modern_Robotics
---

## Why this matters

When a planner sends "drive forward at 0.3 m/s while turning left at 0.5 rad/s", something must turn that into individual wheel speeds, and when the wheels report how far they turned, something must turn that back into how the robot moved. **Kinematics** describes this relationship between wheel motion and robot motion. It's used in every mobile robot's controller and odometry, and its assumptions (no slip, known wheel radius and spacing) explain why odometry drifts.

## The differential drive model

Most indoor robots (TurtleBot, warehouse AMRs, robot vacuums) have two driven wheels on one axle and passive castors. With wheel radius r, wheel separation (track) L, and wheel angular speeds ω_L, ω_R:

- Linear velocity: v = r (ω_R + ω_L) / 2
- Angular velocity: ω = r (ω_R − ω_L) / L

And the **inverse kinematics** used by the controller:

- ω_R = (v + ω L / 2) / r, ω_L = (v − ω L / 2) / r

The robot's pose (x, y, θ) changes as ẋ = v cos θ, ẏ = v sin θ, θ̇ = ω. A differential drive robot can't move sideways (a **non-holonomic** constraint), which shapes how it must plan paths. Other drive types: Ackermann steering (cars), omnidirectional and mecanum wheels (can move sideways), legs.

## Commands to wheels and back

The example converts velocity commands (a ROS `Twist` on `/cmd_vel`) into wheel speeds for a robot with TurtleBot-like dimensions, applies wheel speed limits, and simulates driving a square:

```python
import math
r, L, max_wheel = 0.033, 0.16, 7.0                # wheel radius m, track m, max wheel speed rad/s
def twist_to_wheels(v, w):
    wr, wl = (v + w * L / 2) / r, (v - w * L / 2) / r
    scale = max(1.0, abs(wr) / max_wheel, abs(wl) / max_wheel)      # keep the curvature, reduce speed if a wheel saturates
    return wl / scale, wr / scale
def wheels_to_twist(wl, wr): return r * (wr + wl) / 2, r * (wr - wl) / L
for v, w in [(0.2, 0.0), (0.0, 1.0), (0.15, 0.8), (0.22, 2.5)]:
    wl, wr = twist_to_wheels(v, w); v2, w2 = wheels_to_twist(wl, wr)
    print(f"cmd v={v:.2f} m/s w={w:.1f} rad/s -> wheels L={wl:5.2f} R={wr:5.2f} rad/s -> achieved v={v2:.3f} w={w2:.2f}")
x = y = th = 0.0; dt = 0.01
for leg in range(4):                              # drive a 1 m square: straight 5 s at 0.2 m/s, turn 90 deg at 1 rad/s
    for v, w, dur in [(0.2, 0.0, 5.0), (0.0, 1.0, math.pi / 2)]:
        wl, wr = twist_to_wheels(v, w)
        for _ in range(int(round(dur / dt))):
            vv, ww = wheels_to_twist(wl, wr)
            x += vv * math.cos(th) * dt; y += vv * math.sin(th) * dt; th += ww * dt
print(f"after the square: x={x:.3f} m, y={y:.3f} m, heading={math.degrees(th) % 360:.1f} deg (ideal 0, 0, 0)")
```

```text
cmd v=0.20 m/s w=0.0 rad/s -> wheels L= 6.06 R= 6.06 rad/s -> achieved v=0.200 w=0.00
cmd v=0.00 m/s w=1.0 rad/s -> wheels L=-2.42 R= 2.42 rad/s -> achieved v=0.000 w=1.00
cmd v=0.15 m/s w=0.8 rad/s -> wheels L= 2.61 R= 6.48 rad/s -> achieved v=0.150 w=0.80
cmd v=0.22 m/s w=2.5 rad/s -> wheels L= 0.33 R= 7.00 rad/s -> achieved v=0.121 w=1.38
after the square: x=-0.002 m, y=0.002 m, heading=359.8 deg (ideal 0, 0, 0)
```

The last command asks for more turning than the wheels can deliver; scaling both wheels down keeps the requested curvature (the path's shape) but reduces speed, which is usually safer than clipping one wheel and changing the path. The square ends almost exactly where it started in this ideal model; the small error comes only from the discrete time steps. On a real robot, slip, unequal wheel sizes and an imprecise track width make the error much larger, which is why odometry drifts (lesson 4.1). In ROS 2, `ros2_control`'s `diff_drive_controller` does this conversion and publishes odometry, configured with `wheel_radius` and `wheel_separation` parameters.

## Common mistakes

- **Wrong wheel radius or separation** in parameters (calibrate them!).
- **Clipping wheel speeds independently**, distorting the path.
- **Ignoring acceleration limits**, causing wheel slip.
- **Forgetting non-holonomic constraints** in planning (the robot can't slide sideways).
- **Degrees versus radians** in angular velocity.

## Try it

Your robot's odometry says it turned 360°, but it actually turned 350°. Which parameter is probably wrong, in which direction, and how do you calibrate it?

Possible answer: the wheel separation L (or the wheel radius ratio). The odometry computes ω = r (ω_R − ω_L) / L; it overestimated the rotation, so the configured L is too small (the effective track is wider, often because tyres contact the floor further out). Calibrate by commanding several full rotations on the spot, measuring the real angle (with a mark on the floor or a lidar against a wall), and scaling L by measured/odometry ratio; calibrate the wheel radius separately by driving a measured straight distance.

## Summary

- Differential drive kinematics links wheel speeds to linear and angular velocity, and inverse kinematics turns velocity commands into wheel speeds.
- Robot pose integrates v and ω over time; differential drive robots are non-holonomic.
- Respect wheel limits by scaling commands, and calibrate wheel radius and separation to limit odometry error.

## Key terms

- **Kinematics:** The geometry of motion without forces.
- **Differential drive:** Two independently driven wheels on one axle.
- **Wheel separation (track):** Distance between the drive wheels.
- **Non-holonomic constraint:** A restriction on directions of motion, such as no sideways movement.
- **Twist:** A message with linear and angular velocity.
