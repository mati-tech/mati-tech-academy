---
title: Rasterisation and depth
module: 2
position: 3
minutes: 40
objectives:
  - Rasterise triangles with edge functions
  - Interpolate with barycentric coordinates
  - Resolve visibility with a depth buffer
skills: [rendering-fundamentals]
sources:
  - title: "Juan Pineda (1988): A parallel algorithm for polygon rasterization"
    url: https://dl.acm.org/doi/10.1145/378456.378457
  - title: "Scratchapixel: Rasterization"
    url: https://www.scratchapixel.com/lessons/3d-basic-rendering/rasterization-practical-implementation/
  - title: "Fabian Giesen: Triangle rasterization in practice"
    url: https://fgiesen.wordpress.com/2013/02/08/triangle-rasterization-in-practice/
---

## Why this matters

Rasterisation is what GPUs do billions of times per second: decide which pixels a triangle covers, interpolate its attributes (depth, colour, texture coordinates) across those pixels, and keep only the nearest surface at each pixel. Writing a small software rasteriser is the best way to understand GPU behaviour: why triangles are the universal primitive, why depth precision matters, why overdraw costs performance, and how texture coordinates get to the fragment shader.

## Edge functions

For a triangle with screen-space vertices A, B, C, the **edge function** `E_AB(P) = (P.x − A.x)(B.y − A.y) − (P.y − A.y)(B.x − A.x)` is positive on one side of edge AB and negative on the other. A pixel centre P is inside the triangle if all three edge functions have the same sign. This test is independent per pixel, so GPUs evaluate it in parallel over tiles.

## Barycentric coordinates

The three edge function values, divided by the triangle's (doubled) area, are the **barycentric coordinates** (w₀, w₁, w₂) of P, summing to 1. Any vertex attribute interpolates as `w₀·a₀ + w₁·a₁ + w₂·a₂`. (For textures under perspective, interpolate attribute/w and 1/w, then divide: **perspective-correct interpolation**.)

## The depth buffer

A **z-buffer** stores the nearest depth seen so far at each pixel; a new fragment is drawn only if it's nearer. Triangles can then be drawn in any order and still overlap correctly.

```python
import numpy as np
W, H = 60, 24
depth = np.full((H, W), np.inf)
color = np.full((H, W), " ", dtype="<U1")

def edge(a, b, p): return (p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])

def raster(tri, depths, ch):
    a, b, c = tri; area = edge(a, b, c)
    xs, ys = [p[0] for p in tri], [p[1] for p in tri]
    drawn = hidden = 0
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):          # bounding box
        for x in range(max(0, int(min(xs))), min(W, int(max(xs)) + 1)):
            p = (x + 0.5, y + 0.5)
            w0, w1, w2 = edge(b, c, p) / area, edge(c, a, p) / area, edge(a, b, p) / area
            if w0 >= 0 and w1 >= 0 and w2 >= 0:                               # inside (consistent winding)
                z = w0 * depths[0] + w1 * depths[1] + w2 * depths[2]          # barycentric interpolation
                if z < depth[y, x]: depth[y, x] = z; color[y, x] = ch; drawn += 1
                else: hidden += 1
    return drawn, hidden

# two intersecting triangles: '#' tilts from near (left) to far (right); 'o' is at constant middle depth
print(raster([(2, 2), (2, 22), (56, 12)], [0.2, 0.2, 0.9], "#"))
print(raster([(56, 2), (10, 12), (56, 22)], [0.5, 0.5, 0.5], "o"))
print("\n".join("".join(r) for r in color))
covered = np.isfinite(depth).sum()
print(f"pixels covered: {covered}")
```

