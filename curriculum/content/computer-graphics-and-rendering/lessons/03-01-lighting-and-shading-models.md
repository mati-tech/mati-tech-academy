---
title: Lighting and shading models
module: 3
position: 1
minutes: 35
objectives:
  - Apply diffuse and specular lighting
  - Compare flat, Gouraud and Phong shading
  - Handle multiple lights
skills: [rendering-fundamentals]
sources:
  - title: "Blinn (1977): Models of light reflection for computer synthesized pictures"
    url: https://dl.acm.org/doi/10.1145/965141.563893
  - title: "LearnOpenGL: Basic lighting"
    url: https://learnopengl.com/Lighting/Basic-Lighting
  - title: "Phong (1975): Illumination for computer generated pictures"
    url: https://dl.acm.org/doi/10.1145/360825.360839
---

## Why this matters

Geometry gives shape; lighting makes it readable. Without shading, a sphere is a flat disc. The way light falls off across a surface and the highlights it produces tell the eye about shape, material and position. Classic models (Lambert diffuse, Phong and Blinn–Phong specular) are still used in stylised and mobile rendering, and they introduce the vectors and ideas (normals, light and view directions, dot products) behind physically based shading (lesson 3.3).

## The ingredients

At a surface point: the unit **normal** N, the direction to the **light** L, the direction to the **viewer** V, and the **half vector** H = normalise(L + V).

- **Ambient**: a constant approximating indirect light (a crude stand-in for global illumination).
- **Diffuse (Lambert)**: `k_d · max(0, N·L)`: matte surfaces scatter light equally in all directions, so brightness depends only on the angle to the light.
- **Specular (Blinn–Phong)**: `k_s · max(0, N·H)^shininess`: a highlight that's tight for high shininess (glossy plastic) and broad for low values.
- **Attenuation** for point lights: intensity falls with distance squared.
- Sum over all lights; compute in linear colour (lesson 1.2).

```python
import numpy as np
W, H = 60, 26
ys, xs = np.mgrid[0:H, 0:W]
x = (xs + 0.5 - W / 2) / (W / 2) * 1.1; y = -(ys + 0.5 - H / 2) / (H / 2) * 1.1   # characters are ~2x taller than wide
r2 = x ** 2 + y ** 2
inside = r2 <= 1
z = np.sqrt(np.clip(1 - r2, 0, None))
N = np.stack([x, y, z], -1)                                   # unit sphere normal at each pixel
Ldir = np.array([-0.5, 0.6, 0.62]); Ldir /= np.linalg.norm(Ldir)
Vdir = np.array([0, 0, 1.0])
Hv = (Ldir + Vdir) / np.linalg.norm(Ldir + Vdir)
ndl = np.clip(N @ Ldir, 0, None); ndh = np.clip(N @ Hv, 0, None)

def show(img, label):
    ramp = " .:-=+*#%@"
    print(label)
    for row, mask in zip(img, inside):
        print("".join(ramp[min(9, int(v * 9.99))] if m else " " for v, m in zip(row, mask)))

ambient, kd, ks = 0.12, 0.75, 0.6
show(np.clip(ambient + kd * ndl, 0, 1), "diffuse only (Lambert)")
show(np.clip(ambient + kd * ndl + ks * ndh ** 60, 0, 1), "diffuse + Blinn-Phong specular (shininess 60)")
print(f"brightest diffuse value {ndl[inside].max():.2f}; fraction of the visible sphere in shadow (N.L <= 0): {(ndl[inside] == 0).mean():.0%}")
```

