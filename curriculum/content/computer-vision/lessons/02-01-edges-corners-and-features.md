---
title: Edges, corners and features
module: 2
position: 1
minutes: 40
objectives:
  - Detect edges with gradients and Canny
  - Find corners and keypoints
  - Match features between images
skills: [image-processing]
sources:
  - title: "OpenCV: Canny edge detection"
    url: https://docs.opencv.org/4.x/da/d22/tutorial_py_canny.html
  - title: "OpenCV: Feature detection and description (ORB)"
    url: https://docs.opencv.org/4.x/d1/d89/tutorial_py_orb.html
  - title: "Rublee et al. (2011): ORB: an efficient alternative to SIFT or SURF"
    url: https://ieeexplore.ieee.org/document/6126544
---

## Why this matters

Edges outline objects; corners and other distinctive points let a computer recognise the same spot in two photos. Feature matching powers panorama stitching, visual odometry in drones and robots, augmented reality that pins virtual objects to a table, document scanners that find page corners, and 3-D reconstruction from photos. Even in the deep learning era, these classical tools remain fast, explainable and data-free.

## Gradients and edges

The **gradient** at a pixel is the direction and rate of fastest brightness change: compute Sobel derivatives `gx` and `gy`, then magnitude `sqrt(gx² + gy²)` and direction `atan2(gy, gx)`. **Canny** turns this into thin, connected edges: smooth with a Gaussian, compute gradients, thin edges with non-maximum suppression along the gradient direction, then **hysteresis**: pixels above the high threshold are edges, pixels between thresholds are edges only if connected to strong ones.

```python
import numpy as np, cv2
from skimage import data

img = data.coins()                                      # coins on a background
blur = cv2.GaussianBlur(img, (5, 5), 1.4)
gx = cv2.Sobel(blur, cv2.CV_64F, 1, 0); gy = cv2.Sobel(blur, cv2.CV_64F, 0, 1)
mag = np.hypot(gx, gy)
print(f"gradient magnitude: median {np.median(mag):.0f}, 99th percentile {np.percentile(mag, 99):.0f}")
for lo, hi in [(30, 90), (60, 180), (120, 250)]:
    edges = cv2.Canny(blur, lo, hi)
    print(f"Canny thresholds {lo:3}/{hi:3}: {np.count_nonzero(edges):6} edge pixels ({np.count_nonzero(edges) / edges.size:.1%})")
```

```text
gradient magnitude: median 13, 99th percentile 314
Canny thresholds  30/ 90:   9974 edge pixels (8.6%)
Canny thresholds  60/180:   5448 edge pixels (4.7%)
Canny thresholds 120/250:   4213 edge pixels (3.6%)
```

Lower thresholds keep more (including texture and noise); higher ones keep only strong outlines. A common heuristic sets thresholds relative to the median intensity or gradient; in production, tune on representative images.

## Corners and keypoints

Corners are points where the gradient changes in two directions, so they can be located precisely. The **Harris** and **Shi–Tomasi** detectors measure this from the local gradient structure. Modern **keypoint detectors** also give scale and orientation and a **descriptor** (a vector summarising the patch) so points can be matched:

| Method | Descriptor | Notes |
|---|---|---|
| SIFT | 128 floats | Robust, scale and rotation invariant; patent expired in 2020 and now in OpenCV main |
| ORB | 256-bit binary | Very fast, free, good for real-time; matched with Hamming distance |
| AKAZE | Binary | Good accuracy and speed |
| Learned (SuperPoint, DISK) + matchers (LightGlue) | Floats | Best robustness to big viewpoint and lighting changes; need a GPU for speed |

## Matching features

Match ORB features between an image and a rotated, scaled, brightened copy, using Lowe's ratio test (keep a match only if the best is clearly better than the second best):

```python
import numpy as np, cv2
from skimage import data

img1 = data.astronaut()[..., 0]
h, w = img1.shape
M = cv2.getRotationMatrix2D((w / 2, h / 2), 25, 0.8)              # rotate 25 degrees, scale 0.8
img2 = cv2.warpAffine(img1, M, (w, h))
img2 = cv2.convertScaleAbs(img2, alpha=1.2, beta=15)               # change brightness and contrast

orb = cv2.ORB_create(nfeatures=1000)
k1, d1 = orb.detectAndCompute(img1, None)
k2, d2 = orb.detectAndCompute(img2, None)
matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
pairs = matcher.knnMatch(d1, d2, k=2)
good = [m for m, n in pairs if m.distance < 0.75 * n.distance]
print(f"keypoints: {len(k1)} and {len(k2)}; raw matches: {len(pairs)}; after ratio test: {len(good)}")

# check matches against the known transform
src = np.float32([k1[m.queryIdx].pt for m in good])
dst = np.float32([k2[m.trainIdx].pt for m in good])
predicted = (M[:, :2] @ src.T).T + M[:, 2]
err = np.linalg.norm(predicted - dst, axis=1)
print(f"matches within 3 px of the true position: {(err < 3).sum()} of {len(good)} ({(err < 3).mean():.0%})")
```

```text
keypoints: 1000 and 1000; raw matches: 1000; after ratio test: 387
matches within 3 px of the true position: 364 of 387 (94%)
```

Even after the ratio test some matches are wrong; lesson 2.3 uses RANSAC to estimate a transform while ignoring them.

## Common mistakes

- **Skipping smoothing** before edge detection.
- **One threshold for all images** under varied lighting.
- **Using Euclidean distance for binary descriptors** (use Hamming).
- **Trusting raw matches** without the ratio test and geometric verification.
- **Features on textureless surfaces** (blank walls) where none exist.

## Try it

Why are corners easier to match than points along a straight edge?

Possible answer: along a straight edge, moving the patch along the edge doesn't change it (the aperture problem), so the position along the edge is ambiguous; at a corner, moving in any direction changes the patch, so its location is unique and can be matched precisely.

## Summary

- Gradients measure brightness change; Canny produces thin, connected edges with smoothing, non-maximum suppression and hysteresis thresholds.
- Corners and keypoints are locatable in two directions; detectors with descriptors (SIFT, ORB, AKAZE, learned ones) allow matching across images.
- Match with the right distance and the ratio test, then verify geometrically.

## Key terms

- **Gradient:** Direction and magnitude of brightness change.
- **Canny edge detector:** A multi-stage edge detector with hysteresis.
- **Keypoint:** A distinctive, repeatable image location.
- **Descriptor:** A vector describing the patch around a keypoint.
- **Ratio test:** Keeping matches whose best distance is much smaller than the second best.
- **Hamming distance:** The number of differing bits between binary strings.