```text
(542, 0)
(412, 50)
                                                            
                                                            
  ###                                                 oo    
  ########                                       ooooooo    
  ##############                            oooooooooooo    
  ###################                   oooooooooooooooo    
  ########################         ooooooooooooooooooooo    
  #############################ooooooooooooooooooooooooo    
  ########################oooooooooooooooooooooooooooooo    
  #######################ooooooooooooooooooooooooooooooo    
  #######################ooooooooooooooooooooooooooooooo    
  #######################ooooooooooooooooooooooooooooooo    
  #######################ooooooooooooooooooooooooooooooo    
  #######################ooooooooooooooooooooooooooooooo    
  #######################ooooooooooooooooooooooooooooooo    
  ########################oooooooooooooooooooooooooooooo    
  #############################ooooooooooooooooooooooooo    
  ########################         ooooooooooooooooooooo    
  ###################                   oooooooooooooooo    
  ##############                            oooooooooooo    
  ########                                       ooooooo    
  ###                                                 oo    
                                                            
                                                            
pixels covered: 792
```

The triangles **intersect**: on the left, the tilted `#` triangle is nearer and wins; to the right of where its depth passes 0.5, the `o` triangle wins. Painter's algorithm (sorting whole triangles by depth) can't handle that; a per-pixel depth buffer can. The printed counts (pixels written, fragments rejected) show **overdraw**: 542 + 412 = 954 fragments were written for 792 visible pixels, so 162 were shaded and then overwritten, while 50 `o` fragments were rejected by the depth test, which is wasted work GPUs try to avoid with early depth tests and front-to-back drawing.

## Practical details

- **Top-left fill rule**: pixels exactly on shared edges are assigned to one triangle, avoiding gaps and double coverage.
- **Clipping** against the near plane happens before perspective division (otherwise points behind the camera flip).
- **Depth precision**: perspective depth is non-linear (lesson 2.1); use a sensible near plane, 24/32-bit depth, or **reversed-Z** (depth 1 at near, 0 at far with floating point) to reduce z-fighting.
- **Anti-aliasing**: multisampling (MSAA) tests coverage at several sample points per pixel.
- **Transparency** breaks the simple z-buffer approach: transparent surfaces are sorted and blended after opaque ones, or use order-independent techniques.

## Common mistakes

- **Inconsistent winding** with sign-based inside tests.
- **No fill rule**, causing cracks or double-blended edges.
- **Interpolating textures linearly in screen space** under perspective.
- **Writing depth for transparent objects** in the wrong pass.
- **Tiny near planes** and z-fighting.

## Try it

For triangle A(0, 0), B(4, 0), C(0, 4) and point P(1, 1), compute the barycentric coordinates and the interpolated depth if the vertex depths are 0.2, 0.6 and 1.0.

Possible answer: area term = edge(A, B, C) = (0 − 0)(0 − 0) − (4 − 0)(4 − 0) = −16. w₀ (for A) = edge(B, C, P) / −16 = ((1 − 4)(4 − 0) − (1 − 0)(0 − 4)) / −16 = (−12 + 4) / −16 = 0.5; w₁ (for B) = edge(C, A, P) / −16 = ((1 − 0)(0 − 4) − (1 − 4)(0 − 0)) / −16 = 0.25; w₂ = 0.25. Depth = 0.5 × 0.2 + 0.25 × 0.6 + 0.25 × 1.0 = 0.5.

## Summary

- Edge functions decide coverage per pixel; barycentric coordinates interpolate attributes, with perspective correction for textures.
- A z-buffer resolves visibility per pixel, handling intersecting triangles that sorting can't; overdraw wastes shading.
- Fill rules, near-plane clipping, depth precision, MSAA and transparency handling complete a practical rasteriser.

## Key terms

- **Edge function:** A signed test of which side of an edge a point lies on.
- **Barycentric coordinates:** Weights expressing a point as a combination of triangle vertices.
- **Z-buffer (depth buffer):** Per-pixel storage of the nearest depth.
- **Overdraw:** Shading pixels that are later overwritten.
- **Fill rule:** Rule assigning edge pixels to exactly one triangle.
- **MSAA:** Multisample anti-aliasing.
