---
title: Physically based rendering
module: 3
position: 3
minutes: 40
objectives:
  - Explain energy conservation and microfacets
  - Use metallic-roughness materials
  - Apply tone mapping
skills: [rendering-fundamentals]
sources:
  - title: "Brent Burley (2012): Physically based shading at Disney"
    url: https://media.disneyanimation.com/uploads/production/publication_asset/48/asset/s2012_pbs_disney_brdf_notes_v3.pdf
  - title: "Pharr, Jakob and Humphreys: Physically Based Rendering (4th ed.)"
    url: https://pbr-book.org/
  - title: "Khronos: glTF 2.0 metallic-roughness material model"
    url: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#materials
---

## Why this matters

Older shading models were tuned by eye per scene, and materials looked wrong when lighting changed. **Physically based rendering (PBR)**, adopted across film and games in the 2010s (Disney's principled BRDF, Unreal Engine 4, and now glTF, Unity, Godot and Blender), models how real surfaces reflect light. Materials authored once look plausible in any lighting, artists share a common language (base colour, metallic, roughness), and assets move between tools.

## Principles

- **Energy conservation**: a surface can't reflect more light than it receives; diffuse and specular share the budget.
- **Microfacet theory**: rough surfaces are made of tiny mirror facets; **roughness** controls how spread out their orientations are, and so how blurry and wide highlights are.
- **Fresnel effect**: all surfaces become more reflective at grazing angles (look across a lake). Dielectrics (plastic, wood, skin) reflect about 4% head-on; metals reflect 50–100% with a tinted colour.
- **Metals have no diffuse**: their colour comes from specular reflection.

## The Cook–Torrance specular BRDF

`f_spec = D · G · F / (4 (N·L)(N·V))` with:

- **D**: normal distribution function (GGX/Trowbridge–Reitz) from roughness.
- **G**: geometry/shadowing–masking term (Smith).
- **F**: Fresnel, approximated by Schlick: `F = F0 + (1 − F0)(1 − cos θ)^5`.

Plus a Lambertian diffuse `albedo / π` for dielectrics, scaled by (1 − F).

```python
import numpy as np

def schlick(F0, cos_t): return F0 + (1 - F0) * (1 - cos_t) ** 5
print("Fresnel reflectance by viewing angle (angle from the normal):")
for deg in (0, 45, 70, 85, 89):
    c = np.cos(np.radians(deg))
    print(f"  {deg:2} deg: plastic {schlick(0.04, c):5.1%}   gold (green channel) {schlick(0.88, c):5.1%}")

# energy check by Monte Carlo: the fraction of light a Lambertian surface reflects equals its albedo
rng = np.random.default_rng(0)
n = 400_000
cos_t = rng.random(n)                                        # uniform hemisphere: pdf = 1 / (2 pi), cos(theta) uniform
albedo = 0.8
reflected = np.mean((albedo / np.pi) * cos_t * 2 * np.pi)    # integral of BRDF * cos over the hemisphere
print(f"\nLambert BRDF albedo/pi reflects {reflected:.3f} of incoming light (albedo {albedo}): energy conserved")
print(f"a naive BRDF of 'albedo' without the 1/pi would reflect {reflected * np.pi:.2f}x the incoming light")

def ggx_D(n_dot_h, rough):
    a2 = rough ** 4                                          # common remapping: alpha = roughness^2
    return a2 / (np.pi * ((n_dot_h ** 2) * (a2 - 1) + 1) ** 2)
print("\nGGX highlight: peak value and angle where it falls to 10% of peak")
for rough in (0.1, 0.3, 0.6):
    angles = np.radians(np.linspace(0, 89, 2000)); d = ggx_D(np.cos(angles), rough)
    width = np.degrees(angles[np.argmax(d < 0.1 * d[0])])
    print(f"  roughness {rough}: peak {d[0]:9.1f}, 10% width about {width:4.1f} deg")
```

```text
Fresnel reflectance by viewing angle (angle from the normal):
   0 deg: plastic  4.0%   gold (green channel) 88.0%
  45 deg: plastic  4.2%   gold (green channel) 88.0%
  70 deg: plastic 15.8%   gold (green channel) 89.5%
  85 deg: plastic 64.8%   gold (green channel) 95.6%
  89 deg: plastic 91.9%   gold (green channel) 99.0%

Lambert BRDF albedo/pi reflects 0.800 of incoming light (albedo 0.8): energy conserved
a naive BRDF of 'albedo' without the 1/pi would reflect 2.51x the incoming light

GGX highlight: peak value and angle where it falls to 10% of peak
  roughness 0.1: peak    3183.1, 10% width about  0.8 deg
  roughness 0.3: peak      39.3, 10% width about  7.7 deg
  roughness 0.6: peak       2.5, 10% width about 34.6 deg
```

Plastic reflects 4% straight on but most of the light at grazing angles; metals start high. The Monte Carlo check shows why the Lambertian BRDF has the 1/π factor: without it, a surface would reflect more light than it receives. Rougher surfaces have lower, much wider highlights, keeping the total reflected energy similar.

## Metallic–roughness materials

The standard material (glTF, Unreal, Unity, Blender's Principled BSDF) uses:

- **Base colour** (sRGB): albedo for dielectrics, reflectance colour (F0) for metals.
- **Metallic** (0 or 1, blended only at transitions such as rust).
- **Roughness** (0 smooth mirror to 1 fully rough).
- Optional: normal, ambient occlusion, emissive, clear coat, transmission, sheen.

Realistic values come from measured data: snow albedo about 0.8, charcoal about 0.04; no natural dielectric albedo is pure white or pure black.

## Image-based lighting and tone mapping

PBR scenes are often lit by **environment maps** (HDR images of the surroundings), prefiltered by roughness for specular and convolved for diffuse. The rendered HDR result is then **tone mapped** (exposure, then a filmic curve such as ACES or AgX) before sRGB encoding, so bright skies and dark interiors both remain readable.

## Common mistakes

- **Unrealistic albedos** (pure black or white).
- **Metallic values between 0 and 1** over whole objects.
- **Missing the 1/π** or double-counting lighting.
- **No tone mapping**, clipping highlights to white.
- **Mixing PBR and legacy assets** without conversion.

## Try it

An artist makes a gold ring with base colour (1.0, 0.86, 0.57), metallic 1, roughness 0.2, and a wooden table with base colour (0.5, 0.33, 0.2), metallic 0, roughness 0.7. Describe how each looks under a single light and why.

Possible answer: the ring has no diffuse; its colour comes from tinted specular reflections (F0 = base colour), with a tight, bright highlight and visible environment reflections because roughness is low. The table is mostly diffuse brown (albedo/π), with a faint, broad, uncoloured specular sheen of about 4% reflectance that grows at grazing angles (Fresnel) because roughness is high.

## Summary

- PBR follows energy conservation, microfacet theory and Fresnel, with Cook–Torrance (GGX, Smith, Schlick) specular and Lambert diffuse.
- Metallic–roughness materials (base colour, metallic, roughness, plus maps) are the cross-tool standard; use measured, plausible values.
- Light with HDR environment maps and tone map to the display.

## Key terms

- **BRDF:** Bidirectional reflectance distribution function.
- **Microfacet model:** Treating surfaces as many tiny mirrors.
- **Fresnel effect:** Increasing reflectance at grazing angles.
- **Roughness:** Spread of microfacet orientations.
- **Metallic workflow:** Materials defined by base colour, metallic and roughness.
- **Image-based lighting:** Lighting from environment images.
