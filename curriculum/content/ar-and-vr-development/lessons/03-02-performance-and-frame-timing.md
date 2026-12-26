---
title: Performance and frame timing
module: 3
position: 2
minutes: 45
objectives:
  - Budget frame time at headset refresh rates
  - Explain reprojection and foveated rendering
  - Profile and reduce rendering cost
skills: [xr-tracking-rendering]
sources:
  - title: "Khronos: OpenXR specification, frame synchronization (xrWaitFrame, xrBeginFrame, xrEndFrame)"
    url: https://registry.khronos.org/OpenXR/specs/1.1/html/xrspec.html#frame-synchronization
  - title: "Meta: Testing and performance analysis for Meta Quest"
    url: https://developers.meta.com/horizon/documentation/unity/unity-perf/
  - title: "Unity manual: Foveated rendering"
    url: https://docs.unity3d.com/Manual/xr-foveated-rendering.html
---

## Why this matters

A desktop game that dips from 60 to 45 frames per second feels a bit sluggish. A VR app that misses frames makes the world judder or swim around the user, and can make them sick. Headsets refresh at 72–120 Hz, render two high-resolution views, and standalone headsets do it on a mobile chip with a battery and no fan to speak of. Performance isn't a final polish step in XR; it's a design constraint from the first day.

## The frame budget

At refresh rate f, each frame has 1000 / f milliseconds: 13.9 ms at 72 Hz, 11.1 ms at 90 Hz, 8.3 ms at 120 Hz. Within it, the CPU must run game logic, physics and submit draw calls, and the GPU must render both eyes, before the compositor's deadline. OpenXR's frame loop (`xrWaitFrame`, `xrBeginFrame`, `xrEndFrame`) paces the app and provides the **predicted display time** used for pose prediction.

If a frame misses the deadline, the compositor shows the previous frame re-projected to the latest head pose. **Reprojection** (asynchronous timewarp and spacewarp variants) corrects head rotation well, but not moving objects, animations or close geometry under head translation, which judder or show artefacts. Some runtimes drop the app to half rate and synthesise every other frame.

## Measuring missed frames

The example simulates the per-frame GPU time of a scene at different refresh rates (a typical distribution with occasional spikes, from streaming or garbage collection), counts missed frames, and shows what fixed foveated rendering and a simpler shader would do:

```python
import numpy as np
rng = np.random.default_rng(4)
n = 90 * 60                                                     # one minute of frames at 90 Hz
base = rng.gamma(shape=30, scale=0.34, size=n)                   # GPU ms per frame, mean about 10.2 ms
spikes = rng.random(n) < 0.01; base[spikes] += rng.uniform(3, 12, spikes.sum())
def report(label, gpu_ms):
    for hz in (72, 90, 120):
        budget = 1000 / hz
        missed = (gpu_ms > budget * 0.95).mean()                 # keep ~5% headroom for the compositor
        print(f"{label:34} {hz:3d} Hz budget {budget:4.1f} ms: median {np.median(gpu_ms):4.1f} ms, p99 {np.percentile(gpu_ms, 99):4.1f} ms, missed {missed:6.1%}")
report("original scene", base)
fragment_share = 0.7                                             # fraction of GPU time spent shading pixels
for level, shaded in [("fixed foveation (medium)", 0.75), ("fixed foveation (high)", 0.6)]:
    report(level, base * (1 - fragment_share) + base * fragment_share * shaded)
report("high foveation + simpler shader", (base * (1 - fragment_share) + base * fragment_share * 0.6) * 0.85)
```

