---
title: Map, plan and navigate in simulation
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

1. In Gazebo with a TurtleBot (or another simulated robot), build a map of a world with slam_toolbox and save it.
2. Launch Nav2 with the map; set the initial pose and send goals from RViz and from a Python script (`nav2_simple_commander`).
3. Change the robot footprint and inflation parameters and show how paths change near obstacles.
4. Add an obstacle not in the map during navigation and record how the robot reacts (bag file plus screenshots).

## What to hand in

A repository link with launch files, parameters and the map, and a text answer with screenshots and observations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Map quality | 3 |
| Working Nav2 navigation | 5 |
| Parameter experiments | 4 |
| Dynamic obstacle analysis | 3 |
