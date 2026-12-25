---
title: The GPU rendering pipeline
module: 4
position: 1
minutes: 35
objectives:
  - Describe vertex, rasterisation and fragment stages
  - Compare graphics APIs
  - Explain draw calls and state
skills: [real-time-graphics]
sources:
  - title: "Fabian Giesen: A trip through the graphics pipeline"
    url: https://fgiesen.wordpress.com/2011/07/09/a-trip-through-the-graphics-pipeline-2011-index/
  - title: "Khronos: Vulkan specification"
    url: https://registry.khronos.org/vulkan/
  - title: "W3C: WebGPU specification"
    url: https://www.w3.org/TR/webgpu/
---

## Why this matters

Everything from modules 1–3 (transforms, rasterisation, depth testing, shading, texturing) is implemented in GPU hardware and drivers, exposed through graphics APIs. To get good performance you need to know which stages are programmable, what's fixed-function, how the CPU feeds the GPU, and where the costs are: too many draw calls, too much overdraw, too many texture fetches, or waiting on synchronisation.

## The stages

1. **Input assembly**: read vertices and indices from buffers.
2. **Vertex shader** (programmable): transform each vertex (MVP), pass attributes on.
3. Optional **tessellation** and **geometry** shaders, or modern **mesh shaders** (task and mesh stages replacing the classic front end).
4. **Clipping**, perspective division, viewport transform, **back-face culling**.
5. **Rasterisation** (fixed-function): coverage, barycentric interpolation, MSAA samples.
6. **Early depth/stencil test** where possible.
7. **Fragment (pixel) shader** (programmable): texture sampling, lighting, material evaluation.
8. **Output merger**: depth/stencil test, blending, write to render targets.

**Compute shaders** run general-purpose work (particles, culling, post-processing, ray tracing setup) outside this pipeline; **ray tracing pipelines** add ray generation, hit and miss shaders using hardware BVH traversal (lesson 5.3).

## Graphics APIs

| API | Platforms | Character |
|---|---|---|
| **OpenGL / OpenGL ES** | Desktop, older mobile | Older, driver-managed state; easy start |
| **WebGL 2** | Browsers | OpenGL ES 3.0 in the browser |
| **Vulkan** | Windows, Linux, Android | Explicit, low-overhead; you manage memory and synchronisation |
| **Direct3D 12** | Windows, Xbox | Explicit, Microsoft ecosystem |
| **Metal** | Apple platforms | Explicit, Apple ecosystem |
| **WebGPU** | Browsers (and native via wgpu, Dawn) | Modern explicit-style API for the web |

Engines (Unreal, Unity, Godot) abstract these; libraries like bgfx, wgpu and SDL_GPU offer portable layers.

## Draw calls and state

Each **draw call** asks the GPU to render a batch of primitives with a given pipeline state (shaders, blend and depth settings, vertex layout) and bound resources (buffers, textures). CPU-side cost per draw call (validation, state changes) limited older APIs to a few thousand calls per frame; explicit APIs reduce overhead, and techniques reduce the count:

- **Batching** objects that share materials; **instancing** (one draw for many copies with per-instance data).
- **Sorting** by pipeline state and material to minimise changes.
- **Indirect drawing**: the GPU generates draw commands itself, often after GPU-side culling (GPU-driven rendering).

A rough budget model shows why this matters:

```python
frame_ms = 1000 / 60
cpu_cost_us = {"OpenGL-style driver": 20, "explicit API (Vulkan/D3D12)": 5}   # illustrative CPU cost per draw call
scene = {"trees": 12000, "rocks": 5000, "buildings": 800, "characters": 60}
for api, us in cpu_cost_us.items():
    naive = sum(scene.values()) * us / 1000
    instanced = len(scene) * us / 1000 + 0.3                  # one instanced draw per object type + upload cost
    print(f"{api:28} one draw per object: {naive:6.1f} ms   instanced: {instanced:4.2f} ms   (frame budget {frame_ms:.1f} ms)")
```

```text
OpenGL-style driver          one draw per object:  357.2 ms   instanced: 0.38 ms   (frame budget 16.7 ms)
explicit API (Vulkan/D3D12)  one draw per object:   89.3 ms   instanced: 0.32 ms   (frame budget 16.7 ms)
```

With one draw call per object, submitting the scene alone would blow the 16.7 ms budget at 60 frames per second even on an explicit API; instancing reduces 17,860 draws to four. The numbers are illustrative, but the lesson holds across engines: count and batch your draw calls.

## CPU–GPU parallelism

The CPU records commands for frame N+1 while the GPU renders frame N. Waiting for GPU results on the CPU (reading back a buffer, querying results immediately) stalls this pipeline. Explicit APIs make you manage this with fences, semaphores and multiple frames in flight.

## Common mistakes

- **Thousands of tiny draw calls.**
- **Frequent state changes** between draws.
- **CPU readbacks** stalling the pipeline.
- **Expensive fragment shaders** on heavy overdraw.
- **Choosing an API by hype** instead of platform and team needs.

## Try it

A mobile game draws 2,000 identical grass clumps with the same material, each as its own draw call, and the CPU frame time is 22 ms. What would you change?

Possible answer: draw all clumps with one instanced draw call (per-instance transforms in a buffer), or several instanced batches split by distance for culling and LOD; cull clumps outside the view on the CPU or GPU; this removes nearly 2,000 draw calls' CPU overhead, likely bringing CPU time well under the budget. Then check GPU cost: grass often causes overdraw with alpha-tested textures, so consider LOD and density reduction.

## Summary

- GPUs run a pipeline of programmable (vertex, fragment, mesh, compute, ray tracing) and fixed-function (rasterisation, depth, blending) stages.
- APIs range from OpenGL/WebGL to explicit Vulkan, D3D12, Metal and WebGPU; engines abstract them.
- Draw calls and state changes cost CPU time; batch, instance, sort and use GPU-driven rendering, and avoid CPU–GPU stalls.

## Key terms

- **Vertex shader / fragment shader:** Programmable stages processing vertices and pixels.
- **Draw call:** A command to render primitives with given state.
- **Pipeline state object:** A bundle of shader and fixed-function settings.
- **Instancing:** Drawing many copies of a mesh in one call.
- **Mesh shader:** A modern programmable geometry front end.
- **Frames in flight:** CPU and GPU working on different frames concurrently.
