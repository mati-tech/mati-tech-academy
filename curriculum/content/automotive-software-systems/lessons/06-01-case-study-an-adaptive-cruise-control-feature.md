---
title: "Case study: an adaptive cruise control feature"
module: 6
position: 1
minutes: 45
objectives:
  - Develop a feature from requirements to tests
  - Apply safety and timing analysis
  - Measure the results
skills: [automotive-software-development, automotive-safety-security, automotive-ee-communication]
sources:
  - title: "ISO 15622:2018: Intelligent transport systems, adaptive cruise control systems"
    url: https://www.iso.org/standard/71515.html
  - title: "Rajamani: Vehicle Dynamics and Control (2nd edition), chapter on adaptive cruise control"
    url: https://doi.org/10.1007/978-1-4614-1433-9
  - title: "Euro NCAP: Assisted driving gradings"
    url: https://www.euroncap.com/en/vehicle-safety/safety-campaigns/2024-assisted-driving-tests/
---

## Why this matters

Adaptive cruise control (ACC) keeps a set speed and automatically maintains a safe time gap to the vehicle ahead, braking and accelerating as needed. It touches almost everything in this course: radar and camera fusion, CAN and Ethernet signals, real-time control on an ECU, AUTOSAR components, ISO 26262 safety goals (unintended acceleration or braking), SOTIF (cut-ins, stationary vehicles), cybersecurity, OTA updates and layered testing. This case study (a fictional supplier team, realistic engineering) follows ACC from requirements to verified behaviour.

## Requirements (excerpt)

| ID | Requirement |
|---|---|
| ACC-01 | Hold the driver's set speed (±1 km/h) when no vehicle is ahead. |
| ACC-02 | Keep a time gap of at least the selected setting (1.0 to 2.0 s) to the vehicle ahead in steady following. |
| ACC-03 | Limit deceleration to 3.5 m/s² and acceleration to 2.0 m/s²; request driver takeover if more braking is needed. |
| ACC-04 | Limit jerk for comfort (below 2.5 m/s³ except in takeover situations). |
| SG-01 (ASIL C, from HARA) | Avoid unintended acceleration above 1 m/s² for more than 200 ms. |

## Design

- **Perception**: fused radar and camera target selection (in-path, cut-in detection).
- **Controller** (an AUTOSAR SWC, 20 ms runnable): a time-gap policy computes desired distance d = d0 + h·v; a gap controller and a speed controller each propose an acceleration, and the smaller one wins; output is limited in acceleration and jerk.
- **Arbitration**: AEB (lesson 5.1) overrides ACC; driver braking cancels ACC.
- **Safety mechanisms for SG-01**: plausibility check of commanded vs measured acceleration in the powertrain ECU, independent monitoring, safe state = zero torque request plus driver warning.

## Verifying the controller in simulation

The example implements the controller and runs it in SIL against three scenarios: following a lead vehicle that slows down, a cut-in at short distance, and a lead vehicle that brakes harder than ACC may, then checks the requirements automatically:

```python
import numpy as np
dt = 0.02
def acc_step(v, gap, v_lead, a_prev, v_set=30.0, h=1.5, d0=5.0):
    a_speed = 0.4 * (v_set - v)
    a_gap = 0.25 * (gap - (d0 + h * v)) + 0.6 * (v_lead - v) if gap < 150 else np.inf
    a = min(a_speed, a_gap)
    a = float(np.clip(a, -3.5, 2.0))                           # ACC-03 limits
    a = float(np.clip(a, a_prev - 2.5 * dt, a_prev + 2.5 * dt))  # ACC-04 jerk limit
    takeover = (a_gap < -3.5)                                  # needs more braking than ACC may apply
    return a, takeover
def scenario(name, lead_profile, gap0, v0=30.0, v_lead0=30.0, steps=1500):
    v, gap, a, v_lead = v0, gap0, 0.0, v_lead0
    gaps, accs, jerks, takeovers, min_gap = [], [], [], 0, np.inf
    for k in range(steps):
        v_lead = max(0.0, v_lead + lead_profile(k * dt) * dt)
        a_new, tk = acc_step(v, gap, v_lead, a)
        jerks.append(abs(a_new - a) / dt); a = a_new; takeovers += tk
        v = max(0.0, v + a * dt); gap += (v_lead - v) * dt
        accs.append(a); min_gap = min(min_gap, gap)
        gaps.append(gap / max(v, 0.1))
    steady = np.array(gaps[-250:])                             # time gap = distance / own speed
    return {"scenario": name, "min distance m": round(min_gap, 1), "steady time gap s": round(float(steady.mean()), 2),
            "max decel": round(-min(accs), 2), "max accel": round(max(accs), 2), "max jerk": round(max(jerks), 2),
            "takeover requests (cycles)": takeovers}
results = [
    scenario("lead slows 30 -> 20 m/s", lambda t: -1.0 if 2 < t < 12 else 0.0, gap0=50.0),
    scenario("cut-in at 25 m, lead 27 m/s", lambda t: 0.0, gap0=25.0, v0=30.0, v_lead0=27.0),
    scenario("lead brakes at 6 m/s2", lambda t: -6.0 if 2 < t < 6 else 0.0, gap0=50.0),
]
for r in results: print(r)
checks = {
    "ACC-02 steady time gap >= 1.0 s (selected 1.5 s)": all(r["steady time gap s"] >= 1.0 for r in results[:2]),
    "ACC-03 decel <= 3.5 and accel <= 2.0": all(r["max decel"] <= 3.5 and r["max accel"] <= 2.0 for r in results),
    "ACC-04 jerk <= 2.5 m/s3": all(r["max jerk"] <= 2.5 + 1e-9 for r in results),
    "ACC-03 takeover requested when lead brakes harder than ACC may": results[2]["takeover requests (cycles)"] > 0,
}
for k, ok in checks.items(): print(f"{'PASS' if ok else 'FAIL'}  {k}")
```

