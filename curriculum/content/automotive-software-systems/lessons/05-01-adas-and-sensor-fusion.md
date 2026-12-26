---
title: ADAS and sensor fusion
module: 5
position: 1
minutes: 45
objectives:
  - Describe ADAS sensors
  - Fuse sensor data
  - Explain SAE automation levels
skills: [automotive-software-development]
sources:
  - title: "SAE J3016: Taxonomy and definitions for terms related to driving automation systems"
    url: https://www.sae.org/standards/content/j3016_202104/
  - title: "Euro NCAP: Safety assist protocols (AEB, lane support)"
    url: https://www.euroncap.com/en/for-engineers/protocols/safety-assist/
  - title: "Bar-Shalom, Li and Kirubarajan: Estimation with Applications to Tracking and Navigation"
    url: https://doi.org/10.1002/0471221279
---

## Why this matters

Advanced driver assistance systems (ADAS) such as automatic emergency braking (AEB), adaptive cruise control, lane keeping and blind-spot warning prevent many crashes, and some are now mandatory for new cars in the EU and rated by Euro NCAP. They depend on sensors that each see the world imperfectly: cameras classify objects but estimate distance poorly; radar measures distance and speed well but struggles with lateral position and classification; lidar gives precise 3D shape at a cost; ultrasonic sensors cover short ranges. **Sensor fusion** combines them into one estimate that's better than any single sensor, and the decisions built on that estimate must be fast and safe.

## Sensors at a glance

| Sensor | Strengths | Weaknesses |
|---|---|---|
| Camera | Classification, lanes, signs, lateral position | Range accuracy, darkness, glare, weather |
| Radar | Range, relative speed (Doppler), weather robustness | Angular resolution, classification, clutter (metal) |
| Lidar | Precise 3D geometry | Cost, weather, reflective surfaces |
| Ultrasonic | Cheap, short range | Very short range, slow |

## Fusing radar and camera

When two sensors measure the same quantity with independent errors, the best combined estimate weights each by the inverse of its variance (the core of a Kalman filter update). The example tracks a car ahead that brakes hard, with a radar (accurate range, noisy lateral position) and a camera (accurate lateral position, noisy range), fuses them, computes **time to collision** (TTC) and runs a simple AEB decision with warning and braking thresholds:

```python
import numpy as np
radar_sd = {"range": 0.3, "lat": 0.8}; cam_sd = {"range": 3.0, "lat": 0.1}
def fuse(a, sa, b, sb):
    w = sb ** 2 / (sa ** 2 + sb ** 2); return w * a + (1 - w) * b, np.sqrt(1 / (1 / sa ** 2 + 1 / sb ** 2))
def run(warn_ttc, brake_ttc, show=False):
    rng = np.random.default_rng(5); dt = 0.05
    gap, lead_v, ego_v, lat, state, log, last = 45.0, 25.0, 25.0, 0.3, "monitor", [], None   # 90 km/h, car ahead at 45 m
    for step in range(200):
        t = step * dt
        if t >= 1.0: lead_v = max(0.0, lead_v - 8.0 * dt)         # the car ahead brakes hard at t = 1 s
        gap += (lead_v - ego_v) * dt
        rng_est, _ = fuse(gap + rng.normal(0, radar_sd["range"]), radar_sd["range"], gap + rng.normal(0, cam_sd["range"]), cam_sd["range"])
        lat_est, _ = fuse(lat + rng.normal(0, radar_sd["lat"]), radar_sd["lat"], lat + rng.normal(0, cam_sd["lat"]), cam_sd["lat"])
        closing = ego_v - lead_v                                    # in a real system from radar Doppler
        ttc = rng_est / closing if closing > 0.1 else np.inf
        in_path = abs(lat_est) < 1.2
        if state != "braking" and in_path and ttc < brake_ttc: state = "braking"
        elif state == "monitor" and in_path and ttc < warn_ttc: state = "warning"
        if state == "braking": ego_v = max(0.0, ego_v - 9.0 * dt)  # full automatic braking
        if show and (step % 10 == 0 or state != last):
            log.append(f"{t:5.2f} {state:8} gap {gap:5.1f} m, fused range {rng_est:5.1f} m, TTC {ttc:6.2f} s, ego {ego_v:4.1f} m/s")
        last = state
        if ego_v == 0 or gap <= 0: break
    return gap, log
print("fused range sd", f"{fuse(0, 0.3, 0, 3.0)[1]:.2f} m (radar 0.30, camera 3.00);", "fused lateral sd", f"{fuse(0, 0.8, 0, 0.1)[1]:.2f} m (radar 0.80, camera 0.10)")
gap, log = run(warn_ttc=2.6, brake_ttc=1.6, show=True)
print("\n".join(log[3:]))
print("thresholds warn 2.6 s / brake 1.6 s:", "COLLISION" if gap <= 0 else f"stopped {gap:.1f} m behind")
for brake_ttc in (2.0, 2.4):
    gap, _ = run(warn_ttc=3.2, brake_ttc=brake_ttc)
    print(f"thresholds warn 3.2 s / brake {brake_ttc} s:", "COLLISION" if gap <= 0 else f"stopped {gap:.1f} m behind")
```

