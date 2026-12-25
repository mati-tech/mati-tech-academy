---
title: Cameras and calibration
module: 5
position: 1
minutes: 40
objectives:
  - Use the pinhole camera model
  - Calibrate a camera and remove distortion
  - Estimate depth from stereo
skills: [vision-systems-deployment]
sources:
  - title: "OpenCV: Camera calibration"
    url: https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html
  - title: "Zhang (2000): A flexible new technique for camera calibration"
    url: https://www.microsoft.com/en-us/research/publication/a-flexible-new-technique-for-camera-calibration/
  - title: "Hartley and Zisserman: Multiple View Geometry in Computer Vision"
    url: https://www.robots.ox.ac.uk/~vgg/hmvg/
---

## Why this matters

To turn pixels into millimetres, guide a robot arm to a part, measure a car's distance or overlay AR graphics that stay in place, you need to know how the camera maps the 3-D world onto the image. **Calibration** measures this mapping, including lens distortion. Without it, measurements are wrong near image edges, stereo depth is unreliable, and the same algorithm gives different answers on different cameras.

## The pinhole model

A 3-D point `(X, Y, Z)` in camera coordinates projects to pixel `(u, v)`:

`u = fx · X / Z + cx`, `v = fy · Y / Z + cy`

collected in the **intrinsic matrix** `K = [[fx, 0, cx], [0, fy, cy], [0, 0, 1]]` (focal lengths in pixels and principal point). **Extrinsics** `[R | t]` place the camera in the world. Real lenses add **distortion**: radial (barrel or pincushion, coefficients k1, k2, k3) and tangential (p1, p2).

Focal length in pixels relates to the lens: `fx = f_mm / pixel_size_mm`. For a 4 mm lens on a sensor with 2 µm pixels, `fx = 2000` px.

## Calibrating

Photograph a known pattern (a checkerboard or ChArUco board) from 10–20 varied angles and distances, detect its corners, then solve for K and distortion (Zhang's method). Here we simulate it: project a board through a known camera, add detection noise, and check that calibration recovers the camera:

```python
import numpy as np, cv2

K_true = np.array([[1400.0, 0, 960], [0, 1400.0, 540], [0, 0, 1]])
dist_true = np.array([-0.28, 0.09, 0.0, 0.0, 0.0])       # noticeable barrel distortion
board = np.zeros((9 * 6, 3), np.float32)
board[:, :2] = np.mgrid[0:9, 0:6].T.reshape(-1, 2) * 25.0  # 25 mm squares

rng = np.random.default_rng(0)
obj_pts, img_pts = [], []
for _ in range(15):
    rvec = rng.normal(0, 0.35, 3)
    tvec = np.array([rng.uniform(-80, 0), rng.uniform(-60, 0), rng.uniform(350, 700)])
    proj, _ = cv2.projectPoints(board, rvec, tvec, K_true, dist_true)
    obj_pts.append(board); img_pts.append((proj + rng.normal(0, 0.3, proj.shape)).astype(np.float32))

rms, K, dist, _, _ = cv2.calibrateCamera(obj_pts, img_pts, (1920, 1080), None, None)
np.set_printoptions(precision=3, suppress=True)
print(f"reprojection RMS error: {rms:.3f} px")
print("estimated fx, fy, cx, cy:", K[0, 0].round(1), K[1, 1].round(1), K[0, 2].round(1), K[1, 2].round(1))
print("estimated k1, k2:", dist.ravel()[:2], " true:", dist_true[:2])

corner = np.array([[[1900.0, 1060.0]]])                    # a pixel near the image corner
und = cv2.undistortPoints(corner, K, dist, P=K)
print(f"pixel (1900, 1060) undistorted to ({und[0, 0, 0]:.0f}, {und[0, 0, 1]:.0f}): "
      f"a shift of {np.linalg.norm(und - corner):.0f} px")
```

```text
reprojection RMS error: 0.413 px
estimated fx, fy, cx, cy: 1399.9 1400.3 960.1 537.3
estimated k1, k2: [-0.285  0.103]  true: [-0.28  0.09]
pixel (1900, 1060) undistorted to (2050, 1144): a shift of 172 px
```

A reprojection error well under 1 px indicates a good calibration (real calibrations typically reach 0.1–0.5 px). Distortion matters most at the edges: uncorrected, a point near the corner here is about 170 pixels away from where an ideal pinhole camera would put it.

## Stereo and depth

Two calibrated cameras a known **baseline** B apart see a point at slightly different horizontal positions; the difference is the **disparity** d. Depth `Z = f · B / d`. Depth error grows with the square of distance: `ΔZ ≈ Z² · Δd / (f · B)`.

```python
f, B = 1400.0, 0.12                                       # focal length (px), baseline (m)
for Z in (0.5, 1, 2, 5, 10, 20):
    d = f * B / Z
    err = Z ** 2 * 0.25 / (f * B)                          # quarter-pixel disparity error
    print(f"depth {Z:5.1f} m -> disparity {d:7.1f} px, depth uncertainty about ±{err * 1000:6.1f} mm")
```

```text
depth   0.5 m -> disparity   336.0 px, depth uncertainty about ±   0.4 mm
depth   1.0 m -> disparity   168.0 px, depth uncertainty about ±   1.5 mm
depth   2.0 m -> disparity    84.0 px, depth uncertainty about ±   6.0 mm
depth   5.0 m -> disparity    33.6 px, depth uncertainty about ±  37.2 mm
depth  10.0 m -> disparity    16.8 px, depth uncertainty about ± 148.8 mm
depth  20.0 m -> disparity     8.4 px, depth uncertainty about ± 595.2 mm
```

That's why stereo cameras with short baselines are good for close range (robot grasping, gesture sensing) and why cars use wider baselines, lidar or radar for long range. Alternatives: structured light and time-of-flight depth cameras, and monocular depth networks (Depth Anything, MiDaS), which give relative depth from a single image.

## Common mistakes

- **Calibrating with too few or too similar views** (all frontal, all centred).
- **Changing focus or zoom after calibration** (intrinsics change).
- **Ignoring distortion** for measurements near edges.
- **Pixel coordinates in the wrong resolution** (calibrated at 1920 × 1080, used at 1280 × 720 without scaling K).
- **Expecting stereo accuracy at long range** with a short baseline.

## Try it

A camera with fx = 1400 px views a conveyor 0.8 m away. How many millimetres does one pixel cover on the belt, and how would you measure 1 mm defects?

Possible answer: size per pixel ≈ Z / f = 800 mm / 1400 ≈ 0.57 mm. A 1 mm defect spans under 2 pixels, too small to detect reliably; you'd want at least 3–5 pixels across it, so use a longer focal length lens, a higher-resolution camera, move the camera closer, or image a narrower area (several cameras across the belt).

## Summary

- The pinhole model with intrinsics K and extrinsics [R|t] maps 3-D points to pixels; lenses add radial and tangential distortion.
- Calibrate with a known pattern from varied views; check reprojection error; undistort before measuring.
- Stereo depth is Z = fB/d with error growing as Z²; choose baseline, focal length and resolution for the working range.

## Key terms

- **Pinhole model:** The basic geometric camera model.
- **Intrinsic matrix (K):** Focal lengths and principal point.
- **Extrinsics:** Camera rotation and translation.
- **Lens distortion:** Deviation from the pinhole model (radial, tangential).
- **Reprojection error:** Distance between observed and projected points.
- **Disparity:** Horizontal shift of a point between stereo images.
