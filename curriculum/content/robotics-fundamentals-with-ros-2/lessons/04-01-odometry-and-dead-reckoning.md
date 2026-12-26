---
title: Odometry and dead reckoning
module: 4
position: 1
minutes: 35
objectives:
  - Estimate pose from wheel encoders
  - Explain drift
  - Combine odometry with other sensors
skills: [robot-estimation-navigation]
sources:
  - title: "Borenstein and Feng: UMBmark, measurement and correction of systematic odometry errors (1996)"
    url: https://deepblue.lib.umich.edu/handle/2027.42/86084
  - title: "ROS 2: robot_localization package"
    url: https://docs.ros.org/en/jazzy/p/robot_localization/
  - title: "REP 105: Coordinate frames for mobile platforms"
    url: https://www.ros.org/reps/rep-0105.html
---

## Why this matters

A robot needs to know where it is many times per second to control its motion. **Odometry** (or dead reckoning) estimates the pose by adding up small movements measured by wheel encoders, sometimes with an IMU or visual odometry. It's fast, smooth and always available, but every small error is added up forever, so the estimate **drifts**. Understanding the size and causes of drift explains why robots need maps and localisation (module 5), and how to reduce drift with calibration and sensor fusion.

## Computing odometry

Each cycle: read encoder ticks for both wheels, convert to distances (ticks / ticks_per_rev × 2πr), then:

- d = (d_R + d_L) / 2, Δθ = (d_R − d_L) / L
- x += d cos(θ + Δθ/2), y += d sin(θ + Δθ/2), θ += Δθ

This is published on `/odom` (`nav_msgs/Odometry`) and as the `odom → base_link` transform (lesson 1.3).

## Systematic and random errors

- **Systematic**: wrong wheel radius, unequal wheel diameters, wrong wheel separation. They bias every step the same way and grow steadily; calibration (for example the UMBmark square test) removes most of them.
- **Random**: slip, uneven floors, bumps, encoder resolution. They grow with distance, roughly like a random walk, and can't be calibrated away.
- **Heading errors are the worst**: a small heading error makes position error grow with every metre driven.

## Measuring drift

The example drives a robot around a 4 m square ten times, computing odometry from simulated encoder ticks with a 1% unequal wheel diameter (systematic error) and random slip:

```python
import math, random
random.seed(11)
r_nominal, L, ticks_per_rev = 0.05, 0.30, 4096
def run(laps, r_left_true=0.05 * 0.995, r_right_true=0.05 * 1.005, slip_sd=0.01):
    true = [0.0, 0.0, 0.0]; odo = [0.0, 0.0, 0.0]; errors = []
    for lap in range(laps):
        for seg in range(4):
            for action, amount, steps in [("straight", 4.0, 400), ("turn", math.pi / 2, 100)]:
                for _ in range(steps):
                    if action == "straight": wl = wr = amount / steps / r_nominal          # commanded wheel rotation (rad)
                    else: wl, wr = -amount * L / 2 / steps / r_nominal, amount * L / 2 / steps / r_nominal
                    dl_true = wl * r_left_true * (1 + random.gauss(0, slip_sd)); dr_true = wr * r_right_true * (1 + random.gauss(0, slip_sd))
                    tl, tr = round(wl / (2 * math.pi) * ticks_per_rev), round(wr / (2 * math.pi) * ticks_per_rev)   # encoders count wheel rotation
                    for pose, dl, dr in [(true, dl_true, dr_true), (odo, tl / ticks_per_rev * 2 * math.pi * r_nominal, tr / ticks_per_rev * 2 * math.pi * r_nominal)]:
                        d, dth = (dr + dl) / 2, (dr - dl) / L
                        pose[0] += d * math.cos(pose[2] + dth / 2); pose[1] += d * math.sin(pose[2] + dth / 2); pose[2] += dth
        errors.append(math.hypot(true[0] - odo[0], true[1] - odo[1]))
    return errors, (math.degrees(true[2] - odo[2]) + 180) % 360 - 180
errs, head = run(10)
for lap in (1, 2, 5, 10): print(f"after {lap:2d} laps ({16 * lap:3d} m driven): position error {errs[lap - 1]:.2f} m")
print(f"heading error after 10 laps (wrapped to ±180): {head:.1f} deg, about {abs(math.degrees((0.01 * 4.0) / L)) * 4:.0f} deg gained per lap")
errs_cal, head_cal = run(10, r_left_true=0.05, r_right_true=0.05)
print(f"with calibrated (equal) wheels, slip only: error after 10 laps {errs_cal[-1]:.2f} m, heading {head_cal:.1f} deg")
```

```text
after  1 laps ( 16 m driven): position error 1.32 m
after  2 laps ( 32 m driven): position error 2.48 m
after  5 laps ( 80 m driven): position error 4.95 m
after 10 laps (160 m driven): position error 3.64 m
heading error after 10 laps (wrapped to ±180): -87.4 deg, about 31 deg gained per lap
with calibrated (equal) wheels, slip only: error after 10 laps 1.56 m, heading -30.8 deg
```

A 1% difference in wheel diameters turns into more than a metre of error in the first lap, because each 4 m straight curves by several degrees and the heading error compounds (about 30° per lap). The position error doesn't grow neatly every lap, because the true path is now a slowly rotating loop that sometimes swings back towards the odometry estimate, but it stays large and unpredictable. Calibrating the wheels removes most of it, leaving the random slip error, which is smaller but still grows without bound. No amount of calibration makes odometry alone sufficient for long missions: it must be corrected by absolute measurements (lidar against a map, GPS, markers).

## Reducing and correcting drift

- Calibrate wheel radius and separation; keep tyres inflated and wheels clean.
- Fuse wheel odometry with an IMU's gyroscope for heading (gyros are good short-term; lesson 1.2) using `robot_localization`'s EKF (lesson 4.2).
- Add **visual or lidar odometry** (matching consecutive images or scans).
- Correct periodically with **localisation** against a map (lesson 5.3), which publishes map → odom so `odom` stays smooth while `map` stays accurate.

## Common mistakes

- **Expecting odometry to stay accurate** over long distances.
- **Not calibrating** wheel parameters.
- **Ignoring slip** during fast acceleration or on smooth floors.
- **Using odometry heading** when a gyro is available.
- **Mixing up odom and map frames** in navigation.

## Try it

A cleaning robot's map shows rooms "bending" more each time it drives the same long corridor. What's likely happening and what would you check first?

Possible answer: heading drift in odometry (from a systematic wheel diameter or separation error, or a gyro bias) bends straight corridors in the map, and mapping/localisation isn't correcting it enough. Check wheel calibration with a straight-line and rotation test, check the IMU's bias and whether it's fused, and make sure the mapping system uses loop closures (recognising the corridor when revisiting) to correct accumulated drift.

## Summary

- Odometry integrates wheel encoder motion into a pose estimate; it's smooth and fast but drifts.
- Systematic errors (calibration) grow steadily; random errors (slip) grow like a random walk; heading errors dominate.
- Calibrate, fuse with IMU and visual/lidar odometry, and correct with map-based localisation.

## Key terms

- **Odometry:** Estimating motion by integrating sensor-measured movement.
- **Dead reckoning:** Navigating from a known start using motion estimates.
- **Encoder ticks:** Counts from an encoder per wheel rotation.
- **Systematic error:** A consistent bias from wrong parameters.
- **Drift:** Growing error of an integrated estimate.