```text
{'scenario': 'lead slows 30 -> 20 m/s', 'min distance m': 34.9, 'steady time gap s': 1.75, 'max decel': 1.0, 'max accel': 0.0, 'max jerk': 0.6, 'takeover requests (cycles)': 0}
{'scenario': 'cut-in at 25 m, lead 27 m/s', 'min distance m': 22.0, 'steady time gap s': 1.69, 'max decel': 3.5, 'max accel': 0.9, 'max jerk': 2.5, 'takeover requests (cycles)': 110}
{'scenario': 'lead brakes at 6 m/s2', 'min distance m': -0.1, 'steady time gap s': 2.32, 'max decel': 3.5, 'max accel': 0.51, 'max jerk': 2.5, 'takeover requests (cycles)': 317}
PASS  ACC-02 steady time gap >= 1.0 s (selected 1.5 s)
PASS  ACC-03 decel <= 3.5 and accel <= 2.0
PASS  ACC-04 jerk <= 2.5 m/s3
PASS  ACC-03 takeover requested when lead brakes harder than ACC may
```

In the slowing and cut-in scenarios, ACC settles at a steady time gap of about 1.7 s (the selected 1.5 s plus the 5 m standstill distance), meeting ACC-02 and the acceleration, deceleration and jerk limits. The cut-in is close enough that ACC hits its 3.5 m/s² limit and raises takeover requests for about two seconds before the gap recovers. When the lead vehicle brakes at 6 m/s², harder than ACC is ever allowed to brake, ACC stays within its limit, requests takeover for several seconds, and without the driver or AEB the distance would shrink to zero: that's exactly why ACC's authority is limited and why AEB (lesson 5.1) and driver takeover are part of the design, and why this scenario is tested together with AEB on HIL. These automated checks become regression tests that run on every change, at SIL and later on HIL rigs with real ECUs.

## From SIL to the road

- **Timing**: the 20 ms runnable's WCET measured on the target; end-to-end latency from radar object to torque request analysed (lesson 3.2).
- **Safety**: SG-01 verified with fault injection on HIL (corrupted acceleration requests must be detected within 200 ms).
- **SOTIF**: scenario catalogue extended with cut-ins at various speeds, stationary vehicles at curve exits, motorcycles, trucks with reflective rear surfaces; field data from test fleets.
- **Security**: SecOC on torque and brake requests; gateway rules prevent infotainment from sending ACC commands.
- **Results of the fictional programme**: 1,200 automated SIL scenarios per build, 180 HIL tests nightly, 40,000 km of test-fleet driving with 3 SOTIF findings fixed before release.

## Common mistakes

- **Tuning on one scenario** and breaking others.
- **No takeover strategy** for situations beyond the system's authority.
- **Requirements without automated checks.**
- **Ignoring jerk** and comfort, which drives customer acceptance.
- **Testing only on the road**, too late and too expensive.

## Try it

A test driver reports ACC braking abruptly when a car in the neighbouring lane passes slowly on a curve. What's going on and how would you address it?

Possible answer: target selection probably mistakes the neighbouring-lane car for an in-path target on the curve (lateral position predicted along a straight line instead of the road's curvature). Improve in-path prediction with the ego vehicle's yaw rate and camera lane geometry, add hysteresis and confidence thresholds for target selection, and add curve scenarios with neighbouring traffic to the SOTIF scenario catalogue; verify the fix in SIL across many curve radii and speeds before road testing.

## Summary

- ACC combines perception, a time-gap and speed controller with limits, arbitration with AEB and driver inputs, and safety mechanisms.
- Requirements become automated checks run in SIL and HIL on every change.
- Timing, safety, SOTIF and security analyses complete the feature before road validation.

## Key terms

- **Adaptive cruise control:** Cruise control that maintains a time gap to the vehicle ahead.
- **Time gap:** The time between the lead vehicle and the ego vehicle passing the same point.
- **Jerk:** The rate of change of acceleration.
- **Takeover request:** A request for the driver to take control.
- **Fault injection:** Deliberately introducing faults to test safety mechanisms.
