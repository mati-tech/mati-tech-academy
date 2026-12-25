---
title: Real-time rendering techniques
module: 4
position: 3
minutes: 40
objectives:
  - Implement shadow mapping
  - Use deferred shading and culling
  - Manage level of detail
skills: [real-time-graphics]
sources:
  - title: "Lance Williams (1978): Casting curved shadows on curved surfaces"
    url: https://dl.acm.org/doi/10.1145/965139.807402
  - title: "Akenine-Möller, Haines, Hoffman et al.: Real-Time Rendering (4th ed.)"
    url: https://www.realtimerendering.com/
  - title: "Microsoft: Common techniques to improve shadow depth maps"
    url: https://learn.microsoft.com/en-us/windows/win32/dxtecharticles/common-techniques-to-improve-shadow-depth-maps
---

## Why this matters

A real-time renderer has 16.7 ms (60 fps) or 8.3 ms (120 fps) for everything: hundreds of thousands of objects, dozens of lights, shadows, reflections, post-processing. Games and interactive applications achieve this with a toolbox of techniques that answer three questions cheaply: What's in shadow? What's visible at all? How much detail is needed here? Knowing these techniques, and their artefacts, is essential for building or tuning any real-time scene.

## Shadow mapping

1. Render the scene from the **light's** point of view, storing only depth: the **shadow map**.
2. When shading a pixel, transform its world position into the light's view; if its depth is greater than the stored depth (plus a small **bias**), something is between it and the light: it's in shadow.

```python
import numpy as np
# side view of a scene lit by a directional light from the upper left
# ground: y = 0 for x in [0, 40]; a box occluder: x in [12, 18], top at y = 6
def surfaces():
    pts = [(x, 0.0) for x in np.linspace(0, 40, 400)]                     # ground points
    pts += [(x, 6.0) for x in np.linspace(12, 18, 60)]                    # box top
    pts += [(12.0, y) for y in np.linspace(0, 6, 60)] + [(18.0, y) for y in np.linspace(0, 6, 60)]
    return np.array(pts)

light_dir = np.array([1.0, -1.2]); light_dir /= np.linalg.norm(light_dir)  # pointing from the light into the scene
perp = np.array([-light_dir[1], light_dir[0]])
P = surfaces()
u = P @ perp                # coordinate across the light's view (shadow map texel position)
d = P @ light_dir           # depth along the light direction
res = 64
texel = ((u - u.min()) / (u.max() - u.min()) * (res - 1)).astype(int)
shadow_map = np.full(res, np.inf)
np.minimum.at(shadow_map, texel, d)                                        # pass 1: nearest depth per texel

ground = P[:400]; tg = texel[:400]; dg = d[:400]
for bias in (0.0, 0.3, 0.8, 3.0):
    lit = dg <= shadow_map[tg] + bias                                       # pass 2: compare
    row = "".join("#" if not l else "." for l in lit[::10])
    print(f"bias {bias}: ground from x=0 to x=40 ('#' = shadow): {row}")
    print(f"          ground points in shadow: {(~lit).mean():.0%}")
print("expected: shadow behind the box from x = 12 to about x =", round(18 + 6 / 1.2, 1))
```

```text
bias 0.0: ground from x=0 to x=40 ('#' = shadow): .######.##################.######.####.#
          ground points in shadow: 88%
bias 0.3: ground from x=0 to x=40 ('#' = shadow): .....#....#.#############....#.#....#...
          ground points in shadow: 44%
bias 0.8: ground from x=0 to x=40 ('#' = shadow): .............###########................
          ground points in shadow: 28%
bias 3.0: ground from x=0 to x=40 ('#' = shadow): ..............##########................
          ground points in shadow: 24%
expected: shadow behind the box from x = 12 to about x = 23.0
```

Without bias, most of the ground (88%) is reported as shadowed: **shadow acne**, caused by the shadow map's limited resolution (one texel covers a range of depths, so a surface can fail its own depth test). A bias of 0.3 still leaves scattered acne; 0.8 gives the expected shadow behind the box; at 3.0 the shadow starts to pull away from the box's base, which is **peter-panning** (shadows detaching from objects). The right bias depends on shadow-map resolution and the surface's slope relative to the light, hence slope-scaled bias. Production renderers add **cascaded shadow maps** (several maps for near and far ranges), **percentage-closer filtering** (PCF) for soft edges, slope-scaled bias, and ray-traced shadows on capable hardware.

## Culling

Don't draw what can't be seen:

- **Frustum culling**: skip objects whose bounding volume lies outside the camera frustum.
- **Back-face culling**: skip triangles facing away (lesson 2.2).
- **Occlusion culling**: skip objects hidden behind others (hierarchical depth buffers, occlusion queries, precomputed visibility, GPU-driven culling).
- **Distance and detail culling**: drop small objects far away.

## Level of detail

Use simpler meshes, cheaper shaders and smaller textures for distant objects: discrete **LOD** levels chosen by screen-space size, with transitions blended or dithered; **impostors** (billboard images) for very distant objects; and virtualised geometry systems (such as Unreal's Nanite) that stream and select clusters of triangles automatically.

## Forward, deferred and clustered shading

- **Forward**: shade each object with all lights affecting it. Simple, supports transparency and MSAA; cost grows with lights × overdraw.
- **Deferred**: first write surface attributes (albedo, normal, roughness, depth) to a **G-buffer**, then compute lighting per pixel for each light's screen area. Handles many lights; memory and bandwidth heavy; transparency needs a forward pass.
- **Clustered / tiled**: divide the view into tiles or 3-D clusters, list the lights affecting each, and shade with only those (forward+ or deferred). The common modern choice.

## Post-processing and temporal techniques

Tone mapping, bloom, depth of field, motion blur, screen-space ambient occlusion and reflections; **temporal anti-aliasing** (TAA) and **upscalers** (DLSS, FSR, XeSS) render fewer pixels and reconstruct detail using previous frames.

## Common mistakes

- **Shadow acne or peter-panning** from badly tuned bias.
- **One shadow map for a huge view** (blurry near shadows).
- **No culling**, drawing the whole world every frame.
- **LOD pops** without transitions.
- **Deferred shading with heavy transparency** and no plan for it.

## Try it

An open-world game's shadows look blocky near the player but fine far away, and shadow rendering costs 5 ms. What would you change?

Possible answer: use cascaded shadow maps: split the view distance into 3–4 ranges with higher resolution near the camera, stabilise cascades to avoid shimmering, and use PCF filtering. To cut cost, cull shadow casters per cascade, render distant cascades less often (every other frame), use lower-detail LODs for shadow casting, and limit shadow distance; then profile again.

## Summary

- Shadow maps store depth from the light and compare per pixel, with bias, cascades and filtering to fix artefacts.
- Culling (frustum, back-face, occlusion) and level of detail reduce work to what's visible and needed.
- Forward, deferred and clustered shading trade simplicity, light counts and bandwidth; temporal techniques and upscalers stretch budgets.

## Key terms

- **Shadow map:** Depth image rendered from a light's viewpoint.
- **Shadow acne:** False self-shadowing from depth precision.
- **Frustum culling:** Skipping objects outside the camera's view.
- **Level of detail (LOD):** Simpler representations for distant objects.
- **G-buffer:** Screen-sized buffers of surface attributes for deferred shading.
- **Temporal anti-aliasing:** Anti-aliasing using information from previous frames.
