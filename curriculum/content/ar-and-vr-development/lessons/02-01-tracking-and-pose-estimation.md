---
title: Tracking and pose estimation
module: 2
position: 1
minutes: 45
objectives:
  - Compare inside-out and outside-in tracking
  - Estimate pose from a marker with PnP
  - Explain sensor fusion with IMUs
skills: [xr-tracking-rendering]
sources:
  - title: "OpenCV: Detection of ArUco markers"
    url: https://docs.opencv.org/4.x/d5/dae/tutorial_aruco_detection.html
  - title: "OpenCV: Perspective-n-Point (PnP) pose computation"
    url: https://docs.opencv.org/4.x/d5/d1f/calib3d_solvePnP.html
  - title: "Google: ARCore fundamental concepts"
    url: https://developers.google.com/ar/develop/fundamentals
---

## Why this matters

Tracking is the foundation of XR: if the system doesn't know exactly where your head and hands are, virtual objects drift, swim or jump, and the illusion collapses. Headsets and phones track with cameras and inertial sensors many hundreds of times per second. You'll rarely write a tracker yourself, but understanding how pose is estimated explains tracking failures (dark rooms, blank walls, fast motion) and lets you use markers and images for your own AR features.

## Kinds of tracking

- **Outside-in**: external cameras or base stations watch the headset (early PC VR, Lighthouse lasers, motion-capture studios). Very accurate in a prepared space.
- **Inside-out**: cameras on the headset or phone watch the world. No setup; used by nearly all current standalone headsets and phone AR.
- **Visual-inertial odometry (VIO)**: combines camera feature tracking with the **IMU** (gyroscope and accelerometer). The IMU gives fast, smooth motion at high rates but drifts; the camera corrects drift at lower rates. This is the core of ARKit, ARCore and headset tracking, extended with mapping (SLAM) in lesson 2.2.
- **Marker and image tracking**: known patterns (fiducial markers, posters, product packaging) give a precise pose relative to the pattern.
- **Hand and body tracking**: neural networks estimate joint positions from camera images.

## Pose from a marker

