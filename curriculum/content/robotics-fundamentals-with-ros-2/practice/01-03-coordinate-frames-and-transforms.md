---
title: Work with frames and transforms
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

1. Write a small library for 2D homogeneous transforms (create, compose, invert, apply to points) with unit tests.
2. Model a robot with a lidar and a camera mounted at given offsets and angles; transform sensor detections into the map frame for three robot poses.
3. Write a minimal URDF for the robot and, if you have ROS 2, display its TF tree with `robot_state_publisher` and `view_frames`.
4. Describe one frame bug you introduced on purpose and how you detected it.

## What to hand in

A link to your code and URDF, and a text answer with results and your bug description.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct transform library with tests | 5 |
| Correct sensor-to-map transforms | 4 |
| URDF and TF tree | 3 |
| Bug analysis | 3 |
