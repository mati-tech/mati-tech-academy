---
title: Colour, light and gamma
module: 1
position: 2
minutes: 35
objectives:
  - Represent colour in RGB and other spaces
  - Explain sRGB and linear colour
  - Blend and composite correctly
skills: [rendering-fundamentals]
sources:
  - title: "John Novak: What every coder should know about gamma"
    url: https://blog.johnnovak.net/2016/09/21/what-every-coder-should-know-about-gamma/
  - title: "IEC 61966-2-1: sRGB colour space (summary on W3C)"
    url: https://www.w3.org/Graphics/Color/sRGB.html
  - title: "Porter and Duff (1984): Compositing digital images"
    url: https://dl.acm.org/doi/10.1145/964965.808606
---

## Why this matters

Light adds up physically: two lamps give twice the light of one. But the numbers stored in most images and sent to screens are not proportional to light; they're **gamma-encoded** so that 8 bits are spent where human eyes are most sensitive. Doing lighting, blending or resizing on encoded values gives results that are subtly (or badly) wrong: dark fringes on anti-aliased edges, muddy gradients, lighting that looks too harsh. Getting colour right is one of the cheapest quality improvements in graphics.

## Representing colour

- **RGB**: red, green, blue primaries, matching how displays emit light; each channel often stored as 8 bits (0–255), or as floating point for rendering (0.0–1.0 and beyond for HDR).
- **Colour spaces** define which red, green and blue and which white point: **sRGB** (web and most displays), **Display P3** (Apple and many modern screens), **Rec. 2020** (HDR video), **ACES** (film pipelines).
- **Alpha**: an opacity channel for compositing.
- **HSV/HSL** are convenient for picking colours; **CIELAB/OKLab** are perceptually uniform for colour differences and gradients.

## Linear light and sRGB encoding

sRGB encodes linear intensity *L* (0–1) roughly as `L^(1/2.2)` (precisely, a linear segment near black then a 2.4 power curve). So the sRGB value 128 (0.5) represents only about 21% of the light of 255. Rendering should happen in **linear** values: decode textures from sRGB to linear, compute lighting and blending linearly, then encode to sRGB for display.

```python
import numpy as np

def srgb_to_linear(c):
    c = np.asarray(c, dtype=float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def linear_to_srgb(l):
    l = np.asarray(l, dtype=float)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)

print(f"sRGB 0.5 (value 128) is {srgb_to_linear(0.5):.3f} of full light")
print(f"half the light (linear 0.5) is sRGB {linear_to_srgb(0.5):.3f} (value {linear_to_srgb(0.5) * 255:.0f})")

# averaging black and white pixels (as when shrinking an image or anti-aliasing an edge)
black, white = 0.0, 1.0
wrong = (black + white) / 2                                        # averaging encoded values
right = linear_to_srgb((srgb_to_linear(black) + srgb_to_linear(white)) / 2)
print(f"\nedge pixel half covered: naive average {wrong * 255:.0f}, correct {right * 255:.0f}")

# blending pure red and pure green 50/50
red, green = np.array([1, 0, 0]), np.array([0, 1, 0])
naive = (red + green) / 2
correct = linear_to_srgb((srgb_to_linear(red) + srgb_to_linear(green)) / 2)
print(f"red/green mix: naive {np.round(naive * 255)}, linear-correct {np.round(correct * 255)}")
lum = lambda rgb: (srgb_to_linear(rgb) * [0.2126, 0.7152, 0.0722]).sum()
print(f"relative luminance: naive mix {lum(naive):.3f}, correct mix {lum(correct):.3f}, "
      f"average of the two colours {(lum(red) + lum(green)) / 2:.3f}")
```

```text
sRGB 0.5 (value 128) is 0.214 of full light
half the light (linear 0.5) is sRGB 0.735 (value 188)

edge pixel half covered: naive average 128, correct 188
red/green mix: naive [128. 128.   0.], linear-correct [188. 188.   0.]
relative luminance: naive mix 0.199, correct mix 0.464, average of the two colours 0.464
```

The naive average produces values that are too dark: a half-covered edge pixel at 128 instead of about 188, and a red–green blend with too little light (its luminance doesn't match the average of the two colours, while the linear blend does). This is why gamma-unaware resizing darkens fine detail and anti-aliased text looks too thin or too bold.

## Compositing

**Alpha blending** (Porter–Duff "over"): `out = src × α + dst × (1 − α)`, computed in linear space. **Premultiplied alpha** stores colour already multiplied by alpha, which makes filtering and compositing correct and simpler; most engines and compositors use it.

## HDR and tone mapping

Real scenes span huge brightness ranges (sunlight is millions of times brighter than a dim room). Renderers compute in **high dynamic range** floating point, then **tone map** to the display's range (Reinhard, filmic, ACES curves), and finally encode to sRGB or an HDR format (lesson 3.3).

## Common mistakes

- **Lighting and blending in sRGB space.**
- **Treating colour textures and data textures alike**: normal maps and roughness are linear data, not sRGB.
- **Encoding twice** (applying gamma in the shader and again in the framebuffer).
- **Ignoring premultiplied alpha**, causing dark halos.
- **Clipping HDR values** without tone mapping.

## Try it

A UI designer complains that a 50% grey (128, 128, 128) on screen doesn't look like "half as bright" as white, and that a gradient from black to white in your app looks different from one in a photo editor. Explain.

Possible answer: 128 in sRGB is about 21% of white's light, but human brightness perception is non-linear, so sRGB 128 actually looks roughly mid-grey; "half the light" would be around sRGB 188 and looks lighter than middle. Gradients differ if one app interpolates in sRGB values and the other in linear light (or in a perceptual space like OKLab); decide which you want and interpolate consistently.

## Summary

- Colours are numbers in a colour space (sRGB, P3, Rec. 2020, ACES), with alpha for opacity; perceptual spaces help with gradients.
- sRGB values are gamma-encoded: decode to linear for lighting, blending and filtering, then encode for display.
- Composite with premultiplied alpha in linear space, render in HDR and tone map for display.

## Key terms

- **Colour space:** A definition of primaries and white point for colour values.
- **sRGB:** The standard colour space and transfer function for most displays.
- **Linear colour:** Values proportional to light intensity.
- **Gamma encoding:** A non-linear encoding of intensity.
- **Premultiplied alpha:** Colour stored multiplied by its opacity.
- **Tone mapping:** Compressing HDR values into a display's range.