```text
original scene                      72 Hz budget 13.9 ms: median 10.1 ms, p99 15.3 ms, missed   7.0%
original scene                      90 Hz budget 11.1 ms: median 10.1 ms, p99 15.3 ms, missed  40.4%
original scene                     120 Hz budget  8.3 ms: median 10.1 ms, p99 15.3 ms, missed  90.6%
fixed foveation (medium)            72 Hz budget 13.9 ms: median  8.3 ms, p99 12.6 ms, missed   0.7%
fixed foveation (medium)            90 Hz budget 11.1 ms: median  8.3 ms, p99 12.6 ms, missed   9.7%
fixed foveation (medium)           120 Hz budget  8.3 ms: median  8.3 ms, p99 12.6 ms, missed  61.4%
fixed foveation (high)              72 Hz budget 13.9 ms: median  7.3 ms, p99 11.0 ms, missed   0.3%
fixed foveation (high)              90 Hz budget 11.1 ms: median  7.3 ms, p99 11.0 ms, missed   1.8%
fixed foveation (high)             120 Hz budget  8.3 ms: median  7.3 ms, p99 11.0 ms, missed  32.6%
high foveation + simpler shader     72 Hz budget 13.9 ms: median  6.2 ms, p99  9.4 ms, missed   0.1%
high foveation + simpler shader     90 Hz budget 11.1 ms: median  6.2 ms, p99  9.4 ms, missed   0.4%
high foveation + simpler shader    120 Hz budget  8.3 ms: median  6.2 ms, p99  9.4 ms, missed   8.8%
```

The original scene's median of about 10 ms looks fine, yet it misses 7% of frames at 72 Hz, 40% at 90 Hz and nearly all at 120 Hz. **Foveated rendering** shades the periphery (where lenses blur and the eye sees less detail) at lower resolution, cutting pixel-shading cost: high foveation brings 90 Hz down to about 2% missed frames, and adding a simpler shader to well under 1%. 120 Hz would still need more work. Note the 99th-percentile times: rare spikes miss frames even when the median is comfortable, and those spikes are what users notice. Fix them at the source (asset streaming, garbage collection, shader compilation).

## Where time goes and what helps

| Bottleneck | Signs | Remedies |
|---|---|---|
| CPU: draw calls, scripts | GPU idle, CPU frame time high | Batching, instancing, fewer objects, cheaper scripts, jobs/threads |
| GPU: fragment shading | Cost scales with resolution | Foveation, simpler shaders, less overdraw and transparency, baked lighting |
| GPU: geometry | Many triangles, skinned meshes | LODs, culling, simpler meshes |
| Memory and bandwidth | Mobile GPUs: tile memory flushes | Avoid full-screen post-processing, MSAA resolve on tile, compressed textures |
| Spikes | p99 high, median fine | Preload, pool objects, avoid allocations, precompile shaders |

**Eye-tracked (dynamic) foveated rendering** moves the high-resolution area with the user's gaze, saving more. **Dynamic resolution** lowers render scale when the GPU is busy.

## Profiling

Profile on the target device, never only in the editor: use the platform's tools (Meta's OVR Metrics Tool and Perfetto traces, RenderDoc, Unity Profiler and Frame Debugger, Unreal Insights, Android GPU Inspector, Xcode Instruments for visionOS) to see CPU and GPU frame times, missed frames and thermal throttling. Test long sessions: standalone headsets reduce clock speeds as they heat up.

## Common mistakes

- **Optimising at the end** instead of budgeting from the start.
- **Profiling in the editor** or on a powerful PC only.
- **Watching averages** instead of missed frames and p99.
- **Heavy post-processing** on mobile GPUs.
- **Relying on reprojection** to hide a slow app.

## Try it

Your standalone VR app runs at 90 Hz in short tests but users report judder after 20 minutes. What's likely happening and what do you do?

Possible answer: thermal throttling: as the device heats up, CPU and GPU clocks drop and frame times rise past the budget. Profile a 30-minute session on the device, watching clock levels, temperature and frame times; reduce sustained load (foveation, simpler shaders, fewer draw calls, lower render scale, cap physics and AI updates), consider 72 Hz for heavier scenes, and keep headroom so p99 frames stay under budget even when throttled.

## Summary

- Frame budgets are 8–14 ms at XR refresh rates for two views; missed frames cause judder and discomfort.
- Reprojection hides rotation errors from missed frames but not moving content; it's a safety net, not a strategy.
- Measure missed frames and p99 on the target device; reduce cost with foveation, batching, LODs, simpler shaders and spike removal.

## Key terms

- **Frame budget:** Time available to produce each frame.
- **Reprojection:** Warping the last frame to the latest head pose.
- **Foveated rendering:** Rendering the periphery at lower resolution.
- **Thermal throttling:** Reducing clock speeds to limit heat.
- **p99 frame time:** The frame time exceeded by only 1% of frames.
