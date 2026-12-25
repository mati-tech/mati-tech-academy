---
title: Geometric transforms and homographies
module: 2
position: 3
minutes: 40
objectives:
  - Apply affine and perspective transforms
  - Estimate a homography robustly with RANSAC
  - Rectify and stitch images
skills: [image-processing]
sources:
  - title: "OpenCV: Geometric transformations of images"
    url: https://docs.opencv.org/4.x/da/d6e/tutorial_py_geometric_transformations.html
  - title: "OpenCV: Feature matching + homography to find objects"
    url: https://docs.opencv.org/4.x/d1/de0/tutorial_py_feature_homography.html
  - title: "Fischler and Bolles (1981): Random sample consensus"
    url: https://dl.acm.org/doi/10.1145/358669.358692
---

## Why this matters

Document scanner apps turn a skewed photo of a page into a flat, rectangular scan. Sports broadcasts draw offside lines on the pitch. Panoramas stitch several photos together. Robots map camera pixels to floor positions. All of these use **geometric transforms**, matrices that move pixels, and estimate them from matched points while ignoring bad matches. This is linear algebra (from the prerequisite course) put to visual work.

## A hierarchy of transforms

Using homogeneous coordinates `(x, y, 1)`, transforms are 3 × 3 matrices:

| Transform | Degrees of freedom | Preserves | Points needed |
|---|---|---|---|
| Translation | 2 | Everything but position | 1 |
| Euclidean (rigid) | 3 | Lengths, angles | 2 |
| Similarity | 4 | Angles, ratios of lengths | 2 |
| **Affine** | 6 | Parallel lines, ratios along lines | 3 |
| **Projective (homography)** | 8 | Straight lines only | 4 |

A **homography** maps any plane seen from one viewpoint to the same plane from another (a page, a floor, a building facade), or relates two photos taken from the same camera position while rotating (panoramas).

## Rectifying a document

Given the four corners of a page in a photo, map them to a rectangle:

```python
import numpy as np, cv2

# corners of a tilted A4 page in a photo (top-left, top-right, bottom-right, bottom-left), in pixels
src = np.float32([[412, 198], [1530, 305], [1618, 1840], [276, 1702]])
w, h = 840, 1188                                 # output size with A4 proportions (1 : 1.414)
dst = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
H = cv2.getPerspectiveTransform(src, dst)
np.set_printoptions(precision=4, suppress=True)
print("homography:\n", H / H[2, 2])

# map a point from the photo (e.g. a signature at pixel 1200, 1500) into page coordinates
p = np.array([1200, 1500, 1.0])
q = H @ p; q /= q[2]
print(f"photo (1200, 1500) -> page ({q[0]:.0f}, {q[1]:.0f}) = {q[0] / w * 210:.0f} mm, {q[1] / h * 297:.0f} mm from top-left")
# cv2.warpPerspective(photo, H, (w, h)) would produce the flat scan
```

```text
homography:
 [[   0.7654    0.0692 -329.0636]
 [  -0.092     0.9608 -152.359 ]
 [  -0.        0.0001    1.    ]]
photo (1200, 1500) -> page (581, 988) = 145 mm, 247 mm from top-left
```

Note the division by the third coordinate: that's what makes a homography projective, so that distant parts of the page shrink.

## Robust estimation with RANSAC

Feature matches (lesson 2.1) include wrong ones. **RANSAC** repeatedly picks a minimal random sample (4 matches for a homography), fits a model, counts **inliers** (matches that agree within a threshold), and keeps the model with the most inliers; then refits on all inliers.

```python
import numpy as np, cv2

rng = np.random.default_rng(1)
H_true = np.array([[0.9, 0.12, 40], [-0.08, 1.05, 25], [0.0002, 0.0001, 1.0]])
pts = rng.uniform(0, 1000, (200, 2)).astype(np.float32)
proj = cv2.perspectiveTransform(pts[None], H_true)[0]
proj += rng.normal(0, 1.0, proj.shape)                                  # 1 px measurement noise
bad = rng.choice(200, 60, replace=False)
proj[bad] = rng.uniform(0, 1000, (60, 2))                               # 30% wrong matches

H_ls, _ = cv2.findHomography(pts, proj, 0)                              # plain least squares, all points
H_rs, inl = cv2.findHomography(pts, proj, cv2.RANSAC, 3.0)

test = rng.uniform(0, 1000, (500, 2)).astype(np.float32)
truth = cv2.perspectiveTransform(test[None], H_true)[0]
for name, H in [("least squares", H_ls), ("RANSAC", H_rs)]:
    err = np.linalg.norm(cv2.perspectiveTransform(test[None], H)[0] - truth, axis=1)
    print(f"{name:14} mean error on new points {err.mean():7.2f} px, max {err.max():7.2f} px")
found = set(np.nonzero(inl.ravel() == 0)[0])
print(f"RANSAC inliers: {int(inl.sum())}; outliers flagged: {len(found)}, of which truly bad: {len(found & set(bad))} of 60")
```

```text
least squares  mean error on new points  240.56 px, max  684.70 px
RANSAC         mean error on new points    0.28 px, max    0.67 px
RANSAC inliers: 139; outliers flagged: 61, of which truly bad: 60 of 60
```

The wrong matches ruin the least-squares fit (errors of hundreds of pixels); RANSAC recovers the true transform to within a fraction of a pixel and flags all 60 bad matches (plus one good match whose noise pushed it past the 3 px threshold). Variants (PROSAC, MAGSAC++, `cv2.USAC_MAGSAC`) are faster and less sensitive to the threshold.

## Stitching

A panorama pipeline: detect and match features between overlapping images, estimate homographies with RANSAC, warp images onto a common canvas, then **blend** seams (feathering or multi-band blending) and compensate exposure. OpenCV's `Stitcher` class wraps this. Homographies are exact only for planar scenes or pure rotation; with camera translation and nearby objects you get parallax and ghosting.

## Common mistakes

- **Mixing up point order** (corners in a different order than the destination).
- **Forgetting to normalise** homogeneous coordinates.
- **Least squares with outliers** instead of RANSAC.
- **Expecting homographies to align 3-D scenes** with parallax.
- **Wrong (x, y) versus (row, column)** order when passing points.

## Try it

Why does a homography need at least four point correspondences?

Possible answer: a homography has 9 entries but is defined only up to scale, leaving 8 degrees of freedom; each point correspondence gives two equations (x and y), so four points give eight equations, the minimum to solve it (with no three of them collinear).

## Summary

- Transforms form a hierarchy from translation to affine to projective; homographies relate views of a plane or rotating cameras and need four points.
- Rectification maps known corners to a rectangle; points are mapped with homogeneous coordinates and division by the third coordinate.
- RANSAC estimates transforms robustly from noisy matches; stitching combines matching, RANSAC, warping and blending.

## Key terms

- **Homogeneous coordinates:** Adding a coordinate so transforms become matrix multiplications.
- **Affine transform:** A transform preserving parallel lines.
- **Homography:** A projective transform between planes (3 × 3, 8 DoF).
- **RANSAC:** Random sample consensus, robust model fitting.
- **Inlier / outlier:** Data agreeing / not agreeing with the model.
- **Parallax:** Apparent shift of objects at different depths when the camera moves.
