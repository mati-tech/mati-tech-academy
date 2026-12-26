---
title: Feedback control with PID
module: 3
position: 2
minutes: 40
objectives:
  - Explain feedback control
  - Tune a PID controller
  - Handle saturation and noise
skills: [robot-motion-control]
sources:
  - title: "Åström and Murray: Feedback Systems (free online)"
    url: https://fbswiki.org/wiki/index.php/Main_Page
  - title: "Brett Beauregard: Improving the beginner's PID"
    url: https://brettbeauregard.com/blog/2011/04/improving-the-beginners-pid-introduction/
  - title: "ros2_control documentation: PID controller"
    url: https://control.ros.org/jazzy/doc/ros2_controllers/pid_controller/doc/userdoc.html
---

## Why this matters

Motors don't do exactly what they're told: loads change, batteries drain, floors are uneven. **Feedback control** continuously compares what you want (the setpoint) with what you measure and adjusts the command to reduce the difference. The **PID controller** (proportional, integral, derivative) is the most widely used feedback controller in the world: it runs in motor drivers, drones, robot arms, cruise control and thermostats. Tuning one well, and knowing its failure modes, is a basic robotics skill.

## The three terms

For error e = setpoint − measurement:

- **P**: u = K_p e. Reacts to the current error; alone it often leaves a steady offset when a constant load is present.
- **I**: + K_i ∫e dt. Accumulates past error and removes steady-state offset; too much causes overshoot and oscillation; with saturated actuators it can "wind up".
- **D**: + K_d de/dt. Reacts to the rate of change, damping overshoot; amplifies sensor noise, so it's usually filtered (and often computed on the measurement rather than the error to avoid "derivative kick" when the setpoint jumps).

## Tuning a heading controller

The example controls a robot's heading towards 90° with a motor that has inertia, a limited turning rate and a constant disturbance (a heavy load pulling one side), comparing P, PI and PID, and a PI controller without anti-windup:

```python
import numpy as np
rng = np.random.default_rng(3)
def simulate(kp, ki, kd, anti_windup=True, seconds=6.0, dt=0.01):
    th, w, integ, prev_meas = 0.0, 0.0, 0.0, 0.0
    log = []
    for k in range(int(seconds / dt)):
        meas = th + rng.normal(0, 0.3)                              # noisy heading sensor, degrees
        e = 90.0 - meas
        integ_new = integ + e * dt
        d = -(meas - prev_meas) / dt                                # derivative on measurement
        u = kp * e + ki * integ_new + kd * d
        u_sat = float(np.clip(u, -60, 60))                          # max turn command, deg/s
        if not anti_windup or u == u_sat: integ = integ_new         # anti-windup: stop integrating while saturated
        w += (u_sat - w) * dt / 0.15 - 40.0 * dt                    # motor lag (0.15 s) and a constant disturbance
        th += w * dt; prev_meas = meas; log.append(th)
    log = np.array(log); t = np.arange(len(log)) * dt
    settle = next((t[i] for i in range(len(log)) if np.all(np.abs(log[i:] - 90) < 2)), None)
    return log.max() - 90, log[-100:].mean() - 90, settle
for name, gains, aw in [("P only", (2.0, 0.0, 0.0), True), ("PI", (2.0, 1.5, 0.0), True), ("PID", (2.0, 1.5, 0.15), True),
                        ("PI, no anti-windup", (2.0, 1.5, 0.0), False)]:
    over, ss, settle = simulate(*gains, anti_windup=aw)
    print(f"{name:20} overshoot {max(over, 0):5.1f} deg  steady-state error {ss:+5.2f} deg  settles within 2 deg: {'never' if settle is None else f'{settle:.2f} s'}")
```

```text
P only               overshoot   0.0 deg  steady-state error -3.04 deg  settles within 2 deg: never
PI                   overshoot   3.7 deg  steady-state error +0.09 deg  settles within 2 deg: 3.69 s
PID                  overshoot   5.0 deg  steady-state error +0.21 deg  settles within 2 deg: 4.27 s
PI, no anti-windup   overshoot  46.2 deg  steady-state error +2.05 deg  settles within 2 deg: 5.45 s
```

With P only, the disturbance leaves a steady error of about 3° (so it never settles within 2°): the controller needs a non-zero error to produce the torque that balances the load. Adding I removes the offset. Without anti-windup, the integral keeps growing while the command is saturated during the big initial turn and then overshoots badly; stopping integration while saturated (one of several anti-windup methods) fixes it. Here the D term actually made things slightly worse: this motor responds quickly, so there's little overshoot to damp, and the derivative reacts to sensor noise. D pays off with more inertia or aggressive gains; check that each term earns its place instead of adding all three by habit.

## Tuning in practice

1. Start with P only; increase until the response is fast with slight oscillation, then back off.
2. Add I slowly to remove steady-state error; add anti-windup.
3. Add D (filtered) if overshoot or oscillation remains.
4. Test across conditions: different loads, battery levels, floor surfaces; record step responses with ros2 bag and plot them.
5. Run the loop at a fixed, fast rate; timing jitter hurts.

Methods such as Ziegler–Nichols or automated tuning give starting points; model-based controllers (LQR, model predictive control) handle multivariable and constrained problems, and Nav2's controllers (for example Regulated Pure Pursuit or MPPI) build on these ideas for path following.

## Common mistakes

- **No anti-windup** with saturating actuators.
- **Unfiltered derivative** on noisy sensors.
- **Tuning in one condition only.**
- **Variable loop timing** (dt assumed constant).
- **Sign errors** that turn negative feedback into positive feedback (the robot spins away).

## Try it

A line-following robot oscillates left and right along the line and the oscillation grows at higher speed. What do you change?

Possible answer: the proportional gain is too high for the speed (and possibly there's sensor or actuation delay). Reduce K_p, add a small derivative term to damp the oscillation, schedule gains with speed (lower gains at higher speed), check loop rate and delays, and verify the sensor isn't noisy. Retest with recorded step responses at several speeds.

## Summary

- Feedback control adjusts commands from the error between setpoint and measurement.
- P reacts to error, I removes steady-state offset, D damps changes; each has costs (offset, windup, noise).
- Tune systematically, add anti-windup and filtering, and test under varied conditions at a fixed loop rate.

## Key terms

- **Setpoint:** The desired value.
- **PID controller:** A controller combining proportional, integral and derivative terms.
- **Steady-state error:** The error remaining after the response settles.
- **Integral windup:** The integral term growing while the actuator is saturated.
- **Overshoot:** Exceeding the setpoint during the response.
