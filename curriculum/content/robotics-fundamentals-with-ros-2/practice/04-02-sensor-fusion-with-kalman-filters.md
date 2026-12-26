---
title: Fuse odometry, IMU and position fixes
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. Simulate (or record from a robot) wheel odometry with drift, a gyro with bias, and occasional absolute position fixes with noise and outliers.
2. Implement an EKF for a planar robot (x, y, θ) fusing them, with outlier rejection based on the innovation.
3. Compare errors against ground truth for odometry alone, fixes alone and the filter; check whether errors stay within the filter's uncertainty bounds.
4. Optionally, configure `robot_localization` in ROS 2 to do the same with a bag file.

## What to hand in

A link to your code and plots, and a text answer with error statistics and tuning notes.

## How it's graded

| Criterion | Points |
| --- | --- |
| Realistic simulation or data | 3 |
| Correct EKF with outlier rejection | 5 |
| Comparison and consistency checks | 4 |
| Tuning discussion | 3 |
