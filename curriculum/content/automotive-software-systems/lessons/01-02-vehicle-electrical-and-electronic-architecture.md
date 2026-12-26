---
title: Vehicle electrical and electronic architecture
module: 1
position: 2
minutes: 40
objectives:
  - Compare distributed, domain and zonal architectures
  - Describe ECUs and their roles
  - Estimate wiring and integration trade-offs
skills: [automotive-ee-communication]
sources:
  - title: "Bandur et al.: Making the case for centralized automotive E/E architectures (IEEE Transactions on Vehicular Technology, 2021)"
    url: https://doi.org/10.1109/TVT.2021.3054934
  - title: "AUTOSAR: Adaptive Platform overview"
    url: https://www.autosar.org/standards/adaptive-platform
  - title: "IEEE 802.3cg (10BASE-T1S) overview, IEEE 802.3 Ethernet Working Group"
    url: https://www.ieee802.org/3/cg/
---

## Why this matters

The **E/E (electrical and electronic) architecture** decides where computation happens, how sensors and actuators connect, how power is distributed and how software can be updated. It determines cost (the wiring harness is one of a car's heaviest and most expensive components), weight, reliability, how quickly features can be added, and whether a vehicle can be updated over the air for years. Every automotive software engineer works within an architecture, so understanding the options and trade-offs is essential.

## From distributed to zonal

- **Distributed**: one ECU per function (window ECU, seat ECU, engine ECU), each wired to its own sensors and actuators and connected by CAN and LIN buses. Simple per function, but ECU counts and wiring grow with every feature.
- **Domain-centralised**: powerful **domain controllers** for powertrain, chassis, body, ADAS and infotainment, connected by a backbone (often Ethernet) through a **central gateway**.
- **Zonal**: **zone controllers** placed in physical areas of the car (front left, rear right) connect nearby sensors and actuators regardless of function; a few **central computers** run the software for all functions; zones and computers connect over automotive Ethernet. Fewer ECUs, shorter wires, software separated from physical location.

## ECUs and their insides

An ECU has a microcontroller (or a system-on-chip for high-performance computers), memory, power supply, transceivers for networks (CAN, LIN, FlexRay, Ethernet), drivers for actuators and inputs from sensors. Safety-critical ECUs use lockstep CPU cores and watchdogs; high-performance computers combine CPUs, GPUs and neural accelerators with a hypervisor separating safety-critical and non-critical software.

## Wiring in numbers

The example places 24 sensors and actuators in a simplified car layout (positions in metres) and estimates the cable length needed when each connects to its function's domain ECU versus to the nearest of four zone controllers (zones then connect to the central computer over a short Ethernet backbone):

```python
import math, random
rng = random.Random(2)
domains = {"body": (1.2, 0.4), "chassis": (0.6, -0.3), "powertrain": (0.4, 0.3), "adas": (2.0, 0.0), "infotainment": (1.8, 0.2)}   # domain ECU positions
zones = {"front left": (0.6, 0.6), "front right": (0.6, -0.6), "rear left": (3.4, 0.6), "rear right": (3.4, -0.6)}
central = (2.0, 0.0)
devices = []
for i in range(24):
    domain = rng.choice(list(domains))
    pos = (round(rng.uniform(0, 4.5), 1), round(rng.uniform(-0.9, 0.9), 1))       # car is 4.5 m long, 1.8 m wide
    devices.append((f"device{i:02d}", domain, pos))
def manhattan(a, b): return abs(a[0] - b[0]) + abs(a[1] - b[1])                    # cables follow the body, not straight lines
domain_wiring = sum(manhattan(p, domains[d]) for _, d, p in devices) + sum(manhattan(v, (1.6, 0.0)) for v in domains.values())  # plus links to a gateway
zonal_wiring = sum(min(manhattan(p, z) for z in zones.values()) for _, _, p in devices) + sum(manhattan(z, central) for z in zones.values())
print(f"domain architecture: {domain_wiring:5.1f} m of cable, {len(domains)} domain ECUs plus gateway")
print(f"zonal architecture:  {zonal_wiring:5.1f} m of cable, {len(zones)} zone controllers plus 1 central computer")
print(f"cable saved: {1 - zonal_wiring / domain_wiring:.0%}")
```

```text
domain architecture:  54.2 m of cable, 5 domain ECUs plus gateway
zonal architecture:   27.4 m of cable, 4 zone controllers plus 1 central computer
cable saved: 49%
```

Connecting devices to the nearest zone rather than to a function's ECU somewhere else in the car shortens the cabling substantially even in this small example; real harnesses with hundreds of devices and several kilometres of wire save weight, cost and assembly time. The trade-off moves to software: functions now run on central computers far from their sensors, so communication latency, timing guarantees and isolation between functions of different safety levels become central design questions.

## Gateways and networks

The **central gateway** routes messages between networks and enforces security (filtering, firewalling diagnostic access). Typical networks: **CAN/CAN FD** for control (lesson 2.1), **LIN** for cheap low-speed devices (switches, motors), **FlexRay** for deterministic chassis communication in some cars, **automotive Ethernet** for backbones, cameras and high-bandwidth data (lesson 2.2), with **10BASE-T1S** multidrop Ethernet emerging for zone-level devices.

## Common mistakes

- **Choosing an architecture by fashion** without analysing wiring, latency and safety.
- **Ignoring power distribution**, which zones also take over (smart fuses, power management).
- **Mixed-criticality software on shared hardware** without proper isolation.
- **Gateways as afterthoughts** in security design.
- **Underestimating migration**: carmakers move gradually, mixing architectures for years.

## Try it

A carmaker wants to add heated rear seats as a feature customers can buy later through an app. Explain how this is easier with a zonal architecture and what must still be in the car from the factory.

Possible answer: in a zonal architecture the rear zone controllers already connect the seat heaters and temperature sensors, and the control software runs on the central computer, so the feature can be activated or added by a software update and licence check; the hardware (heating elements, sensors, wiring to the zone, power capacity) must be fitted at the factory. With a distributed architecture, a dedicated seat ECU and its wiring would be needed, so later activation is only possible if those were installed too.

## Summary

- E/E architectures evolve from distributed ECUs to domain controllers to zonal designs with central computers.
- Zonal designs shorten wiring and separate software from physical location, but raise latency, timing and isolation questions.
- Gateways connect CAN, LIN, FlexRay and Ethernet networks and enforce security.

## Key terms

- **E/E architecture:** The organisation of a vehicle's electrical and electronic systems.
- **Domain controller:** An ECU hosting the functions of one domain.
- **Zone controller:** An ECU connecting devices in a physical area of the vehicle.
- **Central gateway:** The ECU routing and filtering traffic between vehicle networks.
- **Wiring harness:** The bundle of cables connecting a vehicle's electrical components.
