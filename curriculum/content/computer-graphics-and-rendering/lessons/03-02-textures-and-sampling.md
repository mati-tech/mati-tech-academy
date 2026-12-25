---
title: Textures and sampling
module: 3
position: 2
minutes: 35
objectives:
  - Map textures with UV coordinates
  - Filter textures with mipmaps
  - Reduce aliasing
skills: [rendering-fundamentals]
sources:
  - title: "Lance Williams (1983): Pyramidal parametrics (mipmapping)"
    url: https://dl.acm.org/doi/10.1145/964967.801126
  - title: "LearnOpenGL: Textures"
    url: https://learnopengl.com/Getting-started/Textures
  - title: "Khronos: Vulkan specification, texel filtering and sampler objects"
    url: https://registry.khronos.org/vulkan/specs/1.3/html/chap16.html
---

## Why this matters

Textures give surfaces their detail: wood grain, brick, skin pores, labels, terrain. They're images wrapped onto geometry via **UV coordinates**, and they also store non-colour data (normals, roughness, ambient occlusion). How textures are **sampled** decides whether distant floors shimmer and crawl with moiré patterns or look smooth: a classic sampling problem that mipmaps and filtering solve, at a cost in memory and bandwidth that dominates many real-time budgets.

## UV mapping

Each vertex stores texture coordinates (u, v) in [0, 1] (or beyond, with **wrap modes**: repeat, clamp, mirror). Artists **unwrap** meshes to lay their surface flat in UV space. During rasterisation, UVs are interpolated perspective-correctly per pixel, then the texture is sampled at that position.

## Sampling and filtering

- **Nearest**: take the closest texel: blocky when magnified, aliased when minified.
- **Bilinear**: blend the four nearest texels: smooth magnification.
- **Minification** (many texels per pixel) needs averaging over the pixel's footprint; sampling just one texel creates **aliasing** (shimmering, moiré).
- **Mipmaps**: precomputed half-resolution versions (1/2, 1/4, …, 1×1), +33% memory; the GPU picks the level matching the pixel footprint (from UV derivatives) and blends levels (**trilinear**).
- **Anisotropic filtering**: takes several samples along the footprint's long axis for surfaces at grazing angles (floors, roads).

```python
import numpy as np

tex = ((np.indices((256, 256)).sum(0) // 8) % 2).astype(float)        # checkerboard, 8-texel squares
mips = [tex]
while mips[-1].shape[0] > 1:                                            # build a mip chain by 2x2 averaging
    t = mips[-1]; mips.append(t.reshape(t.shape[0] // 2, 2, t.shape[1] // 2, 2).mean(axis=(1, 3)))
print("mip levels:", [m.shape[0] for m in mips], f"extra memory {sum(m.size for m in mips[1:]) / tex.size:.0%}")

def sample_nearest(level, u, v):
    m = mips[level]; n = m.shape[0]
    return m[(v * n).astype(int) % n, (u * n).astype(int) % n]

# a 32-pixel-wide view of the texture squeezed about 17x (each pixel covers ~17x17 texels)
px = (np.arange(32) + 0.5) / 32 * 2.1                                   # u from 0 to 2.1 (texture repeats about twice)
u, v = np.meshgrid(px, px)
truth = np.full(u.shape, 0.5)                                           # the true average over each footprint is grey
no_mip = sample_nearest(0, u, v)
with_mip = sample_nearest(4, u, v)                                      # level 4: 16x smaller, matches footprint
for name, img in [("point-sampled, no mipmaps", no_mip), ("mipmap level 4", with_mip)]:
    print(f"{name:27} mean {img.mean():.2f}  error vs true grey {np.abs(img - truth).mean():.2f}  "
          f"distinct values {len(np.unique(img.round(3)))}")
ramp = " .:-=+*#%@"
for name, img in [("no mipmaps", no_mip), ("mipmapped", with_mip)]:
    print(f"\n{name} (first 8 rows):")
    for row in img[:8]: print("".join(ramp[int(val * 9)] for val in row))
```

```text
mip levels: [256, 128, 64, 32, 16, 8, 4, 2, 1] extra memory 33%
point-sampled, no mipmaps   mean 0.51  error vs true grey 0.50  distinct values 2
mipmap level 4              mean 0.50  error vs true grey 0.00  distinct values 1

no mipmaps (first 8 rows):
          @@@@@@@@@@          @@
         @@@@@@@@@@          @@@
       @@@@@@@@@@          @@@@@
       @@@@@@@@@@          @@@@@
      @@@@@@@@@@          @@@@@@
     @@@@@@@@@@          @@@@@@@
    @@@@@@@@@@          @@@@@@@@
  @@@@@@@@@@          @@@@@@@@@@

mipmapped (first 8 rows):
================================
================================
================================
================================
================================
================================
================================
================================
```

Point sampling the full-resolution texture produces broad diagonal stripes of pure black and white, a moiré pattern that has nothing to do with the true appearance (with a ratio of exactly 16 it's even worse: every sample lands on a black square and the whole surface turns black) (a fine checkerboard seen from far away should look grey), and it would flicker as the camera moves. The matching mipmap level gives the correct grey. That's aliasing in a nutshell: sampling a signal too coarsely makes high frequencies masquerade as low ones.

## Texture types and compression

- **Albedo (base colour)**: sRGB. **Normal maps**: per-pixel normals in tangent space (linear data). **Roughness, metallic, ambient occlusion**: linear data, often packed into channels of one texture.
- **Compression**: GPU formats (BC1–BC7 on desktop, ASTC and ETC2 on mobile) cut memory 4–8× and are decoded in hardware; use them for nearly all textures.
- **Memory budgets**: a 4096² RGBA8 texture is 64 MB uncompressed (85 MB with mips); compressed with BC7, 16 MB (21 MB with mips).

## Common mistakes

- **No mipmaps** on minified textures.
- **Treating normal and roughness maps as sRGB.**
- **Mipmaps generated in sRGB space** (should average in linear).
- **Uncompressed textures** exhausting GPU memory.
- **UV seams** with visible discontinuities.

## Try it

A game targets 6 GB of GPU memory for textures. How many 4096 × 4096 BC7 textures with full mip chains fit, and how many uncompressed RGBA8 ones?

Possible answer: BC7 uses 1 byte per texel: 16 MB per texture, about 21.3 MB with mips, so about 280 textures. Uncompressed RGBA8 is 4 bytes per texel: 64 MB, about 85 MB with mips, so about 70. Compression quadruples what fits, which is why it's standard.

## Summary

- UV coordinates map textures onto meshes, with wrap modes and perspective-correct interpolation.
- Filtering (bilinear, mipmaps, trilinear, anisotropic) avoids blockiness and aliasing; mipmaps cost a third more memory.
- Separate colour (sRGB) from data textures (linear), and use GPU texture compression within memory budgets.

## Key terms

- **UV coordinates:** 2-D texture coordinates on a surface.
- **Texel:** A texture pixel.
- **Mipmap:** A pyramid of progressively downsampled textures.
- **Aliasing:** Artefacts from sampling below the signal's frequency.
- **Anisotropic filtering:** Sampling along stretched footprints.
- **Block compression (BC/ASTC):** GPU-decodable texture compression.
