---
title: Video, motion and tracking
module: 4
position: 3
minutes: 40
objectives:
  - Compute optical flow
  - Track objects across frames
  - Count and measure motion
skills: [vision-systems-deployment]
sources:
  - title: "OpenCV: Optical flow"
    url: https://docs.opencv.org/4.x/d4/dee/tutorial_optical_flow.html
  - title: "Bewley et al. (2016): Simple online and realtime tracking (SORT)"
    url: https://arxiv.org/abs/1602.00763
  - title: "Zhang et al. (2022): ByteTrack"
    url: https://arxiv.org/abs/2110.06864
---

## Why this matters

Video adds time: how many people entered the shop, how fast cars drive past, whether a worker entered a danger zone, how a cell divides, where the ball went. Running a detector on each frame gives boxes, but not *identity*; **tracking** links detections over time so you can count, measure speed and analyse behaviour. **Optical flow** measures motion directly, even without detecting objects.

## Optical flow

Optical flow estimates, for each pixel (dense) or for selected points (sparse), how it moved between two frames, assuming brightness stays constant. **Lucas–Kanade** tracks sparse points; **Farnebäck** computes dense flow; learned methods (RAFT) are more accurate but heavier.

```python
import numpy as np, cv2

rng = np.random.default_rng(0)
texture = cv2.GaussianBlur((rng.random((240, 320)) * 255).astype(np.uint8), (0, 0), 2)
f1 = texture.copy()
f2 = texture.copy()
f2[60:140, 80:180] = texture[57:137, 74:174]               # a patch moves 6 px right and 3 px down
flow = cv2.calcOpticalFlowFarneback(f1, f2, None, pyr_scale=0.5, levels=3, winsize=15,
                                    iterations=3, poly_n=5, poly_sigma=1.2, flags=0)
inside = flow[75:125, 95:165].reshape(-1, 2)
outside = flow[180:230, 10:300].reshape(-1, 2)
print("median flow inside moving patch (dx, dy):", np.median(inside, axis=0).round(2))
print("median flow in static background (dx, dy):", np.median(outside, axis=0).round(2))
mag = np.linalg.norm(flow, axis=2)
print(f"pixels moving more than 2 px: {(mag > 2).mean():.1%} of the frame (patch is {80 * 100 / (240 * 320):.1%})")
```

```text
median flow inside moving patch (dx, dy): [5.98 2.99]
median flow in static background (dx, dy): [0. 0.]
pixels moving more than 2 px: 11.7% of the frame (patch is 10.4%)
```

Flow recovers the patch motion (about 6 right, 3 down) and near-zero motion elsewhere. Uses: motion detection, video stabilisation, action recognition, estimating speed of a conveyor or a river surface.

## Tracking by detection

The dominant approach: detect objects in each frame, then **associate** detections with existing tracks.

1. **Predict** where each track will be (a Kalman filter with constant velocity, as in SORT).
2. **Match** predictions to new detections by IoU (or appearance embeddings, as in DeepSORT), solving the assignment with the Hungarian algorithm.
3. **Update** matched tracks; start new tracks for unmatched detections; delete tracks not seen for N frames.

ByteTrack improves this by also matching low-confidence detections to existing tracks, which helps with occlusion.

