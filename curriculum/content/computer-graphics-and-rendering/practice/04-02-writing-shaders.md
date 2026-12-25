---
title: Shader exercises
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

In WebGL, WebGPU, a desktop OpenGL/Vulkan program, Shadertoy or an engine's shader system:

1. Write a vertex and fragment shader pair that renders a textured, lit model with Blinn–Phong (or PBR) lighting, with correct sRGB handling of textures and output.
2. Add a procedural effect controlled by a time uniform (for example animated water ripples, a dissolve effect with a noise threshold, or a scanning hologram).
3. Implement a debug mode that outputs normals, UVs or depth as colours, selected by a uniform.
4. Capture a frame in RenderDoc (or the browser's tools) and report the cost of your draw calls and what the shader inputs look like for one pixel.

## What to hand in

A link to your code (and a live demo if possible), screenshots, and a text answer with the frame capture findings.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct lit, textured rendering | 5 |
| Working procedural effect | 3 |
| Useful debug views | 3 |
| Frame capture analysis | 4 |
