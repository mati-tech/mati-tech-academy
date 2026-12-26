---
title: AUTOSAR Classic and Adaptive
module: 3
position: 1
minutes: 45
objectives:
  - Describe the AUTOSAR Classic layered architecture
  - Explain AUTOSAR Adaptive
  - Choose between them
skills: [automotive-software-development]
sources:
  - title: "AUTOSAR: Classic Platform"
    url: https://www.autosar.org/standards/classic-platform
  - title: "AUTOSAR: Adaptive Platform"
    url: https://www.autosar.org/standards/adaptive-platform
  - title: "Eclipse SDV (open-source software-defined vehicle projects)"
    url: https://sdv.eclipse.org/
---

## Why this matters

A vehicle's ECUs come from many suppliers, yet their software must fit together, run on different microcontrollers and be reusable across car models. **AUTOSAR** (AUTomotive Open System ARchitecture), a partnership of carmakers, suppliers and tool vendors founded in 2003, standardises how ECU software is structured, configured and integrated. Most ECUs in production use the **Classic Platform**; high-performance computers increasingly use the **Adaptive Platform**. Whether you write application software, configure basic software or integrate ECUs, you'll meet AUTOSAR concepts.

## Classic Platform

A layered architecture for microcontroller ECUs with static configuration:

- **Application layer**: **software components (SWCs)** with **ports** (sender-receiver for data, client-server for operations) and **runnables** (functions scheduled by the OS).
- **Runtime environment (RTE)**: generated glue code connecting SWC ports to each other and to basic software, inside the ECU or across the network; SWCs don't know where their partners run.
- **Basic software (BSW)**: services (OS, communication stack: COM, PduR, CanIf; diagnostics: DCM, DEM; memory: NvM; watchdog, crypto), the **ECU abstraction** and the **microcontroller abstraction layer (MCAL)** drivers.
- **Configuration**: everything is described in ARXML files (system description, ECU extract, BSW configuration) and tools generate code. The OS is static (tasks, priorities, alarms defined at build time), based on OSEK.

## Adaptive Platform

For high-performance computers running POSIX operating systems (often Linux or QNX):

- Applications are processes, written in C++, communicating through **ara::com** (service-oriented, typically over SOME/IP or DDS).
- **Execution management**, **state management**, **update and configuration management** (OTA), **persistency**, **diagnostics**, **identity and access management**, **crypto**.
- Dynamic deployment: services can be added or updated after production.

## Checking an architecture model

AUTOSAR tools check that the model is consistent before generating code. The example models a few SWCs and connections and runs typical checks: unconnected required ports, mismatched data types, interfaces with several senders, and a timing budget per runnable against its period:

```python
swcs = {
    "WheelSpeedSensor": {"provides": {"WheelSpeeds": "WheelSpeed_t[4]"}, "requires": {}, "runnable": ("ReadSensors", 1.0, 0.12)},
    "VehicleSpeedCalc": {"provides": {"VehicleSpeed": "uint16_kph100"}, "requires": {"WheelSpeeds": "WheelSpeed_t[4]"}, "runnable": ("CalcSpeed", 10.0, 0.30)},
    "CruiseControl": {"provides": {"TorqueRequest": "int16_Nm"}, "requires": {"VehicleSpeed": "uint16_kph100", "DriverSetSpeed": "uint16_kph100"}, "runnable": ("Control", 10.0, 0.85)},
    "Cluster": {"provides": {}, "requires": {"VehicleSpeed": "float32_kph"}, "runnable": ("Display", 50.0, 2.10)},
    "LegacySpeedCalc": {"provides": {"VehicleSpeed": "uint16_kph100"}, "requires": {}, "runnable": ("OldCalc", 10.0, 0.20)},
}
connections = [("WheelSpeedSensor", "WheelSpeeds", "VehicleSpeedCalc"), ("VehicleSpeedCalc", "VehicleSpeed", "CruiseControl"),
               ("VehicleSpeedCalc", "VehicleSpeed", "Cluster"), ("LegacySpeedCalc", "VehicleSpeed", "CruiseControl")]
findings = []
for swc, d in swcs.items():
    for port, dtype in d["requires"].items():
        senders = [(s, swcs[s]["provides"][p]) for s, p, r in connections if r == swc and p == port]
        if not senders: findings.append(f"{swc}.{port}: required port not connected")
        if len(senders) > 1: findings.append(f"{swc}.{port}: {len(senders)} senders ({', '.join(s for s, _ in senders)}): ambiguous data source")
        for s, t in senders:
            if t != dtype: findings.append(f"{swc}.{port}: type mismatch, {s} sends {t} but {swc} expects {dtype}")
    name, period_ms, wcet_ms = d["runnable"]
    if wcet_ms > 0.2 * period_ms: findings.append(f"{swc}.{name}: WCET {wcet_ms} ms uses {wcet_ms / period_ms:.0%} of its {period_ms} ms period")
utilisation = sum(d["runnable"][2] / d["runnable"][1] for d in swcs.values())
for f in findings: print("-", f)
print(f"CPU utilisation of all runnables on one core: {utilisation:.1%}")
```

