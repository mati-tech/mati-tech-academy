---
title: Build a ROS 2 package
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

1. Install ROS 2 (a current LTS release) natively or in Docker and create a Python package.
2. Write a node that subscribes to a simulated `/scan` (from Gazebo's TurtleBot or a fake publisher), publishes `/cmd_vel`, and stops when an obstacle is closer than a parameterised distance.
3. Add a service to enable or disable motion and an action that drives forward a requested distance with feedback and cancellation.
4. Write a launch file and parameter YAML, and demonstrate everything with `ros2` CLI commands.

## What to hand in

A repository link, and a text answer with CLI output or screenshots showing each feature.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working publisher/subscriber with QoS | 4 |
| Service and action | 5 |
| Parameters and launch file | 3 |
| Demonstration | 3 |
