---
title: Count objects in video
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Record (or find openly licensed) a video of at least two minutes with moving objects to count: cars on a road, people passing a corridor (with permission and no identification), items on a conveyor or a toy track.

1. Detect objects per frame: background subtraction (`cv2.createBackgroundSubtractorMOG2`) with morphology, or a pretrained detector.
2. Track with an IoU or centroid tracker (extend the lesson's tracker with a Kalman filter or ByteTrack-style low-confidence matching).
3. Count objects crossing a virtual line in each direction.
4. Count by hand and report the error; analyse ID switches and missed or double counts.
5. Describe privacy measures if people appear.

## What to hand in

A link to your code and a short annotated output video or screenshots, and a text answer with results and analysis.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working detection | 3 |
| Tracking with sensible lifecycle | 5 |
| Accurate counting evaluated by hand | 4 |
| Analysis and privacy | 3 |
