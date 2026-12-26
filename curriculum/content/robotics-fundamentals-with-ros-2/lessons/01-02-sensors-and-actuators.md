---
title: Sensors and actuators
module: 1
position: 2
minutes: 35
objectives:
  - Describe common robot sensors
  - Explain motors and actuators
  - Account for noise and limits
skills: [robot-estimation-navigation]
sources:
  - title: "Siegwart, Nourbakhsh and Scaramuzza: Introduction to Autonomous Mobile Robots"
    url: https://mitpress.mit.edu/9780262015356/introduction-to-autonomous-mobile-robots/
  - title: "ROS 2 common interfaces: sensor_msgs"
    url: https://docs.ros.org/en/jazzy/p/sensor_msgs/
  - title: "Allan variance for IMU characterisation (IEEE Std 952)"
    url: https://standards.ieee.org/ieee/952/4171/
---

## Why this matters

A robot only knows what its sensors tell it and can only do what its actuators allow. Every sensor has noise, bias, range limits and failure modes, and every motor has limits on speed, torque and precision. Software that assumes perfect sensors and instant motors fails in the real world. Knowing each device's strengths and weaknesses lets you choose the right sensors, combine them (lesson 4.2) and design control that respects physical limits.

## Common sensors

| Sensor | Measures | Strengths | Weaknesses |
|---|---|---|---|
| **Wheel encoders** | Wheel rotation | Cheap, high rate | Drift from slip; no absolute position |
| **IMU** (accelerometer + gyroscope, often magnetometer) | Acceleration, angular velocity, orientation | High rate, works anywhere | Gyro bias drifts; double-integrating acceleration explodes errors |
| **2D/3D lidar** | Distances by laser time of flight | Accurate ranges, works in the dark | Struggles with glass, mirrors, black surfaces; cost |
| **Cameras** (mono, stereo, RGB-D) | Images, depth | Rich information, cheap | Lighting, computation, depth noise |
| **Ultrasonic / ToF / bumpers** | Short-range distance, contact | Cheap safety backup | Wide beams, low resolution |
| **GNSS (GPS)** | Global position outdoors | Absolute position | Metres of error, none indoors, multipath in cities |
| **Force/torque sensors** | Contact forces | Safe manipulation | Noise, calibration |

ROS 2 has standard message types for these in `sensor_msgs` (LaserScan, Imu, Image, PointCloud2, JointState), so drivers and algorithms from different vendors fit together.

## Actuators

- **DC motors** with gearboxes and encoders: wheels, simple joints; controlled by PWM through motor drivers.
- **Brushless DC (BLDC) motors**: efficient, used in drones and modern robots; need electronic commutation.
- **Servo motors**: integrated position control (hobby servos to industrial servo drives).
- **Stepper motors**: open-loop positioning (3D printers); can lose steps under load.
- **Hydraulic and pneumatic actuators**: high force (excavators, grippers).

Limits matter: maximum speed and acceleration, torque, backlash in gears, and delays between command and motion.

## Seeing noise and drift

The example simulates a robot standing still for two minutes and integrates its gyroscope to estimate heading, with realistic noise and a small bias, and shows a lidar reading near a glass wall:

```python
import numpy as np
rng = np.random.default_rng(7)
rate, seconds = 100, 120                                      # 100 Hz IMU
bias = np.deg2rad(0.02)                                       # 0.02 deg/s gyro bias (a decent MEMS IMU)
gyro = bias + rng.normal(0, np.deg2rad(0.1), rate * seconds)  # robot is NOT rotating
heading = np.cumsum(gyro) / rate
for t in (10, 60, 120):
    print(f"after {t:3d} s standing still, integrated heading error {np.rad2deg(heading[t * rate - 1]):+.2f} deg")
acc = rng.normal(0, 0.02, rate * seconds) + 0.005             # 0.005 m/s^2 accelerometer bias
pos = np.cumsum(np.cumsum(acc) / rate) / rate                 # double integration
print(f"double-integrated accelerometer after 120 s: position error {pos[-1]:.1f} m")
true_dist = np.array([2.0, 2.0, 2.0, 2.0, 2.0])               # a glass wall 2 m away, 5 beams
returns = np.array([2.01, 1.99, np.inf, 6.8, 2.02])           # beams 3-4 pass through or reflect off the glass
print("lidar beams at a glass wall:", returns, "-> invalid or wrong:", int(np.sum(np.abs(returns - true_dist) > 0.1)))
```

```text
after  10 s standing still, integrated heading error +0.13 deg
after  60 s standing still, integrated heading error +1.11 deg
after 120 s standing still, integrated heading error +2.26 deg
double-integrated accelerometer after 120 s: position error 36.4 m
lidar beams at a glass wall: [2.01 1.99  inf 6.8  2.02] -> invalid or wrong: 2
```

A tiny gyro bias turns into degrees of heading error within minutes, and integrating an accelerometer twice drifts by tens of metres in two minutes, which is why IMUs are fused with other sensors rather than used alone for position. The lidar beams through and off the glass return nothing or a far reflection, so the wall partly disappears from the robot's view; that's why many robots add ultrasonic or ToF sensors and conservative maps near glass.

## Choosing sensors

Combine complementary sensors: encoders and IMU for smooth short-term motion, lidar or cameras for absolute corrections against a map, bumpers and short-range sensors as safety backups. Check mounting, field of view, update rate, latency, calibration (camera intrinsics, lidar-to-base transform) and time synchronisation between sensors.

## Common mistakes

- **Trusting a single sensor** for position.
- **Ignoring bias and drift.**
- **Wrong units or frames** in sensor data.
- **Unsynchronised timestamps** between sensors.
- **Commanding beyond actuator limits**, causing saturation and stalls.

## Try it

An outdoor delivery robot uses GPS and wheel odometry. In a narrow street with tall buildings, its position jumps by 10 metres. Explain why and propose improvements.

Possible answer: GPS multipath (signals reflecting off buildings) and fewer visible satellites cause large, sudden errors in urban canyons. Improvements: fuse GPS with odometry and IMU in a filter that rejects measurements inconsistent with motion (lesson 4.2), add lidar or camera localisation against a map of the route, use RTK-GNSS or dual-frequency receivers, and slow down or stop when uncertainty is high.

## Summary

- Robots use encoders, IMUs, lidar, cameras, short-range sensors, GNSS and force sensors, each with specific strengths and failure modes.
- Actuators (DC, BLDC, servo, stepper, hydraulic) have limits on speed, torque and precision that control must respect.
- Noise, bias and drift accumulate when integrated; complementary sensors and fusion handle them.

## Key terms

- **Encoder:** A sensor measuring rotation.
- **IMU:** Inertial measurement unit (accelerometer, gyroscope).
- **Lidar:** Laser-based distance sensor.
- **Bias:** A constant offset in a sensor's readings.
- **Drift:** Growing error from integrating noisy or biased measurements.