```text
- CruiseControl.VehicleSpeed: 2 senders (VehicleSpeedCalc, LegacySpeedCalc): ambiguous data source
- CruiseControl.DriverSetSpeed: required port not connected
- Cluster.VehicleSpeed: type mismatch, VehicleSpeedCalc sends uint16_kph100 but Cluster expects float32_kph
CPU utilisation of all runnables on one core: 29.7%
```

The checks find a required input (the driver's set speed) that nobody provides, a leftover legacy component sending the same signal as the new one (two writers for one value is a classic integration bug), a type mismatch (the cluster expects a float in km/h, the calculation sends an integer in hundredths of km/h, which would display nonsense without a conversion). No single runnable exceeds the 20%-of-period budget, and all of them together use about 30% of one core, leaving room for basic software and growth. Catching these in the model, before code generation and integration, is much cheaper than finding them in a vehicle.

## Choosing a platform

| | Classic | Adaptive |
|---|---|---|
| Hardware | Microcontrollers | Multicore SoCs with MMU |
| Language | C | C++ |
| Configuration | Static, at build time | Dynamic deployment, updates |
| Communication | Signals (CAN, LIN, FlexRay, Ethernet) | Services (SOME/IP, DDS) |
| Typical use | Brakes, airbags, body, motor control | Central computers, ADAS, gateways, infotainment backends |
| Safety | Up to ASIL D | Up to ASIL B typically, higher with care |

Most vehicles combine both, and open-source SDV stacks (Eclipse SDV projects, Linux-based platforms) are emerging for non-safety domains.

## Common mistakes

- **Treating AUTOSAR as just code**: the configuration and model are where integration succeeds or fails.
- **Bypassing the RTE** with direct calls between components.
- **Several writers for one signal.**
- **Unit and type mismatches** between suppliers' components.
- **Adaptive for hard real-time control** it isn't designed for.

## Try it

An airbag control unit and a high-performance ADAS computer are being specified. Which AUTOSAR platform would you choose for each and why?

Possible answer: the airbag ECU uses the Classic Platform: a microcontroller with a static, certified OS, deterministic timing, C code and ASIL D processes. The ADAS computer uses the Adaptive Platform (often alongside a Classic or safety microcontroller for the most critical paths): a multicore SoC running POSIX, C++ applications with service-oriented communication, large data flows from cameras and radars, and updates over the air.

## Summary

- AUTOSAR standardises ECU software architecture so components from many suppliers integrate and are reused.
- Classic: SWCs, RTE and layered basic software with static configuration on microcontrollers.
- Adaptive: C++ applications and services on high-performance POSIX computers with dynamic deployment; vehicles combine both.

## Key terms

- **SWC:** AUTOSAR software component.
- **RTE:** Runtime environment connecting SWCs to each other and to basic software.
- **BSW:** Basic software (OS, communication, diagnostics, memory and drivers).
- **MCAL:** Microcontroller abstraction layer.
- **ara::com:** The Adaptive Platform's communication API.