```text
fused range sd 0.30 m (radar 0.30, camera 3.00); fused lateral sd 0.10 m (radar 0.80, camera 0.10)
 1.50 monitor  gap  43.7 m, fused range  44.2 m, TTC  10.05 s, ego 25.0 m/s
 2.00 monitor  gap  40.4 m, fused range  40.5 m, TTC   4.82 s, ego 25.0 m/s
 2.50 monitor  gap  35.1 m, fused range  34.9 m, TTC   2.81 s, ego 25.0 m/s
 2.60 warning  gap  33.8 m, fused range  33.6 m, TTC   2.54 s, ego 25.0 m/s
 3.00 warning  gap  27.8 m, fused range  27.8 m, TTC   1.70 s, ego 25.0 m/s
 3.05 braking  gap  26.9 m, fused range  26.9 m, TTC   1.60 s, ego 24.6 m/s
 3.50 braking  gap  19.5 m, fused range  19.2 m, TTC   1.17 s, ego 20.5 m/s
 4.00 braking  gap  11.5 m, fused range  12.1 m, TTC   0.76 s, ego 16.0 m/s
 4.50 braking  gap   4.5 m, fused range   4.6 m, TTC   0.39 s, ego 11.5 m/s
 5.00 braking  gap  -0.3 m, fused range   0.2 m, TTC   0.03 s, ego  7.0 m/s
thresholds warn 2.6 s / brake 1.6 s: COLLISION
thresholds warn 3.2 s / brake 2.0 s: stopped 1.8 m behind
thresholds warn 3.2 s / brake 2.4 s: stopped 5.6 m behind
```

Fusion gives a range estimate as good as the radar's and a lateral estimate as good as the camera's, so the system knows both how far the car ahead is and whether it's really in the ego lane (a radar alone might brake for a car in the next lane). As the lead car brakes, the time to collision falls and the system warns, then brakes automatically. With a braking threshold of 1.6 s it still collides: TTC assumes both cars keep their current speeds, so when the car ahead is decelerating hard, the real time left is shorter than the TTC suggests. Triggering full braking earlier (2.0 or 2.4 s) avoids the crash, with a margin that grows with the threshold. Choosing thresholds is a trade-off: earlier intervention prevents more crashes but raises the risk of unnecessary braking. Real AEB uses the target's deceleration as well as its speed, and adds driver-override logic, braking-capability estimates, object classification confidence and false-activation protection, because unnecessary hard braking is itself a hazard.

## Levels of automation

SAE J3016 defines levels 0–5: **level 0–2** are driver support (the driver supervises at all times: AEB, adaptive cruise, lane centring, "hands-off" level 2 systems with driver monitoring); **level 3** conditional automation (the system drives within its ODD and the driver must take over when asked); **level 4** high automation within an ODD with no driver needed (robotaxis in defined areas); **level 5** everywhere. Responsibility, safety argumentation and regulation change sharply between level 2 and level 3.

## Common mistakes

- **Trusting one sensor** for both range and lateral position.
- **Ignoring false positives**: phantom braking erodes trust and can cause rear-end crashes.
- **Assuming independence** of sensors that fail together (camera and lidar in fog).
- **Level confusion** in marketing and in the driver's mind.
- **No driver monitoring** for level 2 systems.

## Try it

Your AEB sometimes brakes for metal manhole covers and overhead signs detected by radar. What would you change?

Possible answer: require confirmation from another sensor (camera classification or lidar) before strong braking for stationary radar targets, use radar elevation information where available, track objects over several cycles and check plausibility (static objects in the lane path with correct height), use map data for known overhead structures, and use staged reactions (warning, partial braking, full braking) with higher confidence required for full braking; then validate with scenario tests including bridges, signs and manhole covers.

## Summary

- ADAS sensors have complementary strengths; fusion weights measurements by their uncertainty.
- Time to collision and in-path estimates drive staged AEB reactions; false activations must be managed as hazards too.
- SAE J3016 levels define who drives and who supervises; level 3 and above shift responsibility to the system within its ODD.

## Key terms

- **Sensor fusion:** Combining measurements from several sensors into one estimate.
- **TTC:** Time to collision, distance divided by closing speed.
- **AEB:** Automatic emergency braking.
- **In-path estimation:** Deciding whether an object is in the ego vehicle's path.
- **Phantom braking:** Unintended braking for non-existent or irrelevant objects.
