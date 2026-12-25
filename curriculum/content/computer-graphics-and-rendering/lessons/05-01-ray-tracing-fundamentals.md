---
title: Ray tracing fundamentals
module: 5
position: 1
minutes: 40
objectives:
  - Generate camera rays
  - Intersect rays with spheres and triangles
  - Trace shadows and reflections
skills: [ray-tracing-rendering]
sources:
  - title: "Peter Shirley: Ray Tracing in One Weekend"
    url: https://raytracing.github.io/
  - title: "Turner Whitted (1980): An improved illumination model for shaded display"
    url: https://dl.acm.org/doi/10.1145/358876.358882
  - title: "Möller and Trumbore (1997): Fast, minimum storage ray-triangle intersection"
    url: https://www.tandfonline.com/doi/abs/10.1080/10867651.1997.10487468
---

## Why this matters

Ray tracing models light the way physics describes it: along straight lines that bounce off surfaces. Shadows, reflections and refractions fall out naturally, without the special-case tricks rasterisers need. It's the basis of film rendering, product visualisation and architectural renders, and since 2018 GPUs have had dedicated hardware for it, so it's increasingly part of games. And a basic ray tracer is one of the most satisfying programs you can write: a few dozen lines produce a 3-D image.

## The algorithm (Whitted-style)

For each pixel:

1. Generate a **camera ray**: origin at the eye, direction through the pixel on an image plane.
2. Find the **nearest intersection** with the scene.
3. **Shade** it: for each light, cast a **shadow ray** towards the light; if blocked, no direct light.
4. For reflective surfaces, cast a **reflection ray** (R = D − 2(D·N)N) and add its colour, recursively up to a depth limit; similarly refraction (Snell's law) for glass.

## Intersections

- **Sphere** (centre C, radius r): solve |O + tD − C|² = r², a quadratic in t; take the smallest positive root.
- **Plane**: t = ((P₀ − O)·N) / (D·N).
- **Triangle**: the Möller–Trumbore algorithm computes t and barycentric coordinates in one go.
- Offset new rays slightly from the surface (an epsilon) to avoid hitting the surface they start on ("shadow acne" again).

```python
import numpy as np
W, H = 64, 28
spheres = [  # centre, radius, diffuse brightness, reflectivity
    (np.array([-1.1, 0.0, -4.0]), 1.0, 0.9, 0.0),
    (np.array([1.2, -0.2, -3.6]), 0.8, 0.5, 0.6),          # a shiny sphere
    (np.array([0.0, -1001.0, -4.0]), 1000.0, 0.3, 0.0),     # a huge sphere as the floor
]
light = np.array([-4.0, 5.0, 0.0])

def hit(o, d):
    best, idx = np.inf, -1
    for i, (c, r, _, _) in enumerate(spheres):
        oc = o - c; b = oc @ d; disc = b * b - (oc @ oc - r * r)
        if disc > 0:
            t = -b - np.sqrt(disc)
            if 1e-4 < t < best: best, idx = t, i
    return best, idx

def trace(o, d, depth=0):
    t, i = hit(o, d)
    if i < 0: return 0.05                                   # dark sky
    p = o + t * d; c, r, kd, refl = spheres[i]
    n = (p - c) / r
    to_l = light - p; dist = np.linalg.norm(to_l); to_l /= dist
    shadow_t, _ = hit(p + n * 1e-3, to_l)
    lit = 0.0 if shadow_t < dist else max(0.0, n @ to_l)
    colour = 0.08 + kd * lit
    if refl > 0 and depth < 3:
        rd = d - 2 * (d @ n) * n
        colour = (1 - refl) * colour + refl * trace(p + n * 1e-3, rd, depth + 1)
    return colour

img = np.zeros((H, W)); rays = 0
for y in range(H):
    for x in range(W):
        u = (x + 0.5) / W * 2 - 1; v = 1 - (y + 0.5) / H * 2
        d = np.array([u * 1.2, v * 1.2 * (H * 2 / W) - 0.25, -1.5]); d /= np.linalg.norm(d)   # characters ~2x tall; look slightly down
        img[y, x] = trace(np.array([0.0, 0.5, 0.0]), d); rays += 1
ramp = " .:-=+*#%@"
print("\n".join("".join(ramp[min(9, int(v * 9.99))] for v in row) for row in img))
print(f"camera rays: {rays}")
```

```text
                                                                
                                                                
                                                                
                                                                
                                                                
                                                                
                                                                
                                                                
                 @%%%#**=                                       
             @@@@@%%##**+=-:                                    
           %@@@%%%###**++=-:.             :::::..               
          %%%%%%###**++==--:.          :::::::::....            
..........######***++==--::.   ......:::::::::::..... ..........
::::::::::******+++==--::..    ::::::::=:::::::......  .........
::::::::::+++++===---::..      :::::-::-:::::........  .::::::::
::::::::::-===----:::..              .:---------:::::...::::::::
------------:::::...                 ..-------::::::...   ::::::
--------------                        ::::::::::::::.          :
---------------                   :::::::::::::::::             
-------------------------------------::::::                   ::
----------------------------------------::::::::::::::::::::::::
--------------------------------------------::::::::::::::::::::
-----------------------------------------------:::::::::::::::::
--------------------------------------------------::::::::::::::
----------------------------------------------------::::::::::::
-------------------------------------------------------:::::::::
---------------------------------------------------------:::::::
------------------------------------------------------------::::
camera rays: 1792
```

The left sphere is matte and lit from the upper left; the right one is darker but mixes in reflections of the floor and sky; both cast shadows (the blank areas) onto the floor, all from the same few lines of logic. At this resolution the image is crude, but the same code at 1920 × 1080 with real colours produces a recognisable classic ray-traced scene. (Per pixel, this traced one camera ray plus shadow and reflection rays; production renderers trace billions of rays per frame.)

## Strengths and costs

Ray tracing handles global effects naturally but is expensive: every pixel needs intersection tests against the scene, which is why acceleration structures (lesson 5.3) and hardware support are essential. Whitted-style ray tracing gives sharp shadows and perfect mirrors; soft shadows, glossy reflections and indirect light need many random rays per pixel: path tracing (lesson 5.2).

## Common mistakes

- **No epsilon offset**, causing self-intersection speckles.
- **Unnormalised directions** breaking intersection formulas.
- **Taking the far root** of the sphere quadratic.
- **Unbounded recursion** between mirrors.
- **Forgetting gamma** when writing images (lesson 1.2).

## Try it

A ray starts at O = (0, 0, 0) with direction D = (0, 0, −1). Does it hit a sphere at C = (0, 0, −5) with radius 1, and where?

Possible answer: OC = O − C = (0, 0, 5); b = OC·D = −5; c = OC·OC − r² = 25 − 1 = 24; discriminant b² − c = 1 > 0, so it hits. t = −b − √1 = 5 − 1 = 4, at point (0, 0, −4), the front of the sphere; the normal there is (0, 0, 1).

## Summary

- Ray tracing shoots camera rays per pixel, finds the nearest hit, and shades with shadow rays and recursive reflection and refraction rays.
- Intersection formulas exist for spheres, planes and triangles (Möller–Trumbore); offset secondary rays to avoid self-hits.
- It handles shadows and reflections naturally but needs acceleration structures and many samples for soft effects.

## Key terms

- **Camera ray:** A ray from the eye through a pixel.
- **Shadow ray:** A ray towards a light to test visibility.
- **Reflection ray:** A ray in the mirror direction.
- **Whitted ray tracing:** Recursive ray tracing with shadows, reflection and refraction.
- **Epsilon offset:** A small shift to avoid self-intersection.
