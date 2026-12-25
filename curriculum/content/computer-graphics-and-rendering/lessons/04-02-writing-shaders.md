---
title: Writing shaders
module: 4
position: 2
minutes: 40
objectives:
  - Write vertex and fragment shaders
  - Pass data with attributes, uniforms and varyings
  - Debug shaders
skills: [real-time-graphics]
sources:
  - title: "Khronos: OpenGL Shading Language (GLSL) specification"
    url: https://registry.khronos.org/OpenGL/specs/gl/
  - title: "The Book of Shaders (Patricio Gonzalez Vivo and Jen Lowe)"
    url: https://thebookofshaders.com/
  - title: "RenderDoc graphics debugger"
    url: https://renderdoc.org/
---

## Why this matters

Shaders are the programs that give every modern game and 3-D application its look: lighting, materials, water, skin, toon outlines, post-processing, UI effects. They run millions of times per frame on the GPU, in parallel, with strict limits: no direct communication between pixels, limited branching efficiency, and tight time budgets. Learning to write and debug them is the core practical skill of real-time graphics.

## Languages

GLSL (OpenGL, Vulkan via SPIR-V), HLSL (Direct3D, also compiled to SPIR-V for Vulkan), MSL (Metal), WGSL (WebGPU), and engine node graphs (Unreal Material Editor, Unity Shader Graph, Blender) that generate shader code. The concepts are the same.

## Data flow

- **Attributes**: per-vertex inputs (position, normal, UV).
- **Uniforms / constant buffers**: values constant for a draw (matrices, light positions, time, material parameters).
- **Varyings** (outputs of the vertex shader, interpolated inputs to the fragment shader): world position, normal, UV.
- **Textures and samplers**: bound resources sampled in the fragment shader.
- **Outputs**: fragment colour (and possibly several render targets).

A minimal pair in GLSL implementing lesson 3.1's Blinn–Phong (shown for reference; run it in WebGL, a desktop app, or an online editor like Shadertoy for the fragment part):

```text
// vertex shader
#version 330 core
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUV;
uniform mat4 uModel, uView, uProj;
uniform mat3 uNormalMatrix;                 // inverse transpose of the model matrix
out vec3 vWorldPos; out vec3 vNormal; out vec2 vUV;
void main() {
    vec4 world = uModel * vec4(aPos, 1.0);
    vWorldPos = world.xyz;
    vNormal = uNormalMatrix * aNormal;
    vUV = aUV;
    gl_Position = uProj * uView * world;
}

// fragment shader
#version 330 core
in vec3 vWorldPos; in vec3 vNormal; in vec2 vUV;
uniform sampler2D uAlbedo;                  // sRGB texture: the GPU converts to linear when sampling
uniform vec3 uLightPos, uLightColor, uCameraPos;
uniform float uShininess;
out vec4 fragColor;
void main() {
    vec3 N = normalize(vNormal);             // renormalise after interpolation
    vec3 L = normalize(uLightPos - vWorldPos);
    vec3 V = normalize(uCameraPos - vWorldPos);
    vec3 H = normalize(L + V);
    vec3 albedo = texture(uAlbedo, vUV).rgb;
    float ndl = max(dot(N, L), 0.0);
    float spec = ndl > 0.0 ? pow(max(dot(N, H), 0.0), uShininess) : 0.0;
    vec3 color = albedo * uLightColor * ndl + uLightColor * spec * 0.3 + albedo * 0.03;
    fragColor = vec4(color, 1.0);            // framebuffer set to sRGB encodes on write
}
```

## Thinking like a fragment shader

A fragment shader is a function from (pixel position, interpolated inputs, uniforms) to a colour, evaluated independently everywhere. We can emulate that model with NumPy (every pixel at once), writing a small procedural "shader" with a time uniform:

```python
import numpy as np

def fragment(uv, time):                         # uv: per-pixel coordinates in [0, 1]
    p = uv * 2 - 1                              # centre the coordinates
    r = np.sqrt(p[..., 0] ** 2 + (p[..., 1] * 0.5) ** 2)
    rings = 0.5 + 0.5 * np.cos(18 * r - 4 * time)                # animated concentric rings
    vignette = np.clip(1.2 - r, 0, 1)
    return np.clip(rings * vignette, 0, 1)      # a single grey channel for this demo

W, H = 60, 16
ys, xs = np.mgrid[0:H, 0:W]
uv = np.stack([(xs + 0.5) / W, (ys + 0.5) / H], -1)
ramp = " .:-=+*#%@"
for t in (0.0, 0.4):
    img = fragment(uv, t)
    print(f"time = {t}")
    for row in img: print("".join(ramp[int(v * 9.99)] for v in row))
```