If you know where points are on an object (a square marker's four corners, 10 cm apart) and where they appear in the image, **Perspective-n-Point (PnP)** solves for the camera's pose relative to the object, given the camera's intrinsic parameters (focal length, principal point). The example renders an ArUco marker at a known pose into a synthetic camera image, adds noise, detects it with OpenCV and recovers the pose:

```python
import cv2, numpy as np
K = np.array([[600.0, 0, 320], [0, 600.0, 240], [0, 0, 1]]); dist = np.zeros(5)
size = 0.10                                                     # marker side length in metres
obj = np.array([[-1, 1, 0], [1, 1, 0], [1, -1, 0], [-1, -1, 0]], float) * size / 2
dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
detector = cv2.aruco.ArucoDetector(dictionary, cv2.aruco.DetectorParameters())
rng = np.random.default_rng(3)
def render_and_estimate(distance, tilt_deg, noise=4.0):
    facing, _ = cv2.Rodrigues(np.array([np.pi + np.radians(tilt_deg), 0.0, 0.0]))   # marker faces the camera, tilted
    turn, _ = cv2.Rodrigues(np.array([0.0, np.radians(20), 0.0]))
    rvec_true = cv2.Rodrigues(turn @ facing)[0].ravel(); tvec_true = np.array([0.03, -0.02, distance])
    corners_px, _ = cv2.projectPoints(obj, rvec_true, tvec_true, K, dist)
    marker = cv2.aruco.generateImageMarker(dictionary, 7, 600)
    src = np.array([[0, 0], [599, 0], [599, 599], [0, 599]], np.float32)
    H = cv2.getPerspectiveTransform(src, corners_px.reshape(4, 2).astype(np.float32))
    img = cv2.warpPerspective(marker, H, (640, 480), borderValue=255)
    img = np.clip(img + rng.normal(0, noise, img.shape), 0, 255).astype(np.uint8)
    found, ids, _ = detector.detectMarkers(img)
    if ids is None: return None
    ok, rvec, tvec = cv2.solvePnP(obj, found[0].reshape(4, 2), K, dist, flags=cv2.SOLVEPNP_IPPE_SQUARE)
    R1, _ = cv2.Rodrigues(rvec_true); R2, _ = cv2.Rodrigues(rvec)
    ang = np.degrees(np.arccos(np.clip((np.trace(R1.T @ R2) - 1) / 2, -1, 1)))
    return int(np.ravel(ids)[0]), np.linalg.norm(tvec.ravel() - tvec_true) * 1000, ang, np.ptp(corners_px[:, 0, 0])
for d in (0.3, 0.6, 1.2, 2.4):
    r = render_and_estimate(d, 30)
    if r is None: print(f"marker at {d} m: not detected"); continue
    mid, pos_err, ang_err, width = r
    print(f"marker id {mid} at {d:3.1f} m ({width:5.1f} px wide): position error {pos_err:5.1f} mm, rotation error {ang_err:4.2f} deg")
```

```text
marker id 7 at 0.3 m (219.7 px wide): position error   1.1 mm, rotation error 0.39 deg
marker id 7 at 0.6 m (110.4 px wide): position error   5.0 mm, rotation error 0.54 deg
marker id 7 at 1.2 m ( 55.4 px wide): position error  32.1 mm, rotation error 1.20 deg
marker id 7 at 2.4 m ( 27.7 px wide): position error  97.9 mm, rotation error 3.36 deg
```

Close up, the marker spans many pixels and the pose is accurate to about a millimetre. As it gets farther away it shrinks in the image, and the same pixel-level corner noise produces larger errors, mostly in depth (distance along the camera axis is the hardest to measure from a small object) and in rotation. At 2.4 m the 10 cm marker is still detected (only about 28 pixels wide) but its position is off by about 10 cm, far too much for content that should sit on it: use bigger markers, several markers, or natural features at that distance.

## Sensor fusion

A camera-only tracker at 30–60 Hz is too slow and jittery for head tracking; an IMU alone drifts within seconds. **Visual-inertial** systems use the IMU to predict motion between camera frames (and between display frames, for low latency) and camera observations to correct drift, typically with an extended Kalman filter or optimisation over recent frames. Runtimes also **predict** the pose at the moment the frame will be displayed, which is why APIs ask for a predicted display time.

Tracking quality drops with: low light, motion blur from fast movement, featureless or reflective surfaces (white walls, glass, mirrors), repetitive patterns, and moving crowds. Apps should handle reported "limited" tracking states gracefully (lesson 4.3).

## Common mistakes

- **Wrong camera intrinsics** (or ignoring lens distortion) in PnP.
- **Markers too small** for the viewing distance.
- **Ignoring tracking state** and showing content when tracking is lost.
- **Testing only in well-lit, textured offices.**
- **Fighting the runtime's prediction** with your own extra smoothing that adds latency.

## Try it

A factory wants to show AR instructions on a 2 m-wide machine viewed from 3 m away with a tablet. Would you use a single small marker, several markers, or image or model tracking? Why?

Possible answer: a single small marker would be too small at 3 m and would make content drift at the machine's far edge (rotation errors grow with distance from the marker); use several large markers at known positions on the machine (or a marker board), or model or image tracking of the machine itself (for example Vuforia Model Targets) combined with the device's VIO, so tracking continues when markers leave the view; calibrate marker positions relative to the machine's CAD model.

## Summary

- Inside-out visual-inertial tracking is standard: IMUs give fast prediction, cameras correct drift; outside-in tracking is precise in prepared spaces.
- PnP recovers a pose from known 3D points and their image positions, given camera intrinsics; accuracy falls as targets shrink in the image.
- Tracking fails in low light, fast motion and featureless scenes; apps must handle tracking states.

## Key terms

- **Inside-out tracking:** Tracking with sensors on the device looking outward.
- **VIO:** Visual-inertial odometry, combining camera and IMU data.
- **PnP:** Perspective-n-Point, estimating pose from 2D–3D correspondences.
- **Fiducial marker:** A printed pattern designed for detection and pose estimation.
- **Camera intrinsics:** Focal length, principal point and distortion of a camera.
