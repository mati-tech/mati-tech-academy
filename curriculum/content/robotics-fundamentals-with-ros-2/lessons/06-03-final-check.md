---
title: Final check
module: 6
position: 3
minutes: 40
objectives:
  - Review the main ideas of the whole course
  - Plan a robot software project
  - Show the course outcomes in a final quiz
skills: [ros2-development, robot-motion-control, robot-estimation-navigation]
sources:
  - title: "ROS 2 documentation"
    url: https://docs.ros.org/en/jazzy/index.html
  - title: "Nav2 documentation"
    url: https://docs.nav2.org/
  - title: "Thrun, Burgard and Fox: Probabilistic Robotics"
    url: https://mitpress.mit.edu/9780262201629/probabilistic-robotics/
---

## Why this matters

You've followed a robot from its sensors and motors to a working, safe, measured system: frames and transforms, the ROS 2 graph, simulation and tools, kinematics and control, odometry, sensor fusion and perception, mapping, planning and localisation, a real deployment and safety. This lesson ties them into a project plan and ends with the final quiz.

## The course in one page

| Module | Key ideas |
|---|---|
| 1. Foundations | Sense-plan-act and feedback; sensor noise, bias and drift; homogeneous transforms, standard frames and TF |
| 2. ROS 2 | Nodes, topics and QoS; services, actions and parameters; launch files, CLI tools, bags and Gazebo |
| 3. Motion | Differential drive kinematics and wheel limits; PID with anti-windup; arm FK/IK, workspaces and singularities |
| 4. Estimation | Odometry drift and calibration; Kalman filter predict/update; lidar processing and camera perception |
| 5. Navigation | Occupancy grids and SLAM; A* on inflated costmaps; particle-filter localisation and Nav2 |
| 6. Practice | Operational KPIs and failure causes; independent safety, protective fields, testing and deployment |

## Worked example: a project plan

**Situation:** a university wants a robot that guides visitors from the entrance to labs in a building with two floors, glass walls and a lift.

1. **Requirements and risks**: walking speed (≤ 1 m/s), crowds at lecture changes, glass, a lift, accessibility for wheelchair users; risk assessment per ISO 13482 for robots near the public.
2. **Hardware**: differential drive base, 2D safety lidar plus a 3D depth camera (glass and overhangs), bumpers, e-stop, touchscreen, IMU.
3. **Software**: ROS 2 LTS with ros2_control, robot_localization, slam_toolbox mapping per floor, AMCL, Nav2 with speed-limit zones near entrances, keep-out zones near stairs, a lift integration via a building API (an action "ride lift to floor 2").
4. **Interaction**: a mission node with a behaviour tree: greet, ask destination, guide, wait if the visitor falls behind (person tracking), return to base.
5. **Testing**: unit and launch tests in CI; Gazebo world of the building with simulated crowds; bag replays from trial runs; supervised field tests during quiet hours, then busy hours.
6. **Safety and operations**: independent protective fields and e-stop; remote monitoring of interventions, localisation quality and battery; staged updates.
7. **Measures**: guided trips completed without help, average trip time, interventions per day, visitor satisfaction.

## Common mistakes

- **Starting with algorithms** before requirements, environment and safety.
- **Untested edge cases**: glass, lifts, crowds, doors.
- **Single-sensor dependence.**
- **No metrics** from real operation.
- **Software-only safety.**

## Try it

In six lines, plan a ROS 2 project for an agricultural robot that drives along crop rows to photograph plants.

Possible answer: (1) requirements: row spacing, speed, terrain, weather, battery range, photo quality; risk assessment for people and animals nearby; (2) sensors: RTK-GNSS plus IMU and wheel odometry fused with robot_localization, a camera for row following and plant photos, lidar or depth for obstacles; (3) navigation: GNSS waypoints for headland turns, camera- or lidar-based row following with a PID or MPC controller, Nav2 with a GNSS-based global frame; (4) mission node: start row, follow, capture images with geotags, turn, next row; (5) testing in simulation with a field model, then on a test plot; (6) safety: e-stops, speed limits, geofence, remote monitoring.

## Where to go next

- Courses here: Embedded Systems Programming, IoT Systems and Edge Computing, Computer Vision, Deep Learning, C++ Programming (most ROS 2 performance-critical code is C++), Linear Algebra for Computing.
- Practice: ROS 2 tutorials and the TurtleBot3 or TurtleBot4 simulation; Nav2 and MoveIt tutorials; robotics competitions (RoboCup, Eurobot, F1TENTH); contribute to an open-source ROS 2 package.
- Reading: *Probabilistic Robotics* (Thrun, Burgard, Fox), *Modern Robotics* (Lynch and Park, free with videos), *Introduction to Autonomous Mobile Robots* (Siegwart et al.).

## Summary

- Robots combine sensing, estimation, planning and control in loops, organised in ROS 2 as nodes communicating through topics, services and actions.
- Uncertainty is handled with feedback, filtering and probabilistic mapping and localisation; Nav2 and MoveIt package these capabilities.
- Real robots succeed through careful requirements, testing, independent safety and operational measurement.

## Key terms

- **Behaviour tree:** A structure organising robot behaviours and recoveries.
- **LTS release:** A long-term support ROS 2 distribution.
- **Geofence:** A virtual boundary the robot must not cross.
- **RTK-GNSS:** High-precision satellite positioning with correction data.
- **MPC:** Model predictive control.
