---
title: Thresholding, segmentation and morphology
module: 2
position: 2
minutes: 40
objectives:
  - Threshold images automatically
  - Clean masks with morphology
  - Find and measure connected objects
skills: [image-processing]
sources:
  - title: "OpenCV: Image thresholding"
    url: https://docs.opencv.org/4.x/d7/d4d/tutorial_py_thresholding.html
  - title: "OpenCV: Morphological transformations"
    url: https://docs.opencv.org/4.x/d9/d61/tutorial_py_morphological_ops.html
  - title: "Otsu (1979): A threshold selection method from gray-level histograms"
    url: https://ieeexplore.ieee.org/document/4310076
---

## Why this matters

Counting cells under a microscope, measuring grain sizes, checking that every bottle has a cap, reading the fill level of a tank: many practical vision tasks reduce to separating objects from background and measuring them. Thresholding, morphology and connected components do this in milliseconds, with no training data, and with results you can explain to an auditor. They are often the first thing to try, and the post-processing stage of learned segmentation models too.

## Thresholding

- **Global threshold**: pixels above `t` are foreground.
- **Otsu's method** chooses `t` automatically to best separate two peaks in the histogram (minimising within-class variance).
- **Adaptive threshold** uses a local mean or Gaussian-weighted mean, for uneven lighting (documents photographed with shadows).

## Morphology

Operations with a small **structuring element** on binary masks:

- **Erosion** shrinks foreground (removes small specks); **dilation** grows it (fills small holes).
- **Opening** = erosion then dilation: removes small noise, keeps object size.
- **Closing** = dilation then erosion: fills small holes and gaps.
- **Distance transform** + **watershed** separate touching objects.

## Counting and measuring coins

```python
import numpy as np, cv2
from skimage import data

img = data.coins()
blur = cv2.GaussianBlur(img, (5, 5), 0)
t, mask = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
print(f"Otsu threshold: {t:.0f}; foreground {np.count_nonzero(mask) / mask.size:.1%}")

def components(m, min_area=200):
    n, labels, stats, cents = cv2.connectedComponentsWithStats(m)
    keep = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= min_area]
    return n - 1, keep, stats

raw_n, raw_keep, _ = components(mask, min_area=1)
print(f"raw mask: {raw_n} connected components")

# global Otsu struggles with uneven lighting: try adaptive thresholding, then clean up
adapt = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 51, -5)
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
clean = cv2.morphologyEx(adapt, cv2.MORPH_OPEN, kernel, iterations=2)
clean = cv2.morphologyEx(clean, cv2.MORPH_CLOSE, kernel, iterations=3)
contours, _ = cv2.findContours(clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
filled = np.zeros_like(clean)
cv2.drawContours(filled, contours, -1, 255, thickness=-1)          # fill holes inside coins
n, keep, stats = components(filled, min_area=300)
print(f"adaptive + morphology + hole filling: {len(keep)} objects of at least 300 px (from {n} components)")
areas = sorted(int(stats[i, cv2.CC_STAT_AREA]) for i in keep)
print("areas (px):", areas)
diam = [2 * np.sqrt(a / np.pi) for a in areas]
print(f"equivalent diameters: {min(diam):.0f}-{max(diam):.0f} px, median {np.median(diam):.0f} px")
```

```text
Otsu threshold: 104; foreground 41.3%
raw mask: 34 connected components
adaptive + morphology + hole filling: 21 objects of at least 300 px (from 26 components)
areas (px): [512, 645, 759, 1018, 1024, 1049, 1085, 1094, 1137, 1154, 1251, 1262, 1297, 1400, 1484, 1488, 1884, 2256, 2630, 3179, 3605]
equivalent diameters: 26-68 px, median 40 px
```

The coins image is a classic test: lighting is uneven and some coins are dark, so a single global threshold doesn't separate them well. Adaptive thresholding, morphology and hole filling reduce 34 fragments to 21 objects, but the image contains 24 coins: the largest areas (over 2,500 px) are probably neighbouring coins merged together and the smallest (around 500 px) partial coins. That's typical of a first classical pipeline. The next steps would be watershed to split merged coins (below) and tuning on more examples; and when you measure a pipeline, always compare it with a hand count, not just with what looks plausible. Converting pixel areas to real sizes needs calibration (a reference object of known size or a calibrated camera, lesson 5.1).

## Separating touching objects

When objects touch, connected components merges them. A standard fix: compute the **distance transform** of the mask (each pixel's distance to background), take its local maxima as markers (one per object centre), and run **watershed** from the markers to split the regions along the "valleys" between them.

## Common mistakes

- **Global thresholds under uneven lighting.**
- **Too much erosion**, splitting or deleting objects.
- **Forgetting to filter components by area** (noise counted as objects).
- **Measuring in pixels** without calibration.
- **Inverted masks** (OpenCV expects white foreground on black).

## Try it

You're counting pills on a tray from an overhead camera. Some pills touch, the tray has a slight shadow on one side. Outline the pipeline.

Possible answer: fixed camera and diffuse lighting if possible; convert to greyscale or a colour channel with best contrast; Gaussian blur; adaptive threshold (or background subtraction with an image of the empty tray); opening to remove dust, closing to fill holes; distance transform + watershed to split touching pills; connected components filtered by area range; count, and flag objects with unusual area or shape (possible broken or overlapping pills) for review.

## Summary

- Thresholding separates foreground: global, Otsu (automatic) or adaptive (uneven lighting).
- Morphology (erosion, dilation, opening, closing) cleans masks; distance transform with watershed separates touching objects.
- Connected components and contours count and measure objects; filter by area and calibrate to real units.

## Key terms

- **Threshold:** A value separating foreground from background.
- **Otsu's method:** Automatic threshold selection from the histogram.
- **Structuring element:** The shape used in morphological operations.
- **Opening / closing:** Erosion then dilation / dilation then erosion.
- **Connected components:** Groups of touching foreground pixels.
- **Watershed:** A segmentation algorithm that splits regions along ridges.
