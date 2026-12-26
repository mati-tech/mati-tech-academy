---
title: "Capstone: an autonomous robot application"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Build a complete ROS 2 robot application in simulation (Gazebo with TurtleBot or your own URDF robot) and, if you have access, on a real robot. Examples: a delivery robot visiting stations on request, a patrol robot reporting anomalies, a guide robot, or a mobile manipulator picking objects with MoveIt.

## Requirements

**Design (15 points)**

- Requirements, environment, risk assessment summary and architecture (nodes, topics, services, actions, TF tree).

**Implementation (35 points)**

- Your own ROS 2 packages with at least: a custom node using topics, a service and an action; parameters and launch files; integration with Nav2 (or MoveIt) including localisation on a map you built.

**Estimation and control (15 points)**

- At least one component you implemented and evaluated yourself: a controller, a filter, a perception step (lidar clustering, marker detection) or a planner plug-in.

**Testing and metrics (25 points)**

- Unit and launch tests, simulation scenarios including failures, recorded bags, and measured KPIs (mission success rate, time, interventions) over at least 30 missions.

**Report and demo (10 points)**

- A 4–6 page report and a video demonstration.

## What to hand in

A repository link with packages, launch files, worlds, maps, tests and the report, plus a video link and a short text summary.

## How it's graded

| Criterion | Points |
| --- | --- |
| Design | 15 |
| Implementation | 35 |
| Estimation and control | 15 |
| Testing and metrics | 25 |
| Report and demo | 10 |
