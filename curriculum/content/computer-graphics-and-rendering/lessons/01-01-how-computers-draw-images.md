---
title: How computers draw images
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Distinguish raster and vector graphics
  - Describe the rendering pipeline at a high level
  - Compare rasterisation and ray tracing
skills: [rendering-fundamentals]
sources:
  - title: "Scratchapixel: Rendering an image of a 3D scene"
    url: https://www.scratchapixel.com/lessons/3d-basic-rendering/rendering-3d-scene-overview/
  - title: "Pharr, Jakob and Humphreys: Physically Based Rendering (4th ed.)"
    url: https://pbr-book.org/
  - title: "Khronos Group: OpenGL rendering pipeline overview"
    url: https://www.khronos.org/opengl/wiki/Rendering_Pipeline_Overview
---

## Why this matters

Every frame of a video game, every Pixar film, every architectural visualisation, map, CAD model, medical 3-D scan and user interface is produced by rendering: turning a description of a scene into pixels. Games must do it 60–240 times per second; film studios spend hours per frame for photorealism. Understanding how rendering works lets you build engines and tools, write shaders, make visualisations faster, and understand why your game stutters or your render is noisy.

## Raster and vector

- **Raster images** are grids of pixels (photos, screens, textures). Resolution is fixed; scaling up blurs or shows blocks.
- **Vector graphics** describe shapes mathematically (SVG, fonts, PDF drawings). They scale perfectly, but must be **rasterised** to display on a pixel screen.
- 3-D rendering is a kind of rasterisation from a mathematical scene description: geometry (usually triangles), materials, lights and a camera.

## The two main approaches

| | Rasterisation | Ray tracing |
|---|---|---|
| Idea | Project each triangle onto the screen, fill the pixels it covers | For each pixel, shoot a ray into the scene and see what it hits |
| Loop | For each object → for each pixel it covers | For each pixel → for each object (accelerated) |
| Strengths | Very fast; GPUs built for it; real-time games | Natural reflections, refractions, shadows, global illumination |
| Weaknesses | Shadows and reflections need tricks | Expensive; noise in path tracing |
| Used in | Games, UIs, CAD viewers | Film, product visualisation, and increasingly games (hybrid) |

Modern games combine them: rasterisation for primary visibility, ray tracing (accelerated by RT cores) for reflections, shadows and lighting.

## The pipeline at a glance

1. **Scene**: meshes, materials, lights, camera (module 2).
2. **Geometry processing**: transform vertices from model space to world, camera and screen space (lessons 1.3, 2.1).
3. **Rasterisation**: decide which pixels each triangle covers, keep the nearest with a depth buffer (lesson 2.3).
4. **Shading**: compute each pixel's colour from materials, textures and lights (module 3).
5. **Post-processing**: tone mapping, anti-aliasing, effects; output to the display (lesson 1.2, 3.3).

A tiny "renderer" that rasterises a filled circle with smooth edges into a character grid shows the essence: decide coverage per pixel, then shade:

```python
import numpy as np
W, H = 48, 22
ys, xs = np.mgrid[0:H, 0:W]
# pixel centres in a coordinate system where the circle has radius 9 (characters are ~2x taller than wide)
px, py = (xs + 0.5) / 2.0, ys + 0.5
dist = np.sqrt((px - 12) ** 2 + (py - 11) ** 2)
coverage = np.clip(9.5 - dist, 0, 1)                     # 1 inside, 0 outside, a ramp at the edge (anti-aliasing)
light = np.clip(1 - (px - 8) ** 2 / 200 - (py - 6) ** 2 / 200, 0, 1)   # brighter towards the upper left
image = coverage * (0.35 + 0.65 * light)
ramp = " .:-=+*#%@"
for row in image:
    print("".join(ramp[int(v * (len(ramp) - 1))] for v in row))
print(f"pixels at least partly covered: {(coverage > 0).sum()} of {W * H}")
```

```text
                                                
                                                
                .-=**#%%%##*+=:.                
             -+#%%%%%%%%%%%#####*=:             
          .=#%%%%%%%%%%%%%%#####***+:           
         -*%%%%%%%%%%%%%%%%%#####***+=:         
        =%%%%%%%%%%%%%%%%%%%#####***+++:        
       =%%%%%%%%%%%%%%%%%%%#####****+++=:       
      -#%%%%%%%%%%%%%%%%%%%#####****+++=-.      
     .=%%%%%%%%%%%%%%%%%%######****+++===:      
     .+##%%%%%%%%%%%%%%#######****++++===:      
     .+#####%%%%%%%%########*****++++===-:      
      =###################******+++====--.      
      :**##############*******++++===---:.      
       -*******************+++++====----.       
        -+*************+++++++====-----.        
         :=+++++++++++++++======-----:.         
           :=+++++++========-------:.           
             .:-========--------:..             
                 .:::-----:::..                 
                                                
                                                
pixels at least partly covered: 560 of 1056
```

Real renderers do the same thing for millions of pixels and triangles, with coverage from triangle tests, shading from physical light models, and output to real pixels instead of characters.

## Common mistakes

- **Confusing resolution with quality**: shading, anti-aliasing and lighting matter as much.
- **Thinking ray tracing is always slow** (hardware acceleration changed that) or rasterisation always fast (huge scenes and overdraw).
- **Ignoring colour management** from the start (lesson 1.2).
- **Treating the pipeline as magic** rather than understandable steps.
- **Starting with a full engine** before understanding the basics.

## Try it

A 4K display (3840 × 2160) at 120 frames per second: how many pixels must be shaded per second, and how much time per pixel does a GPU have if it shades 10 billion pixels per second at full speed?

Possible answer: 3840 × 2160 × 120 ≈ 995 million, about 1 billion pixels per second. That's roughly a tenth of the GPU's peak shading rate, so on average each pixel can afford only about ten times the cost of one simple shading pass. Overdraw (shading pixels later hidden), several passes, shadows and post-processing quickly use that up, which is why real-time rendering is about budgets (lesson 6.2).

## Summary

- Raster images are pixel grids; vector and 3-D scenes are mathematical descriptions rasterised to pixels.
- Rasterisation projects geometry onto the screen and is fast; ray tracing follows rays from the camera and handles light naturally; modern engines combine both.
- The pipeline runs from scene, through geometry processing, rasterisation and shading, to post-processing and display.

## Key terms

- **Rendering:** Producing an image from a scene description.
- **Raster image:** An image made of pixels.
- **Rasterisation:** Converting geometric primitives into pixels.
- **Ray tracing:** Rendering by following rays through the scene.
- **Anti-aliasing:** Smoothing jagged edges by accounting for partial pixel coverage.
- **Frame rate:** Images rendered per second.
