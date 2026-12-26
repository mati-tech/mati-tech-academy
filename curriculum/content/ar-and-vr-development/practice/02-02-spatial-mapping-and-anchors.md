---
title: Track markers and find planes
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Calibrate a webcam or phone camera with a chessboard or ChArUco board in OpenCV and report the intrinsics and reprojection error.
2. Detect a printed ArUco marker live (or in recorded video) and draw its axes; measure pose error against a tape measure at three distances.
3. Implement RANSAC plane detection on a point cloud (from a depth camera, a phone scan exported as PLY, or a synthetic scene) and report the planes found.
4. Explain where you would place anchors for an app showing labels on five objects in a room, and why.

## What to hand in

A link to your code, images or video and point cloud, and a text answer with measurements and your anchor plan.

## How it's graded

| Criterion | Points |
| --- | --- |
| Camera calibration | 3 |
| Marker pose with measured errors | 5 |
| Working RANSAC plane detection | 4 |
| Reasoned anchor plan | 3 |