```text
time = 0.0
 ....     .:-=++=-:.       ......       .:-=++=-:.     .... 
....     .:==+=-:.    .:-==++++++==-:.    .:-=+==:.     ....
...     .:==+=-:    .-=*##%%%%%%%%##*=-.    :-=+==:.     ...
...    .:==+=-.   .:=*#%%%#******#%%%#*=:.   .-=+==:.    ...
..    .:-=+=-:   .-+#%%#*=-:....:-=*#%%#+-.   :-=+=-:.    ..
..    .:====:.  .-+#%%#+-.        .-+#%%#+-.  .:====:.    ..
..    .-=+=-.   :=*%%#+:   .-==-.   :+#%%*=:   .-=+=-.    ..
..    :-=+=-.   :+#%%*-.  :=#@@#=:  .-*%%#+:   .-=+=-:    ..
..    :-=+=-.   :+#%%*-.  :=#@@#=:  .-*%%#+:   .-=+=-:    ..
..    .-=+=-.   :=*%%#+:   .-==-.   :+#%%*=:   .-=+=-.    ..
..    .:====:.  .-+#%%#+-.        .-+#%%#+-.  .:====:.    ..
..    .:-=+=-:   .-+#%%#*=-:....:-=*#%%#+-.   :-=+=-:.    ..
...    .:==+=-.   .:=*#%%%#******#%%%#*=:.   .-=+==:.    ...
...     .:==+=-:    .-=*##%%%%%%%%##*=-.    :-=+==:.     ...
....     .:==+=-:.    .:-==++++++==-:.    .:-=+==:.     ....
 ....     .:-=++=-:.       ......       .:-=++=-:.     .... 
time = 0.4
       .:--=--:.    ..:-=+********+=-:..    .:--=--:.       
      .:-==-:.    .:=+*##############*+=:.    .:-==-:.      
     .:-==-:.   .:=+*###*++==--==++*###*+=:.   .:-==-:.     
     .--=-:.   .-=*###+=-:.      .:-=+###*=-.   .:-=--.     
    .:-==-.   .-+*##*=:.    ....    .:=*##*+-.   .-==-:.    
    .--=-:.   :=*##*=:   .-=****=-.   :=*##*=:   .:-=--.    
   .:-==-:   .-+##*+:   :=#%@@@@%#=:   :+*##+-.   :-==-:.   
   .:-==-.   .-+##*=.  .=*@@@##@@@*=.  .=*##+-.   .-==-:.   
   .:-==-.   .-+##*=.  .=*@@@##@@@*=.  .=*##+-.   .-==-:.   
   .:-==-:   .-+##*+:   :=#%@@@@%#=:   :+*##+-.   :-==-:.   
    .--=-:.   :=*##*=:   .-=****=-.   :=*##*=:   .:-=--.    
    .:-==-.   .-+*##*=:.    ....    .:=*##*+-.   .-==-:.    
     .--=-:.   .-=*###+=-:.      .:-=+###*=-.   .:-=--.     
     .:-==-:.   .:=+*###*++==--==++*###*+=:.   .:-==-:.     
      .:-==-:.    .:=+*##############*+=:.    .:-==-:.      
       .:--=--:.    ..:-=+********+=-:..    .:--=--:.
```

Changing only the `time` uniform animates the rings outwards: every pixel recomputes its value independently, which is exactly why this kind of code maps so well to thousands of GPU threads. Sites like Shadertoy are full of such fragment-only programs.

## Debugging and performance

- **Visualise intermediate values**: output normals as colours (`N * 0.5 + 0.5`), UVs, depth, light terms.
- **Graphics debuggers**: RenderDoc, PIX, Xcode GPU tools, Nsight Graphics, browser WebGPU/WebGL inspectors: capture a frame, inspect draw calls, textures, shader inputs and outputs per pixel.
- **Performance**: avoid divergent branches in hot code, reduce texture fetches, move work from fragment to vertex shader where results interpolate well, use half precision on mobile, and watch register pressure (occupancy).
- **Precision and portability**: test on several GPU vendors; undefined behaviour (division by zero, NaNs, uninitialised variables) differs across drivers.

## Common mistakes

- **Not renormalising** interpolated vectors.
- **Gamma mistakes**: textures and framebuffers with wrong sRGB settings.
- **Mismatched layouts** between CPU buffers and shader inputs.
- **NaNs** from `normalize(vec3(0))` or `pow` of negatives.
- **Heavy loops** in fragment shaders.

## Try it

Your model renders completely black. List four checks with a graphics debugger or debug outputs.

Possible answer: (1) output the normal as colour: all black or wrong suggests missing or untransformed normals; (2) output N·L: if zero everywhere, the light position or direction is wrong (wrong space, or not uploaded); (3) output the sampled texture alone: black means the texture didn't bind or UVs are wrong; (4) in RenderDoc, inspect the uniform values and vertex inputs for the draw call (matrices all zero? light colour zero?) and check the depth test and blend state.

## Summary

- Shaders (GLSL, HLSL, MSL, WGSL or node graphs) receive attributes, uniforms, varyings and textures, and output positions or colours.
- Fragment shaders are independent per-pixel functions, ideal for massive parallelism and procedural effects.
- Debug by visualising intermediate values and capturing frames; optimise texture fetches, branches and precision.

## Key terms

- **Shader:** A program running on the GPU in the rendering pipeline.
- **Uniform:** A value constant across a draw call.
- **Varying:** A value interpolated from vertex to fragment shader.
- **GLSL / HLSL / WGSL:** Shading languages.
- **SPIR-V:** An intermediate representation for shaders.
- **RenderDoc:** A frame-capture graphics debugger.
