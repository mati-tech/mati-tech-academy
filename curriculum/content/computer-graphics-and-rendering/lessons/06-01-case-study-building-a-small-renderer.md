---
title: "Case study: building a small renderer"
module: 6
position: 1
minutes: 45
objectives:
  - Combine geometry, rasterisation and shading
  - Verify a renderer against references
  - Structure rendering code
skills: [rendering-fundamentals, real-time-graphics]
sources:
  - title: "Dmitry Sokolov: tinyrenderer (how OpenGL works, step by step)"
    url: https://github.com/ssloy/tinyrenderer/wiki
  - title: "Scratchapixel: Rasterization"
    url: https://www.scratchapixel.com/lessons/3d-basic-rendering/rasterization-practical-implementation/
  - title: "LearnOpenGL"
    url: https://learnopengl.com/
---

## Why this matters

Each lesson so far covered one piece. A renderer is all of them working together: a mesh, transforms, a camera, rasterisation with a depth buffer, interpolated normals and lighting. Building a small one end to end (and checking it against things you can calculate exactly) is how graphics programmers learn where bugs hide, and it makes GPU APIs and engine code far easier to understand.

## The renderer

We render a lit sphere mesh (lesson 2.2's UV sphere) with a perspective camera, per-pixel Lambert shading from interpolated vertex normals, a z-buffer and gamma encoding, all on the CPU with NumPy:

```python
import numpy as np

def uv_sphere(stacks=16, slices=32):
    v = [(np.sin(np.pi * i / stacks) * np.cos(2 * np.pi * j / slices), np.cos(np.pi * i / stacks),
          np.sin(np.pi * i / stacks) * np.sin(2 * np.pi * j / slices)) for i in range(stacks + 1) for j in range(slices)]
    f = []
    for i in range(stacks):
        for j in range(slices):
            a, b = i * slices + j, i * slices + (j + 1) % slices
            if i: f.append((a, b, a + slices))
            if i < stacks - 1: f.append((b, b + slices, a + slices))
    return np.array(v), np.array(f)

def perspective(fov, aspect, n, fa):
    t = 1 / np.tan(np.radians(fov) / 2)
    return np.array([[t / aspect, 0, 0, 0], [0, t, 0, 0], [0, 0, (fa + n) / (n - fa), 2 * fa * n / (n - fa)], [0, 0, -1, 0]])

W, H = 72, 32
V, F = uv_sphere()
normals = V.copy()                                      # unit sphere: normal = position
model = np.eye(4); model[2, 3] = -3.0                   # move the sphere 3 units in front of the camera
P = perspective(50, W / (2 * H), 0.1, 10)               # character cells are ~2x taller than wide
clip = (P @ model @ np.c_[V, np.ones(len(V))].T).T
ndc = clip[:, :3] / clip[:, 3:4]
sx = (ndc[:, 0] + 1) / 2 * W; sy = (1 - ndc[:, 1]) / 2 * H; sz = ndc[:, 2]
light = np.array([-0.6, 0.6, 0.55]); light /= np.linalg.norm(light)

zbuf = np.full((H, W), np.inf); img = np.zeros((H, W)); culled = 0
ys, xs = np.mgrid[0:H, 0:W] + 0.5
for tri in F:
    a, b, c = tri
    area = (sx[b] - sx[a]) * (sy[c] - sy[a]) - (sy[b] - sy[a]) * (sx[c] - sx[a])
    if area >= 0: culled += 1; continue                 # back-face culling (screen y points down)
    x0, x1 = int(max(0, min(sx[[a, b, c]]))), int(min(W - 1, max(sx[[a, b, c]]))) + 1
    y0, y1 = int(max(0, min(sy[[a, b, c]]))), int(min(H - 1, max(sy[[a, b, c]]))) + 1
    px, py = xs[y0:y1, x0:x1], ys[y0:y1, x0:x1]
    w0 = ((sx[b] - px) * (sy[c] - py) - (sy[b] - py) * (sx[c] - px)) / area
    w1 = ((sx[c] - px) * (sy[a] - py) - (sy[c] - py) * (sx[a] - px)) / area
    w2 = 1 - w0 - w1
    inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
    z = w0 * sz[a] + w1 * sz[b] + w2 * sz[c]
    zb = zbuf[y0:y1, x0:x1]; nearer = inside & (z < zb)
    n = w0[..., None] * normals[a] + w1[..., None] * normals[b] + w2[..., None] * normals[c]
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    shade = 0.03 + 0.9 * np.clip(n @ light, 0, None)    # linear light
    zb[nearer] = z[nearer]; img[y0:y1, x0:x1][nearer] = shade[nearer]
srgb = np.where(img <= 0.0031308, 12.92 * img, 1.055 * img ** (1 / 2.4) - 0.055)   # encode for display
ramp = " .:-=+*#%@"
print("\n".join("".join(ramp[min(9, int(v * 9.99))] if np.isfinite(zb) else " " for v, zb in zip(r, zr)) for r, zr in zip(srgb, zbuf)))

# verification: the projected sphere should cover a predictable area
covered = np.isfinite(zbuf).sum()
r_proj = np.tan(np.arcsin(1 / 3)) / np.tan(np.radians(25))     # angular radius / half-FOV, in NDC units (vertically)
expected = np.pi * (r_proj * H / 2) * (r_proj * H / 2 * 2)      # ellipse in character cells (x stretched by 2)
print(f"triangles {len(F)}, back-face culled {culled}; covered pixels {covered}, expected about {expected:.0f}")
```

```text
                                                                        
                                                                        
                                                                        
                                                                        
                             @@@@@%%%%%%%%#                             
                        @@@@@@@@@@%%%%%%%%%####*                        
                     @@@@@@@@@@@@%%%%%%%%%%#####***                     
                   @@@@@@@@@@@@@%%%%%%%%%%%######***+                   
                 @@@@@@@@@@@@@@%%%%%%%%%%%######****++=                 
                @@@@@@@@@@@@@@%%%%%%%%%%%#######****+++=                
              @@@@@@@@@@@@@@%%%%%%%%%%%%#######*****+++=-.              
              @@@@@@@@@@@@%%%%%%%%%%%%########*****+++==-:              
             @@@@@@@@@@@%%%%%%%%%%%%%########******+++==-:.             
            @@@@@@@@@%%%%%%%%%%%%%%#########******+++===-:..            
            %@@@@@%%%%%%%%%%%%%%%##########******++++==-:...            
            %%%%%%%%%%%%%%%%%%%##########******++++===--:...            
            %%%%%%%%%%%%%%%%%##########*******++++===--:....            
            %%%%%%%%%%%%%%###########*******+++++===--:.....            
            %%%%%%%%%%%############********++++===---:......            
             ##%%################********+++++===--:.......             
              ################********++++++===--::.......              
              *###########**********++++++===---:.........              
                *****************++++++====---:.........                
                 ***********++++++++====---::..........                 
                   +++++++++++++=====---::...........                   
                     ============----::............                     
                        :------:::..............                        
                             ..............                             
                                                                        
                                                                        
                                                                        
                                                                        
triangles 960, back-face culled 696; covered pixels 916, expected about 925
```

The image shows a smoothly shaded sphere lit from the upper left. Two checks give confidence: back-face culling removes 696 of 960 triangles, which is right: from 3 units away a perspective camera sees only about a third of a unit sphere's surface (the visible cap is smaller than a hemisphere), so roughly two thirds of the triangles face away; and the number of covered pixels matches the area predicted from the sphere's angular size and the camera's field of view to within a few percent (the mesh is a polygon slightly smaller than the true sphere, and edge pixels are counted all-or-nothing).

## Structuring a real renderer

- **Resources**: meshes, textures, materials, shaders with clear ownership and loading.
- **Scene**: a graph of nodes with transforms, cameras, lights.
- **Frame**: culling, sorting, building draw lists, rendering passes (shadow, depth pre-pass, opaque, transparent, post).
- **Back ends**: an abstraction over APIs if you need portability (or use bgfx, wgpu, SDL_GPU).
- **Testing**: golden-image tests that compare renders with references (with tolerances), plus analytic checks like the area test above.

## Common mistakes

- **Writing everything at once** instead of verifying stage by stage.
- **No reference images** or analytic tests.
- **Mixing coordinate conventions** between stages.
- **Gamma mistakes** at the end of the pipeline.
- **Optimising before it's correct.**

## Try it

Your renderer shows the sphere inside out: you see the back of it and the lighting looks inverted. Name two likely causes.

Possible answer: (1) the culling sign or winding is reversed (culling front faces instead of back faces), often because screen y points down and the area sign flips; (2) the depth test is reversed (keeping farther fragments: `z > zbuf` or the wrong depth convention for the API). Also check that normals point outward (consistent winding when computing them).

## Summary

- A small renderer combines a mesh, MVP transforms, rasterisation with edge functions and a depth buffer, interpolated normals, lighting and gamma encoding.
- Verify with analytic checks (culling ratios, projected areas) and reference images before optimising.
- Structure real renderers into resources, scene, frame passes and API back ends, with golden-image tests.

## Key terms

- **Software rasteriser:** A renderer that rasterises on the CPU.
- **Golden-image test:** Comparing a render with an approved reference.
- **Render pass:** A stage rendering into a set of targets.
- **Draw list:** The sorted set of draws for a frame.
- **Back end:** The layer that talks to a specific graphics API.
