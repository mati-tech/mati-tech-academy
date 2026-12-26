---
title: Building an AR experience
module: 4
position: 3
minutes: 45
objectives:
  - Place content with hit tests
  - Build AR on phones and the web
  - Handle tracking loss
skills: [xr-application-development]
sources:
  - title: "W3C: WebXR Hit Test Module"
    url: https://immersive-web.github.io/hit-test/
  - title: "Google: ARCore, perform hit tests"
    url: https://developers.google.com/ar/develop/hit-test
  - title: "Unity: AR Foundation documentation"
    url: https://docs.unity3d.com/Packages/com.unity.xr.arfoundation@6.0/manual/index.html
---

## Why this matters

Phone AR reaches billions of devices with no headset: viewing furniture in your room, trying on glasses, navigating an airport, seeing instructions on a machine. The typical flow is always similar: scan the surroundings until surfaces are detected, tap to place content, then interact while the device keeps it anchored. Making that flow robust (fast surface detection, accurate placement, graceful handling of lost tracking) separates a delightful AR app from a frustrating one.

## Platforms

- **ARKit** (iOS, visionOS) and **ARCore** (Android): native tracking, planes, depth, anchors, light estimation, image and face tracking.
- **AR Foundation** (Unity): one API over ARKit, ARCore and OpenXR AR features. Unreal and Godot have their own AR support.
- **WebXR** with the `immersive-ar` session and the hit-test module: AR in the browser on supported Android browsers and headsets, no install; iOS Safari support is limited, so web AR on iPhone often uses Quick Look (USDZ models) or commercial web-AR SDKs.
- **Headset MR**: passthrough with planes, meshes and anchors via OpenXR extensions.

## Hit testing

A **hit test** casts a ray from the screen tap (or controller) into the world and returns where it meets detected geometry. The example implements the core of it: un-project a tap through the camera intrinsics into a world-space ray, intersect it with a detected table plane, and check whether the hit lies inside the plane's polygon:

```python
import numpy as np
K = np.array([[1450.0, 0, 540], [0, 1450.0, 960], [0, 0, 1]])   # phone camera intrinsics, portrait 1080 x 1920
cam_pos = np.array([0.0, 1.4, 0.0])
pitch = np.radians(-25)                                         # phone tilted down 25 degrees
R = np.array([[1, 0, 0], [0, np.cos(pitch), -np.sin(pitch)], [0, np.sin(pitch), np.cos(pitch)]])
plane_y = 0.74                                                  # detected table top
polygon = np.array([[-0.5, -1.8], [0.5, -1.8], [0.5, -1.0], [-0.5, -1.0]])   # its boundary in x, z
def inside(pt, poly):                                           # ray-casting point-in-polygon test
    x, z = pt; c = False
    for (x1, z1), (x2, z2) in zip(poly, np.roll(poly, -1, axis=0)):
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1: c = not c
    return c
def hit_test(u, v):
    d_cam = np.linalg.inv(K) @ np.array([u, v, 1.0]); d_cam = d_cam * [1, -1, -1]   # image y down, camera looks along -Z
    d = R @ d_cam; d /= np.linalg.norm(d)
    if abs(d[1]) < 1e-6: return "ray parallel to plane"
    t = (plane_y - cam_pos[1]) / d[1]
    if t <= 0: return "plane is behind the ray"
    hit = cam_pos + t * d
    where = "on the table" if inside(hit[[0, 2]], polygon) else "outside the table's boundary"
    return f"hit at ({hit[0]:+.2f}, {hit[1]:.2f}, {hit[2]:+.2f}) {t:.2f} m away, {where}"
for name, (u, v) in [("centre of screen", (540, 960)), ("below centre", (600, 1100)), ("lower left", (200, 1500)), ("upper right", (950, 400)), ("top", (540, 80))]:
    print(f"tap {name:17}: {hit_test(u, v)}")
```

