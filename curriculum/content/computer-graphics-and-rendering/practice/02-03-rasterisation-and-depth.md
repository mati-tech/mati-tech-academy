---
title: Write a software rasteriser
kind: homework
submit: [link, text]
points: 15
minutes: 300
---

## Task

Write a software rasteriser that outputs PNG images (Python with NumPy, or C/C++/Rust for speed):

1. Load a mesh from an OBJ file (for example a teapot, bunny or your own Blender export).
2. Apply model, view and perspective projection matrices and the viewport transform; support a configurable camera.
3. Rasterise triangles with edge functions and a top-left fill rule; resolve visibility with a depth buffer; implement back-face culling.
4. Interpolate vertex normals with barycentric coordinates and shade with Lambert lighting in linear space; encode to sRGB on output.
5. Verify: render a sphere and compare covered pixel count with the analytic expectation; render the same scene with triangles in two different orders and check the images are identical.

## What to hand in

A link to your code and rendered images, and a text answer explaining the pipeline and your verification results.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct transforms and projection | 4 |
| Correct rasterisation with depth and culling | 5 |
| Correct shading and colour handling | 3 |
| Verification tests | 3 |
