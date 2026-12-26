---
title: Safety, testing and deployment
module: 6
position: 2
minutes: 40
objectives:
  - Apply safety principles
  - Test robot software in simulation and on hardware
  - Deploy and monitor robots
skills: [ros2-development, robot-motion-control]
sources:
  - title: "ISO 10218-1:2025 Robotics, safety requirements for industrial robots"
    url: https://www.iso.org/standard/73933.html
  - title: "ISO 3691-4: Driverless industrial trucks and their systems"
    url: https://www.iso.org/standard/70660.html
  - title: "ROS 2 documentation: Testing"
    url: https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Testing/Testing-Main.html
---

## Why this matters

Robots are heavy, fast and work near people, so software bugs can injure someone. Safety in robotics isn't a feature added at the end; it's designed in from the start with **independent safety layers**, guided by standards (ISO 10218 for industrial robots, ISO/TS 15066 for collaborative operation, ISO 3691-4 for driverless trucks and AMRs, ISO 13482 for personal care robots) and risk assessment. Testing must go from unit tests to simulation to hardware, and deployment needs monitoring, updates and rollback like any production system.

## Safety principles

- **Risk assessment** (ISO 12100): identify hazards (collision, crushing, falling loads), estimate risk, reduce it in order: inherently safe design → safeguarding → information and training.
- **Independent safety functions**: emergency stops, safety-rated lidar protective fields, speed and separation monitoring and safe torque off are implemented in **safety-rated hardware** (safety PLCs, certified sensors and drives) with required performance levels (ISO 13849) or SILs (IEC 61508). General-purpose software like ROS is not safety-rated and must not be the only thing preventing injuries.
- **Fail safe**: loss of communication, sensor failure or a crashed node must lead to a safe stop.
- **Speed limits** near people and in zones; protective fields that scale with speed.

## Sizing a protective field

A safety lidar triggers a stop when something enters its protective field. The field must be long enough for the robot to stop before contact, including reaction time and braking distance; at higher speed the field grows quickly, which is why AMRs slow down in busy areas:

```python
def stopping_distance(v, reaction_s=0.15, decel=1.0, tolerance=0.10, sensor_error=0.05):
    # distance travelled during detection/reaction + braking distance + measurement tolerance + margin
    return v * reaction_s + v * v / (2 * decel) + sensor_error + tolerance
for v in [0.3, 0.6, 1.0, 1.2, 1.5, 2.0]:
    d = stopping_distance(v)
    print(f"speed {v:.1f} m/s -> protective field at least {d:.2f} m ahead ({d / stopping_distance(0.3):.1f}x the field at 0.3 m/s)")
loaded = stopping_distance(1.2, decel=0.6)
print(f"at 1.2 m/s with a heavy load (deceleration 0.6 m/s²): {loaded:.2f} m")
aisle_width, robot_width = 2.0, 0.7
print(f"in a {aisle_width} m aisle, a {loaded:.2f} m field ahead of a {robot_width} m wide robot keeps triggering on people passing: slow down there")
```

```text
speed 0.3 m/s -> protective field at least 0.24 m ahead (1.0x the field at 0.3 m/s)
speed 0.6 m/s -> protective field at least 0.42 m ahead (1.8x the field at 0.3 m/s)
speed 1.0 m/s -> protective field at least 0.80 m ahead (3.3x the field at 0.3 m/s)
speed 1.2 m/s -> protective field at least 1.05 m ahead (4.4x the field at 0.3 m/s)
speed 1.5 m/s -> protective field at least 1.50 m ahead (6.2x the field at 0.3 m/s)
speed 2.0 m/s -> protective field at least 2.45 m ahead (10.2x the field at 0.3 m/s)
at 1.2 m/s with a heavy load (deceleration 0.6 m/s²): 1.53 m
in a 2.0 m aisle, a 1.53 m field ahead of a 0.7 m wide robot keeps triggering on people passing: slow down there
```

Doubling speed roughly quadruples the braking part of the distance, so a robot at 2 m/s needs a field several times longer than at 0.3 m/s, and a loaded robot that brakes more gently needs even more. Real values come from measured stopping performance of the specific robot, per the standards, and the field sets are switched by speed by the safety controller.

## Testing robot software

| Level | What | Tools |
|---|---|---|
| Unit tests | Kinematics, filters, parsers, mission logic | pytest, gtest, `colcon test` |
| Integration tests | Nodes together: topics, services, actions, parameters | `launch_testing`, launch_pytest |
| Simulation tests | Full stack in Gazebo with scenarios (blocked aisles, people crossing, sensor failures) | Gazebo, scenario runners, CI pipelines |
| Data replay | Recorded bags through new code | ros2 bag, regression comparisons |
| Hardware-in-the-loop and field tests | Real robot, controlled area, then pilot sites | Test plans, safety supervisor |

Automate the first three in CI (lessons on CI/CD apply directly), test failure modes on purpose (kill a node, unplug a sensor, drop Wi-Fi), and document field test results.

## Deploying and operating

Ship software as versioned packages or containers; keep a rollback; update fleets gradually (one robot, then a few, then all); monitor health (CPU, temperatures, battery, topic rates, localisation quality, interventions); secure the robot (ROS 2 security with SROS2/DDS security, network segmentation, no default passwords, signed updates), since a compromised robot is a safety risk.

## Common mistakes

- **Relying on ROS software for safety functions.**
- **Fixed protective fields** that ignore speed and load.
- **Testing only happy paths.**
- **Updating the whole fleet at once.**
- **Leaving robots' networks and DDS traffic unprotected.**

## Try it

A team proposes to make their AMR stop for people "in software": the planner will stop when the depth camera detects a person. What's wrong with this as the only measure, and what should be added?

Possible answer: person detection in ROS on a general-purpose computer isn't safety-rated: it can miss people (lighting, occlusion, model errors), the node can crash or lag, and nothing guarantees a stop. Add a safety-rated lidar with speed-dependent protective fields wired to a safety controller that cuts motor power (safe torque off) independently of ROS, bumpers and emergency stops, and a risk assessment following ISO 3691-4. The camera-based slowdown can remain as a comfort and efficiency feature on top.

## Summary

- Safety starts with risk assessment and uses independent, safety-rated hardware for protective functions; ROS isn't a safety system.
- Protective fields must cover reaction and braking distances, which grow quickly with speed and load.
- Test from unit to simulation to field, including failure modes; deploy gradually with monitoring, rollback and security.

## Key terms

- **Risk assessment:** Identifying hazards and reducing risks systematically.
- **Protective field:** An area monitored by a safety sensor that triggers a stop.
- **Safety-rated:** Certified to perform safety functions with defined reliability.
- **Safe torque off:** A drive function that removes motor power safely.
- **Hardware-in-the-loop:** Testing software with real hardware components.