```text
diffuse only (Lambert)
                                                            
                        *********+++                        
                 ###############*****+++==-                 
              #%%%%%%%%%%%%#######*****+++===-              
           #%%%%%%%%%%%%%%%#######*****++++===--:           
         #%%%%%%%%%%%%%%%%%#######*****++++====--::         
       ##%%%%%%%%%%%%%%%%%%#######*****++++====---::.       
      ##%%%%%%%%%%%%%%%%%########*****+++++====---::..      
     ###%%%%%%%%%%%%%%%#########*****+++++====---:::...     
    *###%%%%%%%%%%%%##########******+++++====----:::....    
   **########%##############*******+++++====----:::......   
   **####################********+++++=====----:::.......   
   ****##############*********+++++++=====----:::........   
   +***********************+++++++======----::::.........   
   +++******************++++++++======-----::::..........   
   =++++++*******+++++++++++=======-----:::::............   
    ==++++++++++++++++++========------:::::.............    
     -=======+++============-------:::::...............     
      ---==============---------:::::.................      
       ::------------------:::::::...................       
         .::::::::::::::::::::.....................         
           ....:::::::...........................           
              ................................              
                 ..........................                 
                        ............                        
                                                            
diffuse + Blinn-Phong specular (shininess 60)
                                                            
                        *********+++                        
                 ###############*****+++==-                 
              #%%%%%%%%%%%%#######*****+++===-              
           #%%%%%%%%%%%%%%%#######*****++++===--:           
         #%%%%%%%%%%%%%%%%%%######*****++++====--::         
       ##%%%%%%%%%%@@@@@@%%%%#####*****++++====---::.       
      ##%%%%%%%%%@@@@@@@@@@%%####*****+++++====---::..      
     ###%%%%%%%%@@@@@@@@@@@@%###*****+++++====---:::...     
    *###%%%%%%%%@@@@@@@@@@@@%##*****+++++====----:::....    
   **#######%%%%%@@@@@@@@@%%##*****+++++====----:::......   
   **############%%%%%%%%###*****+++++=====----:::.......   
   ****##################*****+++++++=====----:::........   
   +************************++++++======----::::.........   
   +++******************++++++++======-----::::..........   
   =++++++*******+++++++++++=======-----:::::............   
    ==++++++++++++++++++========------:::::.............    
     -=======+++============-------:::::...............     
      ---==============---------:::::.................      
       ::------------------:::::::...................       
         .::::::::::::::::::::.....................         
           ....:::::::...........................           
              ................................              
                 ..........................                 
                        ............                        
                                                            
brightest diffuse value 1.00; fraction of the visible sphere in shadow (N.L <= 0): 19%
```

The diffuse sphere reads as a ball lit from the upper left; the specular term adds a small bright highlight that signals a glossy material. The unlit side stays at the ambient level, which looks flat: real indirect light would brighten it unevenly (lesson 5.2).

## Where lighting is computed

| Technique | Computed | Look |
|---|---|---|
| **Flat shading** | Once per triangle, face normal | Faceted |
| **Gouraud shading** | Per vertex, colour interpolated | Smooth, but highlights smeared or missed on large triangles |
| **Phong shading** (per-pixel) | Normal interpolated, lighting per pixel | Smooth, accurate highlights; standard today |

Normal maps (lesson 3.2) add per-pixel detail by perturbing normals without extra geometry.

## Many lights

Forward rendering loops over lights per pixel (cost = pixels × lights); deferred and clustered (tiled) techniques assign only nearby lights to each screen region (lesson 4.3). Shadows require knowing whether the light is blocked: shadow maps (lesson 4.3) or shadow rays (lesson 5.1).

## Common mistakes

- **Forgetting to normalise** interpolated normals and directions.
- **Negative N·L** not clamped, darkening the lit side.
- **Lighting in sRGB space.**
- **Transforming normals with the model matrix** under non-uniform scale (use the inverse transpose).
- **Specular on the back side** when N·L ≤ 0.

## Try it

A surface faces straight up (N = (0, 1, 0)); the sun is 30° above the horizon. With k_d = 0.8 and no ambient, what's the diffuse brightness? What at noon, with the sun directly overhead?

Possible answer: the angle between N and L is 60°, so N·L = cos 60° = 0.5, brightness 0.8 × 0.5 = 0.4. At noon N·L = 1, brightness 0.8, twice as bright: Lambert's cosine law is why low sun gives weaker light on the ground.

## Summary

- Classic shading combines ambient, Lambert diffuse (N·L) and Blinn–Phong specular ((N·H)^shininess), summed over lights in linear colour.
- Per-pixel (Phong) shading with interpolated, renormalised normals is standard; flat and Gouraud shading remain for stylised or cheap rendering.
- Many lights need forward, deferred or clustered techniques; shadows need extra visibility information.

## Key terms

- **Lambertian (diffuse) reflection:** Brightness proportional to cos(angle to light).
- **Specular reflection:** Mirror-like highlights.
- **Half vector:** The normalised sum of light and view directions.
- **Shininess:** Exponent controlling highlight size.
- **Gouraud / Phong shading:** Per-vertex / per-pixel lighting.
