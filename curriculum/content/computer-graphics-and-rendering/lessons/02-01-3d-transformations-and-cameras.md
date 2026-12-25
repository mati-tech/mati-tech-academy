---
title: 3D transformations and cameras
module: 2
position: 1
minutes: 40
objectives:
  - Build model, view and projection matrices
  - Apply perspective division
  - Map to screen coordinates
skills: [rendering-fundamentals]
sources:
  - title: "Song Ho Ahn: OpenGL projection matrix"
    url: https://www.songho.ca/opengl/gl_projectionmatrix.html
  - title: "Scratchapixel: The perspective and orthographic projection matrix"
    url: https://www.scratchapixel.com/lessons/3d-basic-rendering/perspective-and-orthographic-projection-matrix/
  - title: "LearnOpenGL: Coordinate systems"
    url: https://learnopengl.com/Getting-started/Coordinate-Systems
---

## Why this matters

To draw a 3-D world on a flat screen, every vertex must travel through a chain of coordinate systems: from the model's own space, into the world, into the camera's view, through a perspective projection that makes distant things smaller, and finally to pixel coordinates. This **model–view–projection (MVP)** pipeline is the same in every game engine, CAD program and WebGL page; bugs in it (objects disappearing, stretched views, inverted controls) are among the most common in graphics code.

## The chain of spaces

1. **Model (object) space**: vertices relative to the object's origin.
2. **World space**: model matrix M places, rotates and scales the object.
3. **View (camera) space**: view matrix V moves the world so the camera sits at the origin looking down −z (OpenGL convention). Built with a **look-at** function from eye position, target and up vector.
4. **Clip space**: projection matrix P maps the visible **view frustum** (field of view, aspect ratio, near and far planes) to a box; perspective comes from putting −z into the w coordinate.
5. **Normalised device coordinates (NDC)**: divide by w (**perspective division**); visible points lie in [−1, 1].
6. **Screen space**: the viewport transform maps NDC to pixels.

`clip = P · V · M · vertex`

## Projecting a cube

```python
import numpy as np

def look_at(eye, target, up):
    f = target - eye; f = f / np.linalg.norm(f)
    s = np.cross(f, up); s = s / np.linalg.norm(s)
    u = np.cross(s, f)
    V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = s, u, -f
    V[:3, 3] = -V[:3, :3] @ eye
    return V

def perspective(fov_deg, aspect, near, far):
    f = 1 / np.tan(np.radians(fov_deg) / 2)
    return np.array([[f / aspect, 0, 0, 0], [0, f, 0, 0],
                     [0, 0, (far + near) / (near - far), 2 * far * near / (near - far)], [0, 0, -1, 0]])

def rot_y(deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]])

cube = np.array([[x, y, z, 1] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float).T
edges = [(a, b) for a in range(8) for b in range(a + 1, 8) if bin(a ^ b).count("1") == 1]
W, H = 64, 28
P = perspective(60, (W / 2) / H, 0.1, 100)               # character cells are ~2x taller than wide
V = look_at(np.array([2.4, 1.9, 3.4]), np.zeros(3), np.array([0, 1.0, 0]))
M = rot_y(25)
clip = P @ V @ M @ cube
ndc = clip[:3] / clip[3]                                   # perspective division
sx = (ndc[0] + 1) / 2 * (W - 1); sy = (1 - ndc[1]) / 2 * (H - 1)   # viewport: flip y for screen rows

canvas = [[" "] * W for _ in range(H)]
for a, b in edges:
    for t in np.linspace(0, 1, 60):
        x, y = int(round(sx[a] + t * (sx[b] - sx[a]))), int(round(sy[a] + t * (sy[b] - sy[a])))
        canvas[y][x] = "#" if ndc[2][a] + ndc[2][b] < 2 * np.median(ndc[2]) else "."
print("\n".join("".join(r) for r in canvas))
print("NDC depth of the nearest and farthest vertex:", np.round([ndc[2].min(), ndc[2].max()], 4))
```

```text
                                                                
                                                                
                                                                
                                                                
                                                                
                                                                
                                                                
                       #................                        
                   #####.               ...#                    
                ####    .                 .##                   
               ###########################.##                   
                #        .                . #                   
                #        .                .##                   
                #        .                .#                    
                ##       .               ..#                    
                 #       .........       . #                    
                 #     ...       ......... #                    
                 ##   ..                 .#                     
                  #  ..                  .#                     
                  # ..                   .#                     
                  ####                   .#                     
                     #################   ##                     
                                     #####                      
                                                                
                                                                
                                                                
                                                                
                                                                
NDC depth of the nearest and farthest vertex: [0.9375 0.9689]
```

Edges nearer the camera are drawn with `#`, farther ones with `.`; the far face looks smaller because of the perspective division. Notice how close together the NDC depth values are: perspective depth is non-linear, concentrating precision near the near plane, which is why a too-small near plane causes **z-fighting** (lesson 2.3).

## Conventions to check

- **Handedness and axes**: OpenGL uses right-handed view space looking down −z with NDC z in [−1, 1]; Direct3D, Vulkan and Metal use z in [0, 1], and Vulkan's NDC y points down.
- **Row versus column vectors** and matrix storage order (row-major or column-major) differ between libraries and shading languages.
- **Normals** transform with the inverse transpose of the model matrix (lesson 2.2), not the model matrix itself, when scaling is non-uniform.
- Use a maths library (GLM, glMatrix, NumPy-based code, engine math types) and test with known cases.

## Common mistakes

- **Forgetting perspective division.**
- **Wrong aspect ratio**, stretching the image.
- **Near plane too close**, wasting depth precision.
- **Mixing API conventions** for depth range and y direction.
- **Gimbal lock** with Euler angles for cameras; use quaternions for orientation.

## Try it

A camera has a 90° vertical field of view and an aspect ratio of 16:9. A point in view space is at (2, 1, −4). Where does it land in NDC (x, y), ignoring depth?

Possible answer: f = 1 / tan(45°) = 1. Clip x = (1 / (16/9)) × 2 = 1.125, clip y = 1 × 1 = 1, w = 4. NDC x = 1.125 / 4 ≈ 0.28, NDC y = 1 / 4 = 0.25: right of centre and a little above it, inside the visible range.

## Summary

- Vertices go from model to world (M), view (V) and clip space (P), then through perspective division to NDC and the viewport to pixels.
- Look-at builds view matrices; perspective matrices encode field of view, aspect ratio and near and far planes, with non-linear depth.
- Check API conventions (handedness, depth range, y direction, matrix order) and use tested maths libraries.

## Key terms

- **Model, view, projection matrices:** Transforms from object to world, world to camera, camera to clip space.
- **View frustum:** The region of space visible to the camera.
- **Perspective division:** Dividing by w to get normalised device coordinates.
- **NDC:** Normalised device coordinates.
- **Viewport transform:** Mapping NDC to pixel coordinates.
- **Z-fighting:** Flickering when surfaces have nearly equal depth values.
