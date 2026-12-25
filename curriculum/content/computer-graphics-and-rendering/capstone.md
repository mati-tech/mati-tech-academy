---
title: "Capstone: a renderer of your own"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Build a renderer that produces convincing images of a scene of your choice, either a real-time renderer (on the GPU with WebGPU, WebGL, OpenGL, Vulkan, Metal or Direct3D, or an engine's custom rendering features) or an offline physically based path tracer. Document how it works, how you verified it and how it performs.

## Requirements

**Scene and pipeline (20 points)**

- A scene with at least three meshes loaded from files (glTF or OBJ), a camera with controls or a camera path, and correct transforms; a clear description of your pipeline.

**Materials and lighting (25 points)**

- Physically based metallic–roughness materials with textures (base colour, normal, roughness), correct colour handling (linear lighting, sRGB textures and output, tone mapping), and at least one shadowing technique (shadow maps or shadow rays).

**Advanced feature (20 points)**

- At least one of: path-traced global illumination with importance sampling and a BVH; deferred or clustered shading with many lights; cascaded shadow maps with filtering; image-based lighting; temporal anti-aliasing; a mesh LOD system.

**Verification and performance (25 points)**

- Analytic or reference-image tests; for real-time, frame-time measurements on target hardware with a breakdown by pass and one optimisation shown; for offline, render time and noise against samples, and a BVH speed-up measurement.

**Report (10 points)**

- A 5–8 page report with images, design decisions, results and what you'd improve.

## What to hand in

A repository link with code, assets (or instructions to obtain them), images or video, and the report.

## How it's graded

| Criterion | Points |
| --- | --- |
| Scene and pipeline | 20 |
| Materials and lighting | 25 |
| Advanced feature | 20 |
| Verification and performance | 25 |
| Report | 10 |
