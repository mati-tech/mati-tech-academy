---
title: Acceleration structures
module: 5
position: 3
minutes: 35
objectives:
  - Build bounding volume hierarchies
  - Measure the speed-up
  - Explain hardware ray tracing
skills: [ray-tracing-rendering]
sources:
  - title: "Wald (2007): On fast construction of SAH-based bounding volume hierarchies"
    url: https://ieeexplore.ieee.org/document/4342588
  - title: "Jacco Bikker: How to build a BVH (article series)"
    url: https://jacco.ompf2.com/2022/04/13/how-to-build-a-bvh-part-1-basics/
  - title: "Microsoft: DirectX Raytracing (DXR) functional spec"
    url: https://microsoft.github.io/DirectX-Specs/d3d/Raytracing.html
---

## Why this matters

A production scene can have hundreds of millions of triangles, and a path tracer needs billions of rays per frame or image. Testing every ray against every triangle would take years. **Acceleration structures**, mainly **bounding volume hierarchies (BVHs)**, cut the work per ray from millions of tests to a few dozen by skipping whole groups of objects the ray can't hit. They're the reason ray tracing is practical, and modern GPUs build and traverse them in dedicated hardware.

## Bounding volume hierarchies

- Wrap groups of primitives in **axis-aligned bounding boxes (AABBs)**; boxes contain smaller boxes, down to leaves with a few primitives.
- A ray first tests the root box; if it misses, everything inside is skipped; if it hits, test the children, nearest first.
- Building: split primitives recursively (median split along the longest axis is simple; the **surface area heuristic (SAH)** estimates traversal cost and gives much better trees).
- Ray–box test: the **slab method** computes entry and exit distances on each axis.

```python
import numpy as np, time
rng = np.random.default_rng(2)
N = 3000
centres = rng.uniform(-50, 50, (N, 3)); radii = rng.uniform(0.3, 1.2, N)          # a cloud of spheres

def ray_sphere(o, d, i):
    oc = o - centres[i]; b = oc @ d; disc = b * b - (oc @ oc - radii[i] ** 2)
    if disc < 0: return np.inf
    t = -b - np.sqrt(disc); return t if t > 1e-4 else np.inf

def build(idx, depth=0):
    lo = (centres[idx] - radii[idx, None]).min(0); hi = (centres[idx] + radii[idx, None]).max(0)
    if len(idx) <= 4: return {"lo": lo, "hi": hi, "leaf": idx}
    axis = np.argmax(hi - lo); order = idx[np.argsort(centres[idx, axis])]; mid = len(order) // 2
    return {"lo": lo, "hi": hi, "kids": [build(order[:mid], depth + 1), build(order[mid:], depth + 1)]}

def slab(o, inv_d, lo, hi):
    t1, t2 = (lo - o) * inv_d, (hi - o) * inv_d
    tmin, tmax = np.minimum(t1, t2).max(), np.maximum(t1, t2).min()
    return tmin if tmax >= max(tmin, 0) else np.inf

def traverse(node, o, d, inv_d, stats, best=np.inf):
    stats["boxes"] += 1
    if slab(o, inv_d, node["lo"], node["hi"]) >= best: return best
    if "leaf" in node:
        for i in node["leaf"]:
            stats["prims"] += 1; best = min(best, ray_sphere(o, d, i))
        return best
    kids = sorted(node["kids"], key=lambda k: slab(o, inv_d, k["lo"], k["hi"]))   # nearest child first
    for k in kids: best = traverse(k, o, d, inv_d, stats, best)
    return best

t0 = time.perf_counter(); root = build(np.arange(N)); t_build = time.perf_counter() - t0
rays = [(np.array([0, 0, -80.0]), (lambda v: v / np.linalg.norm(v))(np.array([*rng.uniform(-0.5, 0.5, 2), 1.0]))) for _ in range(200)]
stats = {"boxes": 0, "prims": 0}; t0 = time.perf_counter(); hits_bvh = []
for o, d in rays:
    with np.errstate(divide="ignore"): inv_d = 1 / d
    hits_bvh.append(traverse(root, o, d, inv_d, stats))
t_bvh = time.perf_counter() - t0
t0 = time.perf_counter(); hits_brute = [min(ray_sphere(o, d, i) for i in range(N)) for o, d in rays]; t_brute = time.perf_counter() - t0
print(f"BVH build: {t_build * 1e3:.0f} ms for {N} spheres")
print(f"brute force: {N} sphere tests per ray, {t_brute * 1e3 / len(rays):.2f} ms per ray")
print(f"BVH: {stats['prims'] / len(rays):.0f} sphere tests + {stats['boxes'] / len(rays):.0f} box tests per ray, {t_bvh * 1e3 / len(rays):.2f} ms per ray")
print("same nearest hits:", np.allclose(hits_bvh, hits_brute), f"({np.isfinite(hits_brute).sum()} of {len(rays)} rays hit something)")
```

