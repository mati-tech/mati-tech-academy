---
title: A small path tracer
kind: homework
submit: [link, text]
points: 15
minutes: 300
---

## Task

Write a path tracer (following *Ray Tracing in One Weekend* is fine, in any language) that renders a Cornell-box-like scene (a box with a red and a green wall and a light in the ceiling) to PNG:

1. Diffuse (Lambertian) materials with cosine-weighted importance sampling; an emissive light; Russian roulette termination.
2. Add next-event estimation (direct light sampling) and compare noise at equal samples per pixel.
3. Render at 4, 16, 64 and 256 samples per pixel; measure noise against a high-sample reference (RMSE) and check the 1/√N trend.
4. Show colour bleeding (red and green tints on white surfaces) and explain it with the rendering equation.

## What to hand in

A link to your code and images, and a text answer with the noise measurements and explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct path tracer with importance sampling | 5 |
| Next-event estimation comparison | 4 |
| Noise measurements | 3 |
| Global illumination explanation | 3 |
