---
title: Rendering performance and quality
module: 6
position: 2
minutes: 35
objectives:
  - Work within frame budgets
  - Profile rendering
  - Balance quality and speed
skills: [real-time-graphics]
sources:
  - title: "NVIDIA Nsight Graphics documentation"
    url: https://developer.nvidia.com/nsight-graphics
  - title: "AMD GPUOpen: FidelityFX Super Resolution"
    url: https://gpuopen.com/fidelityfx-superresolution/
  - title: "Akenine-Möller et al.: Real-Time Rendering (4th ed.)"
    url: https://www.realtimerendering.com/
---

## Why this matters

A beautiful scene that runs at 25 frames per second, stutters every few seconds, or overheats a phone fails as a product. Real-time rendering is engineering under a hard deadline: every frame must finish within its budget on the target hardware, from high-end PCs to handheld consoles and mid-range phones. Teams constantly trade quality against speed, guided by profiling rather than guesswork, and use scalable techniques so one game runs well on many devices.

## Frame budgets

| Target | Frame time |
|---|---|
| 30 fps (many console and mobile games) | 33.3 ms |
| 60 fps | 16.7 ms |
| 90 fps (VR minimum) | 11.1 ms |
| 120 fps | 8.3 ms |

The CPU (game logic, physics, draw submission) and GPU (rendering) work in parallel on different frames; the slower of the two sets the frame rate. **Frame-time consistency** matters as much as the average: occasional 50 ms spikes (shader compilation, streaming, garbage collection) feel worse than a steady lower rate.

## A GPU budget and resolution scaling

```python
budget_ms = 16.7
passes = {  # measured GPU cost at native 1440p (illustrative profile)
    "shadow maps (4 cascades)": 2.6, "depth pre-pass": 0.9, "G-buffer (opaque)": 5.4,
    "lighting (clustered)": 4.6, "screen-space reflections": 2.6, "ambient occlusion": 1.8,
    "transparent + particles": 2.0, "post-processing (TAA, bloom, tone map)": 2.2, "UI": 0.3,
}
resolution_dependent = {"G-buffer (opaque)", "lighting (clustered)", "screen-space reflections",
                        "ambient occlusion", "post-processing (TAA, bloom, tone map)", "transparent + particles"}
total = sum(passes.values())
print(f"native 1440p: {total:.1f} ms ({1000 / total:.0f} fps), over budget by {total - budget_ms:.1f} ms")
for name, ms in sorted(passes.items(), key=lambda kv: -kv[1])[:3]:
    print(f"  biggest: {name:40} {ms:.1f} ms")
for scale in (0.77, 0.67, 0.5):                         # render scale per axis, then upscale (e.g. FSR/DLSS quality modes)
    scaled = sum(ms * (scale ** 2 if n in resolution_dependent else 1) for n, ms in passes.items()) + 0.8   # + upscaler cost
    print(f"render at {scale:.0%} per axis + upscaling: {scaled:5.1f} ms ({1000 / scaled:3.0f} fps) "
          f"{'fits' if scaled <= budget_ms else 'over budget'}")
```

```text
native 1440p: 22.4 ms (45 fps), over budget by 5.7 ms
  biggest: G-buffer (opaque)                        5.4 ms
  biggest: lighting (clustered)                     4.6 ms
  biggest: shadow maps (4 cascades)                 2.6 ms
render at 77% per axis + upscaling:  15.6 ms ( 64 fps) fits
render at 67% per axis + upscaling:  12.9 ms ( 77 fps) fits
render at 50% per axis + upscaling:   9.2 ms (108 fps) fits
```

Resolution-dependent passes shrink with the square of the render scale, so rendering at about three quarters of native resolution per axis and upscaling (FSR, DLSS, XeSS, or a TAA upscaler) brings this frame within budget; passes like shadow maps don't shrink and need their own optimisation (fewer cascades, lower resolution, caching static shadows). **Dynamic resolution** adjusts the scale every frame to hold the target rate.

## Profiling

- **Engine profilers** (Unreal Insights, Unity Profiler) for CPU and GPU timelines per system and pass.
- **GPU tools**: RenderDoc (frame capture), Nsight Graphics, Radeon GPU Profiler, PIX, Xcode Instruments, Android GPU Inspector: per-draw timings, shader occupancy, memory bandwidth, overdraw visualisation.
- Find the bottleneck: **CPU-bound** (draw calls, game logic), **vertex-bound** (too many triangles), **fragment-bound** (expensive shaders, overdraw, high resolution), **bandwidth-bound** (G-buffers, textures), or **stalls** (synchronisation, readbacks).
- Change one thing, re-measure on the target device (lesson 1.3 of the Parallel and HPC course gives the same rules).

## Quality settings and scalability

Expose settings that scale cost: resolution and upscaling, shadow quality and distance, texture resolution, LOD bias, effect quality (reflections, AO, volumetrics), ray-tracing features. Choose defaults per hardware tier, and test on the lowest supported device. Avoid stutter: precompile or cache shaders (pipeline caches), stream assets ahead of need, and spread work across frames.

## Common mistakes

- **Optimising on a developer's high-end machine only.**
- **Looking at averages** instead of frame-time spikes.
- **Guessing the bottleneck** without profiling.
- **Shader compilation stutter** at run time.
- **Quality settings that don't actually change the expensive parts.**

## Try it

A game runs at 45 fps on a target console. Profiling shows the GPU frame at 22 ms (G-buffer 7 ms, lighting 6 ms) and the CPU at 12 ms. What do you try first?

Possible answer: it's GPU-bound (22 ms > 16.7 ms; CPU has headroom). Resolution-dependent passes dominate, so try dynamic resolution with a quality upscaler (rendering at about 75% per axis cuts those passes by ~44%), then investigate the G-buffer pass for overdraw (depth pre-pass, front-to-back sorting) and heavy materials, and the lighting pass for too many overlapping lights per cluster; re-profile after each change.

## Summary

- Frames must fit hard budgets (33, 16.7, 11.1 or 8.3 ms); the slower of CPU and GPU sets the rate, and spikes matter.
- Resolution-dependent costs scale with pixel count, so render scaling, upscalers and dynamic resolution are powerful; other passes need targeted work.
- Profile with engine and GPU tools to find the real bottleneck, scale quality by hardware tier, and eliminate stutter.

## Key terms

- **Frame budget:** Time available per frame at a target rate.
- **GPU-bound / CPU-bound:** Which processor limits the frame rate.
- **Dynamic resolution:** Adjusting render resolution to hold a frame rate.
- **Upscaling:** Reconstructing a higher-resolution image from a lower one (FSR, DLSS, XeSS).
- **Frame-time spike:** An unusually long frame causing stutter.
