---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan a rendering project from a brief
  - Show the course outcomes in a final quiz
skills: [rendering-fundamentals, real-time-graphics, ray-tracing-rendering]
sources:
  - title: "Akenine-Möller et al.: Real-Time Rendering (4th ed.)"
    url: https://www.realtimerendering.com/
  - title: "Pharr, Jakob and Humphreys: Physically Based Rendering (4th ed.)"
    url: https://pbr-book.org/
---

## You've reached the end

You can now explain and build rendering systems: distinguish raster and vector graphics, rasterisation and ray tracing; handle colour in linear light with sRGB encoding and correct compositing; transform 2-D and 3-D geometry with homogeneous matrices; project scenes through model, view and projection matrices; represent meshes and compute normals; rasterise triangles with edge functions, barycentric interpolation and depth buffers; shade with Lambert and Blinn–Phong; texture with mipmaps and avoid aliasing; use physically based metallic–roughness materials and tone mapping; explain the GPU pipeline, APIs and draw-call costs; write and debug shaders; use shadow maps, culling, LOD and deferred or clustered shading; ray trace spheres with shadows and reflections; path trace with Monte Carlo sampling and importance sampling; accelerate rays with BVHs; build and verify a small renderer; and keep frames within budget.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain rendering, handle colour, transform 2-D graphics |
| 2. 3D geometry and cameras | Project scenes, represent meshes, rasterise with depth |
| 3. Shading and materials | Light, texture and use PBR materials |
| 4. The GPU pipeline | Use the pipeline, write shaders, apply real-time techniques |
| 5. Ray tracing | Ray trace, path trace and accelerate with BVHs |
| 6. Putting it together | Build, verify and optimise a renderer |

## Planning a rendering project

From a brief, decide: real-time or offline? Target hardware and frame or render-time budget? Rasterisation, ray tracing or hybrid? Engine or custom renderer? Asset pipeline (glTF, USD) and material model (metallic–roughness)? Lighting approach (baked, real-time, global illumination)? Quality settings and scalability? How you will verify correctness (reference images, analytic tests) and profile performance?

## Where to go next

- **Courses here:** Game Development with a Game Engine, Linear Algebra for Computing, C++ Programming, Parallel and High-Performance Computing, Computer Vision, Building Apps with React (for WebGL/WebGPU front ends).
- **Practice:** follow *Ray Tracing in One Weekend*, write a software rasteriser (tinyrenderer), port lesson 4.2's shaders to WebGPU, or recreate a scene in Blender and compare renders.
- **Reading:** *Real-Time Rendering* (Akenine-Möller et al.), *Physically Based Rendering* (Pharr, Jakob, Humphreys; free online), *Fundamentals of Computer Graphics* (Marschner, Shirley), the GPU Gems and Ray Tracing Gems series (free).

## Key terms

- **Rasterisation:** Converting primitives to pixels.
- **Depth buffer:** Per-pixel nearest depth for visibility.
- **BRDF:** How a surface reflects light.
- **Shader:** A GPU program in the rendering pipeline.
- **Path tracing:** Monte Carlo simulation of light transport.
- **BVH:** A hierarchy accelerating ray queries.