```text
tap centre of screen : hit at (+0.00, 0.74, -1.42) 1.56 m away, on the table
tap below centre     : hit at (+0.05, 0.74, -1.12) 1.30 m away, on the table
tap lower left       : hit at (-0.20, 0.74, -0.65) 0.95 m away, outside the table's boundary
tap upper right      : hit at (+2.57, 0.74, -9.72) 10.08 m away, outside the table's boundary
tap top              : plane is behind the ray
```

Taps near the screen centre land on the table; taps toward the edges can hit the table's infinite plane outside its detected boundary (placing a vase in mid-air off the edge), and taps near the top point at or above the horizon and never reach it. Real hit tests return results against planes within their polygons, feature points, depth and meshes, sorted by distance; your app picks the type it trusts and shows a **reticle** before placement so users see where the object will go.

## Placement flow on the web

A minimal WebXR AR flow (with three.js or plain WebGL) requests a session with the hit-test feature, gets a hit-test source for the viewer's centre ray, shows a reticle at the hit pose each frame, and creates an anchor on select:

```javascript
const session = await navigator.xr.requestSession("immersive-ar", { requiredFeatures: ["hit-test", "anchors"] });
const viewerSpace = await session.requestReferenceSpace("viewer");
const localSpace = await session.requestReferenceSpace("local");
const hitSource = await session.requestHitTestSource({ space: viewerSpace });
session.addEventListener("select", async () => {
  if (lastHit) placed.push({ anchor: await lastHit.createAnchor(), model: spawnModel() });
});
function onFrame(time, frame) {
  const hits = frame.getHitTestResults(hitSource);
  lastHit = hits.length ? hits[0] : null;
  reticle.visible = !!lastHit;
  if (lastHit) reticle.matrix.fromArray(lastHit.getPose(localSpace).transform.matrix);
  for (const p of placed) {
    const pose = frame.getPose(p.anchor.anchorSpace, localSpace);
    if (pose) p.model.matrix.fromArray(pose.transform.matrix);
  }
  session.requestAnimationFrame(onFrame);
}
session.requestAnimationFrame(onFrame);
```

## Handling tracking states

Platforms report tracking as normal, limited (with a reason: initialising, excessive motion, insufficient features, relocalising) or not available. Handle each:

- **Initialising**: show a coaching overlay ("move your phone slowly to scan the floor").
- **Limited**: freeze or fade placed content, hide the reticle, tell users why ("more light needed", "move more slowly").
- **Lost / relocalising**: hide anchored content until it's tracked again.
- Keep sessions short and resumable; save anchors if persistence matters.

## Common mistakes

- **Placing on the infinite plane** outside detected boundaries.
- **No reticle or preview** before placement.
- **No coaching** while surfaces are detected.
- **Ignoring tracking state**, so content jumps.
- **Wrong scale** for real products (always model in metres and check dimensions).

## Try it

An AR furniture app places sofas floating in the air or inside walls. List the fixes.

Possible answer: restrict hit tests to horizontal planes within their polygons (or depth/mesh hits) and only show the reticle on valid floor hits; align the sofa's base to the hit pose and check its footprint against the scene mesh and wall planes before allowing placement; anchor it after placement; use real dimensions in metres; and show coaching until a floor plane is detected rather than letting users place too early.

## Summary

- ARKit, ARCore, AR Foundation and WebXR provide tracking, planes, depth, anchors and hit tests.
- Hit tests turn a tap or ray into a world position on detected geometry; check boundaries and show a reticle.
- Coach users during initialisation, and hide or freeze content when tracking is limited or lost.

## Key terms

- **Hit test:** Casting a ray to find where it meets detected real-world geometry.
- **Reticle:** A visual marker showing where content will be placed.
- **AR Foundation:** Unity's cross-platform AR framework.
- **Coaching overlay:** UI guiding users to scan their surroundings.
- **Tracking state:** The runtime's report on tracking quality.
