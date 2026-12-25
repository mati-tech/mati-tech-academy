---
title: Implement a PBR material
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Extend your rasteriser (or a WebGL/WebGPU or engine shader) with a physically based material:

1. Implement Cook–Torrance specular (GGX distribution, Smith geometry, Schlick Fresnel) and Lambert diffuse with the metallic–roughness model.
2. Render a grid of spheres varying roughness (columns) and metallic (rows) under one light, and the same grid lit by a simple environment (for example a few directional lights approximating sky and sun).
3. Add a tone-mapping operator (Reinhard or an ACES approximation) and compare with clipping.
4. Check energy conservation numerically for your diffuse and specular terms at several roughness values (Monte Carlo integration of the BRDF times cosine).

## What to hand in

A link to your code and images, and a text answer with your energy checks and observations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct BRDF implementation | 5 |
| Material grid renders | 3 |
| Tone mapping comparison | 3 |
| Energy conservation checks | 4 |
