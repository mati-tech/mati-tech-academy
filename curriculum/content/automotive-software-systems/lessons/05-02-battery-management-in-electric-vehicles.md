---
title: Battery management in electric vehicles
module: 5
position: 2
minutes: 45
objectives:
  - Explain BMS functions
  - Estimate state of charge
  - Protect battery cells
skills: [automotive-software-development, automotive-safety-security]
sources:
  - title: "Battery University: BU-903, How to measure state-of-charge"
    url: https://batteryuniversity.com/article/bu-903-how-to-measure-state-of-charge
  - title: "Plett: Extended Kalman filtering for battery management systems of LiPB-based HEV battery packs (Journal of Power Sources, 2004)"
    url: https://doi.org/10.1016/j.jpowsour.2004.02.031
  - title: "NHTSA: Electric-powered vehicles, electric powertrain integrity (proposed FMVSS No. 305a, aligned with GTR No. 20)"
    url: https://www.nhtsa.gov/document/nprm-electric-powered-vehicles-electric-powertrain-integrity
---

## Why this matters

An electric car's battery pack is its most expensive part and a serious hazard if mistreated: overcharging, over-discharging, overheating or internal faults can lead to **thermal runaway** and fire. The **battery management system (BMS)** measures every cell, estimates how much energy is left and how much power is available, balances cells, controls contactors and thermal management, and protects the pack. Range displays, fast-charging speed, battery lifetime and safety all depend on BMS software, much of it safety-critical (ASIL C or D for some functions).

## What a BMS does

- **Measure**: cell voltages (a pack has hundreds of cells, often grouped in series modules), pack current, temperatures, insulation resistance.
- **Estimate**: **state of charge (SOC)**, **state of health (SOH)**, available power (**state of power**), temperatures inside cells.
- **Protect**: keep each cell within voltage, current and temperature limits; open contactors on faults; detect isolation faults.
- **Balance**: equalise cells so the weakest doesn't limit the whole pack.
- **Communicate**: with the vehicle controller, charger and thermal system; log data for warranty and diagnostics.

## Estimating state of charge

SOC can't be measured directly. **Coulomb counting** integrates current, but a tiny current-sensor offset accumulates into a large error over hours. The **open-circuit voltage (OCV)** relates to SOC but is only observable at rest, and under load the voltage drops across the cell's internal resistance. Model-based estimators (such as the extended Kalman filter introduced for BMS by Plett) combine both. The example simulates a cell during a drive cycle, with a current sensor that has a small offset, and compares coulomb counting with a simple model-based correction:

```python
import numpy as np
rng = np.random.default_rng(9)
cap_As = 100.0 * 3600                                           # 100 Ah cell
def ocv(soc): return 3.0 + 1.2 * soc - 0.35 * np.exp(-12 * soc) + 0.08 * np.sin(3 * soc)   # simplified OCV curve (V)
R0 = 0.0015                                                     # internal resistance (ohm)
dt, hours = 1.0, 3.0
n = int(hours * 3600 / dt)
t = np.arange(n) * dt
current = 10 + 15 * np.sin(t / 200) ** 2 + 8 * (rng.random(n) < 0.05) - 20 * (np.sin(t / 900) > 0.95)   # discharge with regen (A)
true_soc = 0.95 - np.cumsum(current) * dt / cap_As
measured_i = current + 0.5 + rng.normal(0, 0.3, n)              # 0.5 A sensor offset plus noise
measured_v = ocv(true_soc) - R0 * current + rng.normal(0, 0.005, n)
cc = 0.95 - np.cumsum(measured_i) * dt / cap_As                 # coulomb counting
est, P, gain_log = 0.95, 1e-4, []
model = np.empty(n)
for k in range(n):                                              # simple EKF: predict by coulomb counting, correct by voltage
    est -= measured_i[k] * dt / cap_As; P += 1e-9
    H = (ocv(est + 1e-4) - ocv(est - 1e-4)) / 2e-4             # slope of the OCV curve
    S = H * P * H + 0.005 ** 2; K = P * H / S
    est += K * (measured_v[k] - (ocv(est) - 1.2 * R0 * measured_i[k])); P *= (1 - K * H)   # model's resistance 20% off
    model[k] = est
for h in (1, 2, 3):
    k = int(h * 3600 / dt) - 1
    print(f"after {h} h: true SOC {true_soc[k]:.1%}, coulomb counting {cc[k]:.1%} (error {cc[k] - true_soc[k]:+.2%}), "
          f"model-based {model[k]:.1%} (error {model[k] - true_soc[k]:+.2%})")
cells = np.array([3.64, 3.66, 3.65, 3.71, 3.64, 3.63, 3.66, 3.65])  # cell voltages in a module (V)
print(f"cell spread {(cells.max() - cells.min()) * 1000:.0f} mV; cells to bleed for balancing: {[int(i) for i in np.where(cells > cells.min() + 0.03)[0]]}")
limits = {"v_max": 4.20, "v_min": 2.80, "t_max_charge": 45, "t_max": 60}
print("charging allowed at 48 degC?", "no (above charge temperature limit)" if 48 > limits["t_max_charge"] else "yes")
```

