---
title: Passthrough, occlusion and lighting
module: 3
position: 3
minutes: 40
objectives:
  - Composite virtual content with the real world
  - Use depth for occlusion
  - Match virtual lighting to the scene
skills: [xr-tracking-rendering]
sources:
  - title: "Google: ARCore Depth API"
    url: https://developers.google.com/ar/develop/depth
  - title: "Google: ARCore lighting estimation"
    url: https://developers.google.com/ar/develop/lighting-estimation
  - title: "Apple: ARKit, environment texturing and light estimation"
    url: https://developer.apple.com/documentation/arkit/arlightestimate
---

## Why this matters

In AR and mixed reality, virtual objects share the frame with the real world. Two things make them believable or obviously fake: **occlusion** (a real person walking in front of a virtual robot should hide it) and **lighting** (a virtual vase in a dim, warm room shouldn't glow like it's in a white studio). Without them, virtual content looks pasted on top of the camera image. Runtimes now provide depth and light estimates; your job is to use them well.

## Compositing

- **Video see-through** (phones, passthrough headsets): the camera image is the background; virtual content is rendered over it, with alpha and depth.
- **Optical see-through** (glasses): virtual light is added to the real view; you can't draw black or make real things darker, so dark content looks transparent and bright rooms wash content out.
- Passthrough headsets reproject camera images to the eyes' positions; small distortions near hands and close objects are normal.

## Occlusion with depth

Depth comes from lidar or time-of-flight sensors, stereo cameras, or depth estimated by neural networks from a single camera (ARCore Depth API). For each pixel, if the real surface is closer than the virtual surface, the virtual pixel is hidden. The example composites a virtual box 1.5 m away with a camera frame in which a person stands at 1.0 m, using exact depth, noisy depth, and noisy depth with a soft blend at the edges, and measures the errors:

```python
import numpy as np
rng = np.random.default_rng(2)
h, w = 120, 160
yy, xx = np.mgrid[0:h, 0:w]
real_depth = np.full((h, w), 3.0)                                  # a wall 3 m away
person = (np.abs(xx - 70) < 14) & (yy > 20)                        # a person 1 m away, overlapping the box
real_depth[person] = 1.0
virtual_mask = (xx > 60) & (xx < 120) & (yy > 40) & (yy < 100)     # a virtual box on screen
virtual_depth = 1.5
truth_visible = virtual_mask & (real_depth > virtual_depth)
noisy = real_depth + rng.normal(0, 0.05, (h, w))                   # sensor noise
edges = np.zeros_like(person); edges[:, 1:] |= person[:, 1:] != person[:, :-1]
edges = np.convolve(edges.ravel(), np.ones(3), "same").reshape(h, w) > 0
noisy[edges] = rng.choice([1.0, 3.0], edges.sum())                 # depth sensors mix foreground and background at edges
def errors(visible):
    wrong = visible != truth_visible
    return f"{wrong.sum():4d} wrong pixels ({wrong[virtual_mask].mean():.1%} of the box), {(wrong & edges).sum():3d} at edges"
print("no occlusion:     ", errors(virtual_mask))
print("exact depth:      ", errors(virtual_mask & (real_depth > virtual_depth)))
print("noisy depth:      ", errors(virtual_mask & (noisy > virtual_depth)))
alpha = np.clip((noisy - virtual_depth) / 0.3 + 0.5, 0, 1)         # soft transition over 30 cm of depth
from scipy.ndimage import uniform_filter
alpha = uniform_filter(alpha, 3)
print("soft blend: mean opacity error at edges", f"{np.abs(alpha - truth_visible)[edges & virtual_mask].mean():.2f}",
      "vs hard noisy", f"{np.abs((noisy > virtual_depth).astype(float) - truth_visible)[edges & virtual_mask].mean():.2f}")
```

```text
no occlusion:      1357 wrong pixels (39.0% of the box),  59 at edges
exact depth:          0 wrong pixels (0.0% of the box),   0 at edges
noisy depth:         74 wrong pixels (2.1% of the box),  74 at edges
soft blend: mean opacity error at edges 0.35 vs hard noisy 0.42
```

Without occlusion, the virtual box is drawn over the person: a large fraction of the box's pixels are wrong and the scene looks broken. With depth, nearly all errors are confined to the edges of the person, where depth sensors are unreliable; blending opacity softly over a depth range and slightly blurring it makes those edge errors less visible, trading a crisp but jagged outline for a softer one. Real apps also use **people segmentation** and hand meshes for sharper edges, and the scene mesh for occlusion by walls and furniture.

## Lighting estimation

Runtimes estimate scene lighting from the camera image:

- **Ambient intensity and colour correction** (simple and cheap).
- **Main directional light** direction and intensity, for shadows.
- **Spherical harmonics** for diffuse lighting from all directions.
- **Environment probes / HDR cubemaps** for reflections on shiny objects.

Apply them to your virtual lights and materials; add **shadows** (a shadow on the real floor, rendered onto a transparent "shadow catcher" plane) because they anchor objects visually more than almost anything else. Match camera effects too: noise, motion blur and exposure.

## Common mistakes

- **No occlusion** for hands and people near content.
- **Hard per-pixel depth tests** with noisy depth, causing flicker at edges.
- **Studio lighting** on virtual objects in real rooms.
- **No contact shadows**, so objects seem to float.
- **Dark content on optical see-through glasses**, which appears transparent.

## Try it

In your furniture-placement app, a virtual sofa looks fake and seems to float. List four changes.

Possible answer: add a soft contact shadow on the floor (shadow-catcher plane) using the estimated main light direction; apply the runtime's light estimate (ambient intensity, colour correction, environment probe) to the sofa's materials; use depth or scene-mesh occlusion so real tables and people can hide it; and match the camera image (slight noise, exposure, motion blur), while checking the sofa sits exactly on the detected floor plane at real-world scale.

## Summary

- Video see-through composites rendered content over camera images; optical see-through can only add light.
- Depth-based occlusion hides virtual content behind real objects; handle noisy edges with soft blending and segmentation.
- Use the runtime's lighting estimates and add shadows to make virtual objects belong in the scene.

## Key terms

- **Occlusion:** Real objects hiding virtual ones (or the reverse).
- **Depth map:** Per-pixel distance from the camera.
- **People segmentation:** Identifying pixels belonging to people.
- **Light estimation:** Inferring scene lighting from camera images.
- **Shadow catcher:** An invisible surface that only receives shadows.
