---
title: Gamma-correct image operations
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

Using Python with NumPy and Pillow (or another language):

1. Implement sRGB-to-linear and linear-to-sRGB conversion and test them round-trip on all 256 values.
2. Downscale a photo with fine detail (text, foliage, a checkerboard) by 4× two ways: averaging sRGB values directly, and converting to linear, averaging, converting back. Compare the results visually and by mean brightness.
3. Composite a semi-transparent logo over a photo with straight alpha and premultiplied alpha, in sRGB and in linear space; show the four results and explain the edge differences.
4. Write a short note on where your current tools (an image editor, a browser, a game engine) do these operations in linear or sRGB space.

## What to hand in

A link to your code and output images, and a text answer with your comparisons and note.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct conversions with tests | 4 |
| Clear downscaling comparison | 4 |
| Compositing experiment and explanation | 4 |
| Thoughtful tool note | 3 |
