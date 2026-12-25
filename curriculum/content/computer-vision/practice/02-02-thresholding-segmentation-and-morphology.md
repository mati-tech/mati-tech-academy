---
title: Count and measure objects
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Photograph 20–50 small objects (coins, beans, screws, pills) on a plain background, including some that touch, with a reference object of known size. Take at least five photos under different lighting.

1. Build a pipeline: blur, threshold (compare global, Otsu and adaptive), morphology, distance transform + watershed for touching objects, connected components.
2. Convert areas to real sizes using the reference object.
3. Count by hand for each photo and report the pipeline's counting error and size error.
4. Describe the failure cases and what you changed to fix them.

## What to hand in

A link to your code and photos, and a text answer with results per photo and the failure analysis.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working pipeline including watershed | 5 |
| Correct calibration to real units | 3 |
| Honest evaluation against hand counts | 4 |
| Insightful failure analysis | 3 |
