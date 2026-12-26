---
title: Spatial mapping and anchors
module: 2
position: 2
minutes: 40
objectives:
  - Detect planes in point clouds
  - Use anchors to keep content in place
  - Explain relocalisation and drift
skills: [xr-tracking-rendering]
sources:
  - title: "Fischler and Bolles: Random sample consensus (CACM 1981)"
    url: https://doi.org/10.1145/358669.358692
  - title: "Apple: ARKit, tracking and visualizing planes"
    url: https://developer.apple.com/documentation/arkit/tracking-and-visualizing-planes
  - title: "Khronos: OpenXR spatial entities extensions"
    url: https://registry.khronos.org/OpenXR/specs/1.1/html/xrspec.html
---

## Why this matters

AR content has to sit on real surfaces: a virtual lamp on a real table, a navigation arrow on the real floor, a label on a real machine. That needs the device to **map** its surroundings (find planes, build meshes, estimate depth) and to keep content **anchored** to the world even as its own estimate of where it is changes. Without anchors, content slowly slides away as tracking corrects itself; with them, a placed object stays put, and can even be found again in a later session or by another user.

## Building a map

While tracking (VIO, lesson 2.1), the device triangulates distinctive image features into a sparse **point cloud** and builds a map: this is **SLAM** (simultaneous localisation and mapping). From the map and depth sensors (lidar on some phones and headsets, or depth estimated from motion and neural networks), runtimes provide:

- **Planes**: horizontal (floors, tables) and vertical (walls), with boundaries.
- **Meshes**: a triangle model of the room, for occlusion and physics.
- **Semantic labels**: floor, wall, table, couch, window (on some platforms, from room setup or recognition).
- **Depth maps** per frame.

## Finding planes with RANSAC

Plane detection often starts with **RANSAC**: repeatedly pick three random points, fit a plane, count how many points lie near it, keep the best, remove its inliers and repeat. The example generates a noisy point cloud of a room corner with a floor, a table top and some clutter, and finds the planes:

```python
import numpy as np
rng = np.random.default_rng(0)
floor = np.c_[rng.uniform(-2, 2, 1500), rng.normal(0, 0.01, 1500), rng.uniform(-3, 0, 1500)]
table = np.c_[rng.uniform(-0.5, 0.5, 500), 0.74 + rng.normal(0, 0.01, 500), rng.uniform(-1.8, -1.0, 500)]
wall = np.c_[rng.uniform(-2, 2, 800), rng.uniform(0, 2.5, 800), -3 + rng.normal(0, 0.01, 800)]
clutter = rng.uniform([-2, 0, -3], [2, 2.5, 0], (400, 3))
points = np.vstack([floor, table, wall, clutter])
def ransac_plane(pts, iters=300, tol=0.03):
    best = None
    for _ in range(iters):
        a, b, c = pts[rng.choice(len(pts), 3, replace=False)]
        n = np.cross(b - a, c - a); norm = np.linalg.norm(n)
        if norm < 1e-9: continue
        n /= norm; inliers = np.abs((pts - a) @ n) < tol
        if best is None or inliers.sum() > best[1].sum(): best = (n, inliers)
    return best
remaining = points
for i in range(3):
    n, inl = ransac_plane(remaining)
    p = remaining[inl]; n = n if n[np.argmax(np.abs(n))] > 0 else -n
    kind = "horizontal" if abs(n[1]) > 0.95 else "vertical" if abs(n[1]) < 0.1 else "sloped"
    print(f"plane {i + 1}: {kind:10} normal {np.round(n, 2)}, {inl.sum():4d} points, height {p[:, 1].mean():.2f} m, "
          f"extent (5th-95th percentile) x {np.percentile(p[:, 0], 5):.1f}..{np.percentile(p[:, 0], 95):.1f}, "
          f"z {np.percentile(p[:, 2], 5):.1f}..{np.percentile(p[:, 2], 95):.1f}")
    remaining = remaining[~inl]
print(f"{len(remaining)} points left over (clutter)")
```

```text
plane 1: horizontal normal [0.   1.   0.01], 1501 points, height -0.00 m, extent (5th-95th percentile) x -1.8..1.8, z -2.9..-0.2
plane 2: vertical   normal [0.   0.01 1.  ],  793 points, height 1.27 m, extent (5th-95th percentile) x -1.8..1.8, z -3.0..-3.0
plane 3: horizontal normal [-0.01  1.    0.01],  513 points, height 0.74 m, extent (5th-95th percentile) x -0.5..0.5, z -1.8..-1.1
393 points left over (clutter)
```

RANSAC finds the floor (height 0), the wall and the table top at 0.74 m, and classifies them by their normals. A few clutter points happen to lie at table height and are counted as table inliers, which is why the extent is reported with percentiles: raw minimum and maximum would stretch the table across the room. Real runtimes also check that inliers are connected regions. Real runtimes do this incrementally, merge planes over time and compute polygon boundaries, but the idea is the same. Apps then let users place content on planes via hit tests (lesson 4.3).

## Anchors

An **anchor** is a pose the runtime keeps attached to the real world. When tracking corrects itself (for example, recognising a place it has seen before and closing a loop), the runtime updates each anchor's pose so it stays on the same physical spot, even though the device's coordinate system shifted.

- Attach content to the nearest anchor, not to the session origin; content far from its anchor drifts more (rotation errors grow with distance).
- Use one anchor per object or cluster of nearby objects; don't create thousands.
- **Persistent anchors** are saved with the map so content reappears in the next session (ARKit world maps, Meta spatial anchors, OpenXR spatial-entity extensions).
- **Shared or cloud anchors** (ARCore Cloud Anchors and similar) let several users see the same content in the same place.
- **Relocalisation**: after an app restarts or tracking is lost, the device matches what it sees to the saved map; until then, hide or freeze anchored content.

## Common mistakes

- **Placing content in session coordinates** instead of on anchors.
- **One anchor for a whole building**, with content metres away drifting.
- **Showing persistent content before relocalisation** has succeeded.
- **Ignoring privacy**: maps and meshes reveal the user's home (lesson 6.2).
- **Assuming planes are perfect**: edges are approximate and update over time.

## Try it

An AR app places virtual sticky notes on office walls. Users complain that notes are in the wrong place the next morning. What would you check and change?

Possible answer: check that notes are attached to persistent anchors (one per note or per wall area) rather than session coordinates, and that the app waits for relocalisation before showing them; store anchors with the saved map or a cloud anchor service; if the office changes a lot overnight (lighting, moved furniture), relocalisation may fail or be inaccurate: improve with more anchors near feature-rich areas, re-scan prompts, or markers; show a "finding your notes" state until anchors are tracked.

## Summary

- Devices build maps with SLAM and expose planes, meshes, depth and labels; RANSAC is a classic way to find planes in noisy points.
- Anchors keep content fixed to real places as tracking corrects itself; keep content near its anchor.
- Persistent and shared anchors need relocalisation against saved maps; handle the time before it succeeds.

## Key terms

- **SLAM:** Simultaneous localisation and mapping.
- **Point cloud:** A set of 3D points measured in the environment.
- **RANSAC:** Random sample consensus, robust model fitting with outliers.
- **Anchor:** A pose fixed to the real world and maintained by the runtime.
- **Relocalisation:** Recognising a known place to recover tracking against a saved map.
