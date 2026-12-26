---
title: Sensor fusion with Kalman filters
module: 4
position: 2
minutes: 45
objectives:
  - Explain the predict-update cycle
  - Implement a Kalman filter
  - Tune noise parameters
skills: [robot-estimation-navigation]
sources:
  - title: "Thrun, Burgard and Fox: Probabilistic Robotics, chapter 3"
    url: https://mitpress.mit.edu/9780262201629/probabilistic-robotics/
  - title: "Roger Labbe: Kalman and Bayesian Filters in Python (free book)"
    url: https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python
  - title: "robot_localization: state estimation nodes"
    url: https://docs.ros.org/en/jazzy/p/robot_localization/
---

## Why this matters

Every sensor is wrong in its own way: odometry drifts but is smooth, GPS doesn't drift but jumps around, a beacon or lidar match is accurate but arrives slowly. **Sensor fusion** combines them into one estimate better than any single source, and says how confident it is. The **Kalman filter** is the classic tool: it runs in robot vacuums, drones, phones, cars, spacecraft (it flew on Apollo) and in ROS's `robot_localization` package.

## Predict and update

The filter keeps a **state estimate** (for example position and velocity) and its **uncertainty** (covariance P):

1. **Predict** with a motion model: x ← F x + B u; uncertainty grows: P ← F P Fᵀ + Q (Q = process noise: how much the model can be wrong).
2. **Update** when a measurement z arrives: compare it with the prediction (the **innovation** y = z − H x), compute the **Kalman gain** K = P Hᵀ (H P Hᵀ + R)⁻¹ (R = measurement noise), then x ← x + K y and P ← (I − K H) P.

The gain decides whom to trust: if the measurement is precise (small R) relative to the prediction, K is large and the estimate follows the measurement; if the measurement is noisy, the filter trusts its prediction. For nonlinear systems (a robot turning), the **extended Kalman filter** (EKF) linearises the models; the unscented KF and particle filters (lesson 5.3) are alternatives.

## Fusing odometry and a position sensor

A robot drives along a corridor. Wheel odometry gives velocity at 10 Hz with a small bias (it drifts); a position fix (for example an ultra-wideband beacon) arrives once per second with ±0.3 m noise. The example compares each source alone with a Kalman filter that estimates position and the odometry bias:

```python
import numpy as np
rng = np.random.default_rng(21)
dt, steps = 0.1, 600                                              # 60 s
true_v = 0.5 + 0.2 * np.sin(np.arange(steps) * dt / 5)
true_x = np.cumsum(true_v) * dt
odo_v = true_v * 1.03 + rng.normal(0, 0.05, steps)                # 3% scale error + noise
fix = {k: true_x[k] + rng.normal(0, 0.3) for k in range(9, steps, 10)}   # 1 Hz position fixes
dead = np.cumsum(odo_v) * dt
x = np.array([0.0, 0.0]); P = np.diag([0.1, 0.01])               # state: position, velocity error (bias)
F = np.array([[1, -dt], [0, 1]]); Q = np.diag([(0.05 * dt) ** 2, 1e-5]); H = np.array([[1.0, 0.0]]); R = np.array([[0.3 ** 2]])
est, sig = [], []
for k in range(steps):
    x = F @ x + np.array([odo_v[k] * dt, 0.0])                    # predict with odometry (minus estimated bias)
    P = F @ P @ F.T + Q
    if k in fix:                                                  # update with a position fix
        y = fix[k] - H @ x; S = H @ P @ H.T + R; K = P @ H.T @ np.linalg.inv(S)
        x = x + (K @ y).ravel(); P = (np.eye(2) - K @ H) @ P
    est.append(x[0]); sig.append(np.sqrt(P[0, 0]))
est = np.array(est); fix_err = np.array([fix[k] - true_x[k] for k in fix])
rmse = lambda e: float(np.sqrt(np.mean(np.square(e))))
print(f"odometry only:     RMSE {rmse(dead - true_x):.2f} m, final error {dead[-1] - true_x[-1]:+.2f} m")
print(f"position fixes:    RMSE {rmse(fix_err):.2f} m (and only once per second)")
print(f"Kalman filter:     RMSE {rmse(est - true_x):.2f} m, final error {est[-1] - true_x[-1]:+.2f} m, final 1-sigma {sig[-1]:.2f} m")
print(f"estimated velocity bias {x[1]:.3f} m/s (true average bias {np.mean(odo_v - true_v):.3f} m/s)")
inside = np.mean(np.abs(est - true_x) < 2 * np.array(sig))
print(f"true position within the filter's 2-sigma bound {inside:.0%} of the time")
```

```text
odometry only:     RMSE 0.53 m, final error +0.96 m
position fixes:    RMSE 0.28 m (and only once per second)
Kalman filter:     RMSE 0.13 m, final error -0.13 m, final 1-sigma 0.14 m
estimated velocity bias 0.019 m/s (true average bias 0.016 m/s)
true position within the filter's 2-sigma bound 100% of the time
```

Odometry alone drifts steadily; the fixes are unbiased but noisy and infrequent; the filter is more accurate than either, updates at 10 Hz, learned the odometry bias, and its uncertainty estimate is honest (the true position stayed inside its 2-sigma bound throughout this run). That consistency matters: planners and safety logic use the covariance to decide how careful to be.

## Tuning

- **R** comes from the sensor's measured noise (record it while stationary).
- **Q** is harder: too small and the filter is overconfident and ignores measurements (it can diverge); too large and it follows noisy measurements. Tune with recorded data against ground truth (a motion capture system or a surveyed route), checking that errors stay within the predicted bounds.
- Reject outliers using the innovation (a measurement many sigmas away is probably wrong: GPS multipath, a mismatched scan).

In ROS 2, `robot_localization` provides EKF and UKF nodes that fuse any number of odometry, IMU, GPS and pose sources, configured in YAML (which variables each sensor provides, its frame, and noise).

## Common mistakes

- **Overconfident filters** (Q too small) that ignore good measurements.
- **Wrong measurement noise** values copied from datasheets.
- **No outlier rejection.**
- **Fusing the same information twice** (for example wheel odometry and a node that already includes it), making the filter overconfident.
- **Unsynchronised timestamps** between sensors.

## Try it

A drone fuses GPS (±2 m, 5 Hz) with an IMU (100 Hz). It flies under a bridge and GPS readings jump 15 m sideways for three seconds. What should a well-designed filter do?

Possible answer: keep predicting with the IMU (uncertainty growing), and check each GPS measurement's innovation against the predicted uncertainty: a 15 m jump is many sigmas away, so reject it (Mahalanobis distance gating) instead of following it. When consistent GPS returns, accept it and shrink the uncertainty. Meanwhile, the flight controller should use the growing covariance to slow down or hold position if uncertainty exceeds safety limits.

## Summary

- Sensor fusion combines complementary sensors into a better estimate with honest uncertainty.
- The Kalman filter predicts with a motion model and updates with measurements, weighting them by the Kalman gain from process and measurement noise.
- Tune R from data and Q against ground truth, reject outliers, and use `robot_localization` for EKF/UKF fusion in ROS 2.

## Key terms

- **Sensor fusion:** Combining measurements from several sensors.
- **Kalman filter:** An optimal estimator for linear systems with Gaussian noise.
- **Covariance:** A matrix describing uncertainty of the state estimate.
- **Kalman gain:** How much a measurement corrects the prediction.
- **Innovation:** The difference between a measurement and its prediction.
- **EKF:** Extended Kalman filter, for nonlinear systems.
