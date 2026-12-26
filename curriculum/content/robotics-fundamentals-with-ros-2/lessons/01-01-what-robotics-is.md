---
title: What robotics is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe the sense-plan-act loop
  - Recognise types of robots and their uses
  - Explain why robot software is hard
skills: [robot-motion-control]
sources:
  - title: "Lynch and Park: Modern Robotics"
    url: https://hades.mech.northwestern.edu/index.php/Modern_Robotics
  - title: "International Federation of Robotics: World Robotics reports"
    url: https://ifr.org/worldrobotics/
  - title: "ROS 2 documentation"
    url: https://docs.ros.org/en/jazzy/index.html
---

## Why this matters

Robots now pick goods in warehouses, deliver parcels on pavements, weld cars, assist surgeons, inspect pipelines, vacuum homes and explore Mars. The International Federation of Robotics counts millions of industrial robots in operation worldwide, and service robots are growing quickly. Building them takes software that connects the physical world (noisy sensors, imperfect motors, people walking by) to decisions made in milliseconds. This course teaches the core ideas of that software and the tool most robots use to organise it: **ROS 2**, the Robot Operating System.

## Sense, plan, act

Almost every robot runs a loop:

1. **Sense**: read sensors (encoders, lidar, cameras, IMUs) and estimate the state of itself and the world.
2. **Plan**: decide what to do (where to go, how to grasp, which task next).
3. **Act**: send commands to motors and other actuators.

The loop repeats many times per second. Modern robots run several loops at different rates: motor control at 1 kHz, obstacle avoidance at 20 Hz, task planning every few seconds.

## Kinds of robots

| Type | Examples | Typical software challenges |
|---|---|---|
| Industrial arms | Welding, assembly, palletising | Precise kinematics, cycle time, safety cells |
| Mobile robots (AMRs) | Warehouse carts, delivery robots, vacuum cleaners | Mapping, localisation, path planning among people |
| Collaborative robots (cobots) | Arms working next to people | Force limits, safety-rated monitoring |
| Field robots | Agriculture, mining, inspection drones | Rough terrain, GPS-denied navigation, weather |
| Humanoids and legged robots | Research, logistics trials | Balance, whole-body control |

## Feedback in a few lines

The core trick of robotics is **feedback**: measure, compare with the goal, correct. The example drives a simulated robot towards a point 5 metres ahead, once by blindly sending a fixed command for a calculated time (open loop), and once by repeatedly measuring its position and correcting (closed loop), with wheel slip and sensor noise in both cases:

```python
import random
random.seed(4)
def drive(closed_loop, target=5.0, dt=0.1, steps=250):
    x = 0.0
    for _ in range(steps):
        measured = x + random.gauss(0, 0.02)                       # noisy position sensor
        if closed_loop: v = max(-0.5, min(0.5, 0.8 * (target - measured)))   # correct towards the goal
        else: v = 0.5 if _ < target / (0.5 * dt) else 0.0          # plan: 0.5 m/s for 10 s, then stop
        slip = random.uniform(0.85, 1.0)                           # wheels slip on a dusty floor
        x += v * slip * dt
    return x
for mode in (False, True):
    finals = [drive(mode) for _ in range(5)]
    print(f"{'closed loop' if mode else 'open loop  '}: final positions {[round(f, 2) for f in finals]}")
```

```text
open loop  : final positions [4.64, 4.61, 4.63, 4.61, 4.59]
closed loop: final positions [5.0, 5.0, 4.99, 5.0, 5.0]
```

Open loop stops short every time because slip loses distance it never notices; closed loop measures the error and keeps correcting until it's within a few centimetres despite slip and noise. Most of this course builds on that idea, with better models, better estimates and better plans.

## Why robot software is hard

- **Uncertainty everywhere**: sensors are noisy, maps are incomplete, wheels slip, people move.
- **Real time**: late answers are wrong answers; a control loop that misses its deadline can crash the robot.
- **Concurrency**: many processes (drivers, perception, planning) run at once and must communicate reliably.
- **Safety**: software mistakes move heavy hardware near people.
- **Testing**: you can't unit-test the real world; simulation helps but never matches reality exactly ("sim-to-real gap").

ROS 2 addresses the integration part: it provides a standard way for many programs to exchange data, plus tools, drivers and algorithms (navigation, manipulation, perception) reused across thousands of robots.

## Common mistakes

- **Open-loop thinking**: assuming commands are executed exactly.
- **Ignoring units and frames** (millimetres versus metres, robot versus map frame).
- **Testing only in simulation.**
- **Treating safety as an afterthought.**
- **Writing everything from scratch** instead of using ROS 2 packages.

## Try it

A robot vacuum keeps bumping into the same chair leg. Describe one possible failure in each part of the sense-plan-act loop.

Possible answer: sense: the thin chair leg falls between lidar beams or below the bumper sensor's height, so it isn't detected; plan: the map marks the area as free because earlier scans missed the leg, so the planner keeps choosing the same path; act: wheel slip on a rug makes the robot drift into the leg even though the plan avoided it. Fixes: add short-range sensors (cliff/bump, ToF), mark obstacles on contact in the map, and use feedback from odometry and lidar to correct drift.

## Summary

- Robots run sense-plan-act loops, often several at different rates.
- Feedback (closed-loop control) corrects for slip, noise and model errors that open-loop commands can't.
- Robot software is hard because of uncertainty, real-time demands, concurrency, safety and testing; ROS 2 provides a standard framework.

## Key terms

- **Sense-plan-act:** The basic loop of robot behaviour.
- **Open loop / closed loop:** Acting without / with feedback from measurements.
- **AMR:** Autonomous mobile robot.
- **Cobot:** A robot designed to work safely near people.
- **Sim-to-real gap:** Differences between simulated and real behaviour.