```text
BVH build: 24 ms for 3000 spheres
brute force: 3000 sphere tests per ray, 7.95 ms per ray
BVH: 16 sphere tests + 72 box tests per ray, 0.55 ms per ray
same nearest hits: True (78 of 200 rays hit something)
```

The BVH cuts the work per ray from 3,000 sphere tests to about 16 sphere tests plus 72 cheap box tests, and the time per ray about 14-fold; the gap widens with scene size: cost grows roughly with log(N) instead of N. Results are identical to brute force. (In this Python demo the per-node overhead hides part of the gain; compiled and hardware implementations show it fully.)

## Real systems

- **SAH builds** for quality, faster **binned** or **LBVH** (Morton-code) builds for dynamic scenes; **refitting** updates boxes for animated geometry without rebuilding.
- **Two-level structures**: bottom-level BVHs per mesh, a top-level structure of instances (as in DXR, Vulkan ray tracing and Metal).
- **Hardware**: RT cores (NVIDIA), ray accelerators (AMD), Apple and Intel equivalents traverse BVHs and test triangles in fixed-function units; libraries like Embree (CPU) and OptiX (GPU) provide optimised builds and traversal.
- Other structures: k-d trees, grids, octrees (also used for collision detection and spatial queries in games).

## Common mistakes

- **Brute-force ray tests** on non-trivial scenes.
- **Poor splits** (median on a bad axis) giving deep, overlapping trees.
- **Rebuilding everything every frame** when refitting would do.
- **Not traversing nearest child first.**
- **Ignoring numerical robustness** in slab tests (rays parallel to axes).

## Try it

A scene has 10 million triangles. Roughly how many box and triangle tests might a well-built BVH need per ray, compared with brute force?

Possible answer: brute force needs 10 million triangle tests. A balanced BVH with about 4 triangles per leaf has depth around log₂(2.5 million) ≈ 21; a ray typically visits a few dozen to a few hundred nodes and tests a few dozen triangles, so on the order of 100–500 tests instead of 10 million, tens of thousands of times fewer.

## Summary

- BVHs group primitives in nested bounding boxes so rays skip whole groups; traversal cost grows roughly logarithmically with scene size.
- Build with median splits for simplicity or SAH for quality; use slab tests and nearest-first traversal; refit for animation.
- Real renderers use two-level BVHs with hardware or optimised libraries (Embree, OptiX, DXR, Vulkan RT).

## Key terms

- **Acceleration structure:** A data structure that speeds up ray–scene queries.
- **BVH:** Bounding volume hierarchy.
- **AABB:** Axis-aligned bounding box.
- **Surface area heuristic (SAH):** A cost model for building good BVHs.
- **Slab test:** Ray–box intersection by axis intervals.
- **Two-level acceleration structure:** Per-mesh BVHs plus a top-level structure of instances.