```text
after 1 h: true SOC 80.1%, coulomb counting 79.7% (error -0.49%), model-based 80.9% (error +0.73%)
after 2 h: true SOC 64.8%, coulomb counting 63.8% (error -1.00%), model-based 64.9% (error +0.07%)
after 3 h: true SOC 47.9%, coulomb counting 46.4% (error -1.50%), model-based 48.3% (error +0.37%)
cell spread 80 mV; cells to bleed for balancing: [1, 3, 6]
charging allowed at 48 degC? no (above charge temperature limit)
```

A sensor offset of only half an ampere makes coulomb counting drift steadily, and after three hours it's off by more than a percentage point and still growing (over days without recalibration it gets much worse). The model-based estimator has small errors of its own (its resistance value is deliberately 20% off, and it needs time to settle at the start), but it doesn't drift: it keeps using the measured voltage and the cell model to pull the estimate back, so its error stays below one percentage point while the coulomb-counting error keeps growing. Real estimators use richer models (RC networks for diffusion effects, temperature and ageing dependence), and their accuracy depends on the OCV curve's slope: on flat curves (such as LFP cells in their middle range) voltage carries little SOC information, so estimates rely more on coulomb counting and periodic recalibration. The balancing check identifies the cells about 30 mV or more above the lowest one, to bleed down so all cells reach full charge together.

## Safety and lifetime

- **Protection functions** (overvoltage, undervoltage, overcurrent, overtemperature, isolation) are safety goals with high ASILs; they need independent measurement paths and safe states (open contactors, reduce power).
- **Thermal runaway detection and warning**: regulations (such as UN GTR No. 20) require warning occupants in time to leave the vehicle.
- **Charging control**: limit current at low temperatures (lithium plating) and near full charge.
- **SOH and warranty**: track capacity fade and resistance growth; ageing models inform range estimates and second-life use.

## Common mistakes

- **Pure coulomb counting** without correction.
- **Ignoring temperature** in models and limits.
- **Single measurement path** for safety-critical protection.
- **Optimistic range estimates** that erode trust.
- **Balancing only during charging** when imbalance is large.

## Try it

Drivers complain that the displayed range drops suddenly from 40 km to 15 km in cold weather. What might cause it and how would the BMS team respond?

Possible answer: in the cold, cell resistance rises and available energy and power fall; if the SOC and range estimate don't account for temperature, the display overestimates until the voltage drops under load and the estimator corrects abruptly. The team should include temperature-dependent capacity and resistance in the model, estimate available energy rather than just SOC, use battery pre-conditioning and smoothing of the displayed range, and test estimator behaviour in cold-chamber drive cycles.

## Summary

- The BMS measures cells, estimates SOC, SOH and power, balances cells and protects the pack, with safety-critical functions.
- Coulomb counting drifts with sensor offsets; model-based estimators combine current and voltage to correct it.
- Protection, thermal monitoring and charging limits keep batteries safe and extend their life.

## Key terms

- **SOC:** State of charge, the remaining charge as a fraction of capacity.
- **SOH:** State of health, the battery's condition relative to new.
- **Coulomb counting:** Integrating current to track charge.
- **Open-circuit voltage:** A cell's voltage at rest, related to SOC.
- **Thermal runaway:** A self-accelerating heating reaction in a cell.
