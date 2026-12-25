---
title: 2D graphics and transformations
module: 1
position: 3
minutes: 35
objectives:
  - Use homogeneous coordinates in 2D
  - Compose translations, rotations and scaling
  - Draw lines and shapes on a raster
skills: [rendering-fundamentals]
sources:
  - title: "Bresenham (1965): Algorithm for computer control of a digital plotter"
    url: https://ieeexplore.ieee.org/document/5388473
  - title: "MDN: CSS transform functions (matrix)"
    url: https://developer.mozilla.org/en-US/docs/Web/CSS/transform-function/matrix
  - title: "Scratchapixel: Geometry (points, vectors, matrices)"
    url: https://www.scratchapixel.com/lessons/mathematics-physics-for-computer-graphics/geometry/
---

## Why this matters

Every user interface, map, game sprite, chart and CSS animation moves, rotates and scales things on screen. Under the hood these are matrix multiplications, the same idea that later handles 3-D cameras. Getting the order of transformations right (rotate around the object's centre, not the screen corner) and drawing primitives efficiently on a pixel grid are basic skills for any graphics programmer.

## Homogeneous coordinates

A 2-D point `(x, y)` becomes `(x, y, 1)`; then translation, rotation and scaling are all 3 × 3 matrices, and combinations are matrix products:

```
T(tx, ty) = [[1, 0, tx], [0, 1, ty], [0, 0, 1]]
R(θ)      = [[cos θ, −sin θ, 0], [sin θ, cos θ, 0], [0, 0, 1]]
S(sx, sy) = [[sx, 0, 0], [0, sy, 0], [0, 0, 1]]
```

With column vectors, `M = T · R · S` applies S first, then R, then T. Order matters: rotating then translating differs from translating then rotating.

## Transforming and drawing a shape

```python
import numpy as np

def T(tx, ty): return np.array([[1, 0, tx], [0, 1, ty], [0, 0, 1.0]])
def R(deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
def S(sx, sy): return np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1.0]])

def bresenham(x0, y0, x1, y1):                  # integer line rasterisation
    pts = []; dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1); err = dx + dy
    while True:
        pts.append((x0, y0))
        if (x0, y0) == (x1, y1): return pts
        e2 = 2 * err
        if e2 >= dy: err += dy; x0 += sx
        if e2 <= dx: err += dx; y0 += sy

square = np.array([[-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float).T     # unit square around the origin
W, H = 60, 24
canvas = [[" "] * W for _ in range(H)]
def draw(points, ch):
    p = points[:2].T
    for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, axis=0)):
        for x, y in bresenham(int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))):
            if 0 <= x < W and 0 <= y < H: canvas[y][x] = ch

draw(T(12, 12) @ S(8, 4) @ square, "o")                       # scaled, then moved: axis-aligned box
draw(T(40, 12) @ R(30) @ S(8, 4) @ square, "#")                # scale, rotate about its centre, then move
draw(R(30) @ T(40, 12) @ S(8, 4) @ square, ".")                # wrong order: rotates around the canvas origin
print("\n".join("".join(r) for r in canvas))
M = T(40, 12) @ R(30) @ S(8, 4)
print("combined matrix for '#':\n", np.round(M, 3))
```

```text
                                                            
                                                            
                                                            
                                                            
                                                            
                                   #                        
                                  # ##                      
                                  #   ##                    
    ooooooooooooooooo            #      ##                  
    o               o           #         #                 
    o               o           #          ##               
    o               o          #             ##             
    o               o           ##             ##           
    o               o             ##             #          
    o               o               ##          #           
    o               o                 #         #           
    ooooooooooooooooo                  ##      #            
                                         ##   #             
                                           ## #             
                                             #              
                                                            
                                                            
                                                            
                        .                                   
combined matrix for '#':
 [[ 6.928 -2.    40.   ]
 [ 4.     3.464 12.   ]
 [ 0.     0.     1.   ]]
```

The `#` box is rotated about its own centre because rotation happens while it's still at the origin; the `.` version is translated first and then rotated about the canvas origin (top-left), so it swings mostly out of view. Characters are about twice as tall as wide, so shapes look stretched vertically here; real renderers account for the pixel aspect ratio in the projection.

## Rasterising primitives

- **Lines**: Bresenham's algorithm uses only integer additions; Xiaolin Wu's algorithm adds anti-aliasing.
- **Polygons**: scanline filling or, as GPUs do, testing each pixel centre against the triangle edges (lesson 2.3).
- **Curves**: Bézier curves (fonts, SVG paths) are subdivided into line segments or rasterised directly.
- **Anti-aliasing**: compute partial coverage (analytic, supersampling or MSAA) instead of all-or-nothing pixels.

## Scene graphs

Interfaces and games organise objects hierarchically: a wheel's transform is relative to the car, the car's to the world. The world transform of a node is the product of its ancestors' matrices. This is exactly how CSS transforms, SVG groups, game engines and 3-D modelling tools work.

## Common mistakes

- **Wrong transformation order.**
- **Rotating around the origin** instead of the object's centre.
- **Mixing row-vector and column-vector conventions** (some libraries multiply on the left, others on the right).
- **Forgetting the y-axis direction**: screen y usually points down, maths y up.
- **No anti-aliasing**, giving jagged edges.

## Try it

Write the matrix that rotates an object 90° about the point (5, 3).

Possible answer: translate the point to the origin, rotate, translate back: `M = T(5, 3) · R(90°) · T(−5, −3)`. With R(90°) = [[0, −1, 0], [1, 0, 0], [0, 0, 1]], this gives [[0, −1, 8], [1, 0, −2], [0, 0, 1]]; check: (5, 3) maps to (0·5 − 3 + 8, 5 + 0 − 2) = (5, 3), so the centre stays fixed.

## Summary

- Homogeneous coordinates make translation, rotation and scaling 3 × 3 matrices that compose by multiplication; order matters.
- Rotate or scale about an object's centre by translating to the origin first, or by building transforms in local space.
- Lines, polygons and curves are rasterised with algorithms like Bresenham's and edge tests, with anti-aliasing; scene graphs combine transforms hierarchically.

## Key terms

- **Homogeneous coordinates:** Adding a coordinate (1 for points) so translations become matrix products.
- **Affine transformation:** A combination of linear transformation and translation.
- **Bresenham's algorithm:** An integer line rasterisation algorithm.
- **Scene graph:** A hierarchy of objects with relative transforms.
- **Supersampling:** Rendering at higher resolution and averaging for anti-aliasing.
