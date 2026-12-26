---
title: Software in modern vehicles
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe the growth of vehicle software
  - Name the main vehicle domains
  - Explain the software-defined vehicle
skills: [automotive-software-development]
sources:
  - title: "Charette: How software is eating the car (IEEE Spectrum, 2021)"
    url: https://spectrum.ieee.org/software-eating-car
  - title: "Broy: Challenges in automotive software engineering (ICSE 2006)"
    url: https://doi.org/10.1145/1134285.1134292
  - title: "SAE J3016: Taxonomy and definitions for terms related to driving automation systems"
    url: https://www.sae.org/standards/content/j3016_202104/
---

## Why this matters

A modern car is a network of computers on wheels. Software controls the engine or electric motor, brakes and steering assistance, airbags, lights, climate, infotainment, driver assistance and charging, and increasingly it defines what the car can do after it's sold, through over-the-air updates. Vehicle software must be **safe** (people's lives depend on it), **secure** (cars are connected), **real-time** (a brake signal can't wait) and **long-lived** (vehicles stay on the road for 15 years or more). Those requirements make automotive software engineering a discipline of its own.

## The main domains

| Domain | Examples | Character |
|---|---|---|
| **Powertrain** | Engine or motor control, transmission, battery management | Hard real-time, safety-relevant |
| **Chassis** | Braking (ABS, ESC), steering, suspension | Hard real-time, highest safety integrity |
| **Body and comfort** | Lights, doors, windows, seats, climate | Many small functions, cost-sensitive |
| **Passive safety** | Airbags, seat-belt pretensioners | Millisecond reactions, safety-critical |
| **ADAS and automated driving** | Adaptive cruise, lane keeping, emergency braking, parking | High compute, sensor fusion, safety-critical |
| **Infotainment and connectivity** | Displays, navigation, apps, telematics, OTA | Consumer-grade software, security-sensitive |

Historically each function got its own **electronic control unit (ECU)**, so premium cars came to carry around a hundred ECUs from many suppliers, connected by several networks. Development, integration and updates became very complex.

## The software-defined vehicle

The industry is moving toward the **software-defined vehicle (SDV)**: fewer, more powerful central computers and zone controllers (lesson 1.2), software separated from hardware through standard platforms, continuous updates over the air, and new features delivered after sale. This changes how cars are built: carmakers write more software in-house, adopt cloud-native practices for non-safety parts, and must manage software across a vehicle's whole life (UN R156 requires a software update management system for type approval in many markets, lesson 5.3).

## Why updates matter

The example compares fixing a software defect in a fleet by a workshop recall and by an over-the-air update (illustrative numbers, but of realistic magnitudes):

```python
fleet = 250_000
workshop_cost_per_car = 120 + 0.75 * 60          # handling plus 45 minutes of labour at 60 per hour
customer_hours_lost = 2.5                          # travel and waiting per car
ota_cost_per_car = 0.40 + 1.20                    # data plus campaign management per car
reach_by_week = {"recall": [0.08, 0.20, 0.33, 0.45, 0.55, 0.62], "OTA": [0.55, 0.80, 0.90, 0.95, 0.97, 0.98]}
print(f"recall: {fleet * workshop_cost_per_car / 1e6:5.1f} million in costs, {fleet * customer_hours_lost:,.0f} customer hours")
print(f"OTA:    {fleet * ota_cost_per_car / 1e6:5.1f} million in costs, almost no customer time")
for method, reach in reach_by_week.items():
    print(f"{method:6} share of fleet fixed after weeks 1-6: " + ", ".join(f"{r:.0%}" for r in reach))
```

```text
recall:  41.2 million in costs, 625,000 customer hours
OTA:      0.4 million in costs, almost no customer time
recall share of fleet fixed after weeks 1-6: 8%, 20%, 33%, 45%, 55%, 62%
OTA    share of fleet fixed after weeks 1-6: 55%, 80%, 90%, 95%, 97%, 98%
```

OTA updates cost a small fraction of a workshop campaign and fix most of the fleet within weeks instead of months, which matters enormously for safety and security fixes. But they also mean every update must be developed, tested and deployed with the rigour of the original software, without bricking cars or opening attack paths (lesson 5.3).

## Common mistakes

- **Treating vehicle software like phone apps**: safety and real-time constraints change everything below the infotainment layer.
- **Ignoring the vehicle's lifetime**: 15+ years of security updates, spare parts and compatibility.
- **Underestimating integration**: most problems appear when ECUs from different suppliers meet.
- **Assuming connectivity**: cars must stay safe offline.
- **Mixing criticality levels** without isolation.

## Try it

Classify these functions by domain and say which you'd consider most safety-critical: automatic emergency braking, seat heating, battery cell balancing, music streaming, electronic stability control.

Possible answer: automatic emergency braking: ADAS (safety-critical, it can brake hard unexpectedly or fail to brake); seat heating: body and comfort (low criticality, though overheating needs protection); battery cell balancing: powertrain/BMS (safety-relevant: thermal runaway risk); music streaming: infotainment (not safety-critical, but security-relevant and must not distract); electronic stability control: chassis (highly safety-critical). ESC and emergency braking would typically get the highest integrity levels (lesson 4.1).

## Summary

- Vehicle software spans powertrain, chassis, body, passive safety, ADAS and infotainment, with very different requirements.
- Architectures with many ECUs are giving way to central computers and zones in the software-defined vehicle.
- OTA updates make fixes fast and cheap but demand rigorous engineering for safety and security.

## Key terms

- **ECU:** Electronic control unit, an embedded computer controlling vehicle functions.
- **Software-defined vehicle:** A vehicle whose features are largely determined and updated by software.
- **OTA update:** A software update delivered over the air.
- **Domain:** A group of related vehicle functions.
- **ADAS:** Advanced driver assistance systems.
