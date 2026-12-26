---
title: Perception with lidar and cameras
module: 4
position: 3
minutes: 40
objectives:
  - Process lidar scans
  - Detect obstacles
  - Describe camera-based perception
skills: [robot-estimation-navigation]
sources:
  - title: "ROS 2: sensor_msgs/LaserScan message"
    url: https://docs.ros.org/en/jazzy/p/sensor_msgs/msg/LaserScan.html
  - title: "Point Cloud Library (PCL) documentation"
    url: https://pointclouds.org/documentation/
  - title: "OpenCV: Camera calibration"
    url: https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html
---

## Why this matters

To avoid a pallet, follow a person, or dock at a charger, a robot must turn raw sensor data into meaningful things: free space, obstacles, objects, people. **Perception** does this. Lidar gives precise geometry; cameras give rich appearance; depth cameras give both at short range. Getting perception right (and knowing when it's uncertain) is what lets robots move safely among people.

## Lidar scans

A 2D lidar publishes `sensor_msgs/LaserScan`: `angle_min`, `angle_increment`, `range_min`, `range_max` and an array of `ranges` (one per beam, `inf` or `NaN` for no return). Typical processing:

1. **Filter** invalid readings (outside range limits, NaN, inf) and the robot's own body.
2. **Convert** to points: x = r cos(angle), y = r sin(angle), then transform to `base_link` or `map` (lesson 1.3).
3. **Segment** into clusters (consecutive points close together), each a candidate obstacle (a wall, a box, a pair of legs).
4. **Decide**: nearest obstacle in the driving direction, free gaps, features for localisation and mapping.

3D lidars produce point clouds (`sensor_msgs/PointCloud2`), processed with PCL or Open3D: ground removal, voxel downsampling, clustering, object detection.

## Finding obstacles in a scan

The example builds a simulated 360° scan of a robot in a room with a box and a person's legs, then filters, clusters and finds what's in front:

```python
import numpy as np
rng = np.random.default_rng(5)
angles = np.deg2rad(np.arange(-180, 180, 1.0)); ranges = np.full(angles.size, np.inf)
def hit_wall(a):                                                  # rectangular room: x in [-3, 5], y in [-2, 2]
    c, s = np.cos(a), np.sin(a); ds = []
    if c > 1e-9: ds.append(5 / c)
    if c < -1e-9: ds.append(-3 / c)
    if s > 1e-9: ds.append(2 / s)
    if s < -1e-9: ds.append(-2 / s)
    return min(ds)
for i, a in enumerate(angles): ranges[i] = hit_wall(a)
def circle(cx, cy, rad):                                          # put round objects in the room
    for i, a in enumerate(angles):
        d = np.array([np.cos(a), np.sin(a)]); b = d @ [cx, cy]; disc = b * b - (cx * cx + cy * cy - rad * rad)
        if disc >= 0 and b - np.sqrt(disc) > 0: ranges[i] = min(ranges[i], b - np.sqrt(disc))
circle(1.6, 0.3, 0.25)                                            # a box/bin ahead, slightly left
circle(2.5, -1.0, 0.06); circle(2.5, -1.25, 0.06)                 # two legs of a person
ranges = ranges + rng.normal(0, 0.01, ranges.size)
ranges[rng.random(ranges.size) < 0.03] = np.inf                   # dropped beams
valid = np.isfinite(ranges) & (ranges > 0.12) & (ranges < 12.0)
pts = np.c_[ranges * np.cos(angles), ranges * np.sin(angles)][valid]
clusters, current = [], [pts[0]]
for p, q in zip(pts[:-1], pts[1:]):
    if np.linalg.norm(q - p) < 0.15: current.append(q)
    else: clusters.append(np.array(current)); current = [q]
clusters.append(np.array(current))
print(f"{valid.sum()} valid beams of {ranges.size}; {len(clusters)} clusters")
for c in clusters:
    centre = c.mean(0); width = np.linalg.norm(c[0] - c[-1]); dist = np.linalg.norm(centre)
    if dist < 4 and width < 0.8 and len(c) >= 3:                  # small, nearby: an object rather than a wall segment
        print(f"  object at ({centre[0]:.2f}, {centre[1]:.2f}) m, width {width:.2f} m, {len(c)} points")
front = valid & (np.abs(angles) < np.deg2rad(20))
print(f"nearest obstacle within ±20 deg ahead: {ranges[front].min():.2f} m")
```

```text
346 valid beams of 360; 21 clusters
  object at (2.45, -0.99) m, width 0.10 m, 3 points
  object at (1.40, 0.26) m, width 0.46 m, 18 points
nearest obstacle within ±20 deg ahead: 1.37 m
```

The box ahead appears as a clear cluster about 1.4 m away, the nearest obstacle in the driving corridor. Only **one** of the person's legs passes the object filter: at about 2.7 m, a 6 cm leg is hit by just two or three beams at 1° resolution, so a single dropped beam pushes the other below the three-point minimum. Most of the 21 clusters are wall fragments split by dropped beams. This is typical: thin, distant objects are fragile in lidar data. Real systems add tracking over time (to tell moving people from static objects), and costmaps (lesson 5.2) turn these points into areas the planner avoids. Gaps from dropped beams are why one scan is never trusted alone: obstacles are accumulated over several scans and sensors.

## Cameras

- **Calibration**: intrinsic parameters (focal length, principal point, lens distortion) and extrinsic pose relative to `base_link`; OpenCV and ROS `camera_calibration` estimate them from checkerboard images.
- **Depth**: stereo cameras, structured light or time-of-flight (RGB-D, such as Intel RealSense or Orbbec) give depth images convertible to point clouds.
- **Detection and segmentation**: deep learning models (YOLO, segmentation networks) find people, pallets and signs; fiducial markers (AprilTag, ArUco) give precise poses for docking.
- **Visual odometry and SLAM** (ORB-SLAM, RTAB-Map) track motion from images.
- Cameras need light and computation, and struggle with glare, darkness and motion blur.

## Common mistakes

- **Not filtering invalid ranges** (inf, NaN, self-hits).
- **Ignoring the scan's frame and timestamp.**
- **Trusting one scan** with dropped beams.
- **Uncalibrated cameras** giving wrong distances.
- **2D lidar blind spots**: tables and overhangs above or below the scan plane.

## Try it

A robot with a 2D lidar mounted 20 cm above the floor keeps hitting table tops. Explain and propose fixes.

Possible answer: the lidar's scan plane passes under the table top and only sees the legs, so the space under the table looks free while the robot's upper body collides with the top. Fixes: add a depth camera or 3D lidar covering heights up to the robot's top, project 3D points into the costmap (voxel layer in Nav2), mark known tables in the map as keep-out zones, or mount sensors to cover the robot's full height.

## Summary

- Lidar scans are filtered, converted to points, transformed, clustered and analysed for obstacles and free space.
- 3D lidar and depth cameras give point clouds; cameras add appearance for detection, markers and visual odometry, after calibration.
- Perception must handle dropped readings, blind spots and uncertainty by combining scans and sensors over time.

## Key terms

- **LaserScan:** ROS message for 2D lidar data.
- **Point cloud:** A set of 3D points measured by a sensor.
- **Clustering:** Grouping nearby points into objects.
- **Camera intrinsics:** Parameters describing a camera's optics.
- **Fiducial marker:** A printed pattern whose pose can be measured precisely.
