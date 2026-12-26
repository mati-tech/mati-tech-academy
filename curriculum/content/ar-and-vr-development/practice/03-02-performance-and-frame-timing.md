---
title: Render stereo and meet the frame budget
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. Build a small XR scene (Unity, Unreal, Godot or WebXR with three.js) and run it in a headset or a simulator; confirm per-eye rendering and correct scale.
2. Capture frame timings on the target (headset or the most limited device you have) for one minute and report median, p99 and missed frames at the target refresh rate.
3. Apply at least three optimisations (foveation, batching, LODs, baked lighting, simpler shaders) and measure each one's effect.
4. If you can, add depth-based occlusion or a contact shadow in an AR scene and show before and after screenshots.

## What to hand in

A link to your project and captures, and a text answer with a table of measurements.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working stereo scene at correct scale | 4 |
| Frame-time measurements | 4 |
| Measured optimisations | 5 |
| Occlusion or shadow improvement | 2 |
