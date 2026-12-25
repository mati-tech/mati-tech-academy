---
title: Colour spaces and histograms
module: 1
position: 2
minutes: 30
objectives:
  - Convert between RGB, HSV and greyscale
  - Use histograms to analyse and adjust images
  - Segment by colour
skills: [image-processing]
sources:
  - title: "OpenCV: Changing colour spaces"
    url: https://docs.opencv.org/4.x/df/d9d/tutorial_py_colorspaces.html
  - title: "OpenCV: Histogram equalisation"
    url: https://docs.opencv.org/4.x/d5/daf/tutorial_py_histogram_equalization.html
  - title: "ITU-R BT.601 (luma coefficients)"
    url: https://www.itu.int/rec/R-REC-BT.601
---

## Why this matters

"Find the red apples" sounds easy until the lighting changes: in RGB, a shadowed red apple and a brightly lit one have very different numbers. Choosing the right **colour space** makes some tasks much simpler, and **histograms** tell you at a glance whether an image is too dark, washed out or low in contrast. These simple tools still solve many real problems (sorting fruit, reading traffic lights in a lab, checking print colours) without any machine learning.

## Colour spaces

| Space | Channels | Good for |
|---|---|---|
| **RGB/BGR** | Red, green, blue | Display, input to most models |
| **Greyscale** | Luma ≈ 0.299 R + 0.587 G + 0.114 B (BT.601) | Shape, edges, faster processing |
| **HSV** | Hue (colour, angle), saturation (purity), value (brightness) | Colour segmentation robust to brightness |
| **Lab** | Lightness, a (green–red), b (blue–yellow) | Perceptual colour differences, colour correction |
| **YCrCb** | Luma and two chroma channels | Compression (JPEG), skin-tone detection |

In OpenCV's 8-bit HSV, hue runs 0–179 (degrees divided by 2), saturation and value 0–255. Red wraps around: it's near 0 and near 179.

## Histograms and contrast

A histogram counts how many pixels have each value. A dark image's histogram crowds the left; a low-contrast one is narrow. **Histogram equalisation** spreads values out; **CLAHE** (contrast-limited adaptive equalisation) does it locally, avoiding over-amplified noise.

```python
import numpy as np, cv2
from skimage import data

grey = data.camera()
dark = (grey * 0.35).astype(np.uint8)                       # simulate an under-exposed photo
def describe(name, im):
    hist = np.bincount(im.ravel(), minlength=256)
    lo, hi = np.percentile(im, [1, 99])
    print(f"{name:12} mean {im.mean():6.1f}  1st-99th percentile {lo:5.0f}-{hi:5.0f}  "
          f"pixels below 50: {hist[:50].sum() / im.size:5.1%}")
describe("original", grey)
describe("dark", dark)
describe("equalised", cv2.equalizeHist(dark))
describe("CLAHE", cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(dark))
```

```text
original     mean  129.1  1st-99th percentile     4-  230  pixels below 50: 28.2%
dark         mean   44.7  1st-99th percentile     1-   80  pixels below 50: 42.2%
equalised    mean  130.6  1st-99th percentile     6-  253  pixels below 50: 19.0%
CLAHE        mean   64.5  1st-99th percentile     4-  142  pixels below 50: 31.6%
```

Equalisation stretches the dark image across the whole range; CLAHE gives a more moderate result, often better for detail and noise.

## Segmenting by colour

Find the strongly red pixels in the astronaut photo using HSV, where "red" is a hue range regardless of brightness:

```python
import numpy as np, cv2
from skimage import data

rgb = data.astronaut()
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
red = ((h <= 8) | (h >= 172)) & (s >= 120) & (v >= 70)      # hue wraps around 0
print(f"red pixels: {red.sum()} ({red.mean():.1%} of the image)")
ys, xs = np.nonzero(red)
print("bounding box of red pixels: rows", ys.min(), "-", ys.max(), " cols", xs.min(), "-", xs.max())

# the same rule in RGB is fragile: darken the image and compare
darker = (rgb * 0.5).astype(np.uint8)
hsv2 = cv2.cvtColor(darker, cv2.COLOR_RGB2HSV)
red_hsv_dark = (((hsv2[..., 0] <= 8) | (hsv2[..., 0] >= 172)) & (hsv2[..., 1] >= 120) & (hsv2[..., 2] >= 35)).sum()
r, g, b = [rgb[..., i].astype(int) for i in range(3)]
rd, gd, bd = [darker[..., i].astype(int) for i in range(3)]
red_rgb = ((r > 150) & (g < 80) & (b < 80)).sum()
red_rgb_dark = ((rd > 150) & (gd < 80) & (bd < 80)).sum()
print(f"RGB rule: {red_rgb} pixels in original, {red_rgb_dark} when darkened")
print(f"HSV rule (value threshold halved): {red.sum()} -> {red_hsv_dark}")
```

```text
red pixels: 59198 (22.6% of the image)
bounding box of red pixels: rows 116 - 511  cols 0 - 365
RGB rule: 11210 pixels in original, 0 when darkened
HSV rule (value threshold halved): 59198 -> 58960
```

Notice the RGB rule already finds far fewer pixels (11,210 versus 59,198), and none at all once the image is darker. Hue and saturation barely change when an image gets darker, so the HSV rule finds the same pixels; a fixed RGB threshold loses them. Real systems still need calibration under their lighting and often combine colour with shape.

## Common mistakes

- **Forgetting hue wrap-around** for reds.
- **Using OpenCV's 0–179 hue** with ranges from a 0–360 tool.
- **Equalising colour channels independently**, which shifts colours (equalise the lightness channel instead).
- **Hard-coded thresholds** that fail under different lighting.
- **Ignoring white balance** and camera auto-exposure.

## Try it

You need to detect green "OK" LEDs on a control panel photographed under varying light. Which colour space and rules would you start with, and what else would you check?

Possible answer: convert to HSV; green hue around 35–85 in OpenCV units (70–170 degrees), high saturation, and high value (LEDs are bright); then filter blobs by size and position (morphology and connected components, lesson 2.2). Check with photos under all lighting conditions, fix camera exposure and white balance if possible, and handle reflections (bright, low-saturation spots).

## Summary

- Colour spaces suit different tasks: RGB for display and models, greyscale for shape, HSV for brightness-robust colour rules, Lab for perceptual differences.
- Histograms reveal exposure and contrast; equalisation and CLAHE improve contrast.
- Colour segmentation in HSV is simple and robust to brightness, but needs calibration and care with hue wrap-around.

## Key terms

- **Colour space:** A way to represent colours as numbers.
- **HSV:** Hue, saturation, value.
- **Histogram:** Counts of pixel values.
- **Histogram equalisation:** Spreading pixel values to increase contrast.
- **CLAHE:** Contrast-limited adaptive histogram equalisation.
