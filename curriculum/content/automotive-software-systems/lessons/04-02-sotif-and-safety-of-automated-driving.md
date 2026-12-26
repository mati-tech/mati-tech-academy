---
title: SOTIF and safety of automated driving
module: 4
position: 2
minutes: 45
objectives:
  - Explain SOTIF (ISO 21448)
  - Identify triggering conditions
  - Plan scenario-based validation
skills: [automotive-safety-security]
sources:
  - title: "ISO 21448:2022: Road vehicles, safety of the intended functionality"
    url: https://www.iso.org/standard/77490.html
  - title: "Kalra and Paddock: Driving to safety (RAND, 2016)"
    url: https://www.rand.org/pubs/research_reports/RR1478.html
  - title: "ASAM OpenSCENARIO"
    url: https://www.asam.net/standards/detail/openscenario-xml/
---

## Why this matters

ISO 26262 handles failures: a broken sensor, a software bug, a hardware fault. But a perfectly working camera can still miss a pedestrian in low sun, and a correctly implemented algorithm can still misread a faded lane marking. For driver assistance and automated driving, many risks come from **performance limitations** of sensors and algorithms, and from **foreseeable misuse** by drivers. **SOTIF** (Safety Of The Intended Functionality, ISO 21448) addresses exactly these, and it changes how such systems are validated: you can't test every situation, so you must find the dangerous ones systematically.

## The SOTIF idea

Scenarios fall into four areas: **known safe**, **known unsafe**, **unknown unsafe** and **unknown safe**. SOTIF activities aim to shrink the unsafe areas:

1. Specify the function and its **operational design domain (ODD)**: roads, speeds, weather, lighting where it's meant to work.
2. Identify **triggering conditions** that, combined with a limitation, lead to hazardous behaviour (glare, heavy rain, unusual objects, reflective trucks, faded markings) and **reasonably foreseeable misuse** (drivers relying on lane assist with hands off).
3. Improve the function or restrict the ODD, add driver warnings and monitoring.
4. Validate with **scenario-based testing**: simulation, proving ground and road, to show residual risk is acceptable and to discover unknown unsafe scenarios.

## Triggering conditions and validation in numbers

The example models a camera-based emergency braking function whose detection probability depends on conditions, estimates the miss rate per condition with Monte Carlo sampling of scenarios, and then computes how much driving would be needed to demonstrate a low failure rate statistically:

```python
import numpy as np
rng = np.random.default_rng(13)
conditions = {"day, dry": (0.62, 0.995), "night, lit street": (0.18, 0.97), "rain": (0.12, 0.95), "low sun glare": (0.05, 0.80),
              "night, unlit rural road": (0.03, 0.85)}          # share of driving, detection probability for a crossing pedestrian
n = 200_000
names = list(conditions); shares = np.array([conditions[c][0] for c in names])
sampled = rng.choice(len(names), size=n, p=shares / shares.sum())
detected = rng.random(n) < np.array([conditions[c][1] for c in names])[sampled]
print(f"overall detection rate over {n:,} sampled pedestrian scenarios: {detected.mean():.2%}")
for i, c in enumerate(names):
    m = sampled == i
    share_of_misses = (~detected & m).sum() / (~detected).sum()
    print(f"  {c:26} share of driving {m.mean():5.1%}, miss rate {1 - detected[m].mean():5.1%}, share of all misses {share_of_misses:5.1%}")
for rate in (1e-7, 1e-8, 1e-9):                                   # target: fewer than this many critical failures per km
    km = 3 / rate                                                  # rule of three: zero failures in 3/rate km gives 95% confidence
    print(f"to show a failure rate below {rate:.0e} per km with 95% confidence and zero failures: {km:,.0f} km of driving")
```

```text
overall detection rate over 200,000 sampled pedestrian scenarios: 97.09%
  day, dry                   share of driving 62.1%, miss rate  0.5%, share of all misses 11.3%
  night, lit street          share of driving 17.8%, miss rate  3.1%, share of all misses 19.0%
  rain                       share of driving 12.0%, miss rate  5.0%, share of all misses 20.7%
  low sun glare              share of driving  5.0%, miss rate 19.6%, share of all misses 33.9%
  night, unlit rural road    share of driving  3.0%, miss rate 14.7%, share of all misses 15.3%
to show a failure rate below 1e-07 per km with 95% confidence and zero failures: 30,000,000 km of driving
to show a failure rate below 1e-08 per km with 95% confidence and zero failures: 300,000,000 km of driving
to show a failure rate below 1e-09 per km with 95% confidence and zero failures: 3,000,000,000 km of driving
```

Overall detection looks excellent, but low sun and unlit rural roads, only a small share of driving, cause a disproportionate share of misses: these are triggering conditions to address (better sensors such as radar fusion, an ODD restriction, or a driver warning). The second calculation shows why real-world driving alone can't prove safety for rare failures: demonstrating very low failure rates needs tens of millions to billions of kilometres (Kalra and Paddock made the same point in 2016). Validation therefore combines simulation of many variations of critical scenarios, targeted testing of triggering conditions, and field monitoring.

## Scenario-based testing

- Describe scenarios in standard formats (**ASAM OpenSCENARIO** for dynamic content, **OpenDRIVE** for roads) so they run in different simulators.
- Use **logical scenarios** with parameter ranges (speeds, distances, lighting) and sample or search them for failures (falsification).
- Combine with real-world data: scenario databases from fleet recordings and accident studies.
- Define **acceptance criteria** (for example compared with human driver performance in the ODD).
- SAE J3016 defines **levels of automation** 0–5; level 2 systems (driver supervises) and level 3+ (system drives in its ODD) have very different validation and responsibility.

## Common mistakes

- **Treating good average performance as safety.**
- **ODD described vaguely**, so nobody knows where the function should work.
- **Ignoring misuse** by over-trusting drivers.
- **Only testing scenarios engineers thought of.**
- **Relying on road kilometres** as the main evidence.

## Try it

Your lane-keeping assistant performs well in tests but sometimes follows tar seams on the road instead of lane markings. How do you handle this under SOTIF?

Possible answer: record it as a triggering condition (dark tar seams or repair lines resembling markings, especially in low sun or wet roads) causing a perception limitation; analyse its risk (unintended lane departure, controllability by an attentive driver); improve the function (classifier training with such cases, plausibility with map data and road edges), add driver monitoring and clear warnings, possibly restrict the ODD; then add scenarios with seams and repair markings to the simulation and test-track catalogue and monitor field data for recurrences.

## Summary

- SOTIF addresses hazards from performance limitations and foreseeable misuse when nothing is broken.
- Define the ODD, find triggering conditions, improve or restrict the function and validate residual risk.
- Scenario-based testing in simulation and on tracks, with statistical reasoning, complements road testing that can't prove rare failure rates alone.

## Key terms

- **SOTIF:** Safety of the intended functionality (ISO 21448).
- **ODD:** Operational design domain, the conditions a function is designed for.
- **Triggering condition:** A situation that activates a performance limitation into hazardous behaviour.
- **Scenario-based testing:** Validating functions on described traffic scenarios.
- **SAE levels:** The J3016 levels of driving automation.