```python
import numpy as np
from scipy.optimize import linear_sum_assignment

def iou(a, b):
    x1, y1, x2, y2 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)

# simulated detections: three people walking left to right past a counting line at x = 300
rng = np.random.default_rng(3)
people = [(-40, 100, 9), (-150, 200, 7), (-300, 300, 11)]          # start x, y, speed (px per frame)
frames = []
for t in range(60):
    dets = []
    for x0, y, v in people:
        x = x0 + v * t
        if -40 < x < 640 and rng.random() > 0.1:                    # 10% missed detections
            dets.append([x, y, x + 40, y + 90] + rng.normal(0, 2, 4))
    frames.append(dets)

tracks, next_id, counted = {}, 1, set()
for t, dets in enumerate(frames):
    ids = list(tracks)
    preds = [tracks[i]["box"] + np.r_[tracks[i]["v"], 0, tracks[i]["v"], 0] * (t - tracks[i]["seen"]) for i in ids]
    cost = np.array([[1 - iou(p, d) for d in dets] for p in preds]) if preds and dets else np.zeros((0, 0))
    matched_d = set()
    if cost.size:
        for r, c in zip(*linear_sum_assignment(cost)):
            if cost[r, c] < 0.7:
                tr = tracks[ids[r]]; old_cx = (tr["box"][0] + tr["box"][2]) / 2
                new = np.array(dets[c]); cx = (new[0] + new[2]) / 2
                tr["v"] = (cx - old_cx) / (t - tr["seen"]); tr["box"], tr["seen"] = new, t
                if old_cx < 300 <= cx: counted.add(ids[r])
                matched_d.add(c)
    for c, d in enumerate(dets):
        if c not in matched_d:
            tracks[next_id] = {"box": np.array(d), "v": 0.0, "seen": t}; next_id += 1
    tracks = {i: tr for i, tr in tracks.items() if t - tr["seen"] <= 5}
print(f"track IDs created: {next_id - 1}; people crossing the line counted: {len(counted)}")
```

```text
track IDs created: 4; people crossing the line counted: 2
```

Only two of the three people actually cross the line in these 60 frames (the slowest one ends at x ≈ 283), so a count of 2 is right. But the tracker created 4 IDs for 3 people: the fastest person was missed in the frame right after their track started, when its velocity was still 0, so the prediction stayed put, the IoU with the next detection was too low, and a new track began. Once a track has a velocity, the constant-velocity prediction bridges missed detections. Fixes: a Kalman filter that adapts quickly, a gentler match threshold for young tracks, or ByteTrack-style second-chance matching. This kind of fragmentation would double-count a person if the break happened at the line. In real footage, occlusions, crowds and similar-looking people cause **ID switches**; appearance features and careful thresholds help. Evaluate trackers with metrics such as MOTA, IDF1 and HOTA on annotated videos.

## Practical concerns

- **Frame rate versus compute**: detecting every second frame and tracking in between is a common trade-off.
- **Camera placement**: an overhead view for counting avoids occlusion.
- **Privacy**: tracking people raises legal issues (lesson 6.2); count without storing identities or faces where possible.

## Common mistakes

- **Counting detections** instead of tracks (the same person counted every frame).
- **Ignoring missed detections**, so tracks break and IDs multiply.
- **Thresholds tuned on one camera** used on others.
- **Assuming constant brightness** for optical flow under flickering lights.
- **No ground-truth video** to measure counting accuracy.

## Try it

A shop wants to count customers entering through a door using a camera above it. Describe the system.

Possible answer: mount the camera overhead looking down at the doorway (minimises occlusion and avoids capturing faces); detect people (or heads) per frame with a small detector; track with a SORT/ByteTrack-style tracker; count tracks that cross a virtual line in the inward direction (and outward for occupancy); handle groups by testing in busy periods; validate against a manual count for a few days; store only counts, not images; post a notice about the camera as required.

## Summary

- Optical flow estimates per-pixel or per-point motion (Lucas–Kanade, Farnebäck, RAFT) for motion detection, stabilisation and speed.
- Tracking by detection predicts track positions, associates detections (IoU or appearance, Hungarian algorithm) and manages track lifecycles; ByteTrack and DeepSORT improve robustness.
- Count tracks, not detections; evaluate with annotated video and design for privacy.

## Key terms

- **Optical flow:** Apparent motion of pixels between frames.
- **Tracking by detection:** Linking per-frame detections into tracks.
- **Kalman filter:** A predictor-corrector for estimating motion.
- **Hungarian algorithm:** An optimal assignment method.
- **ID switch:** A tracker swapping identities between objects.
- **MOTA / IDF1 / HOTA:** Multi-object tracking metrics.
