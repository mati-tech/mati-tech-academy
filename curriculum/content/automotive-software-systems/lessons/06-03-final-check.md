---
title: Final check
module: 6
position: 3
minutes: 40
objectives:
  - Review the main ideas of the whole course
  - Plan an automotive software project
  - Show the course outcomes in a final quiz
skills: [automotive-ee-communication, automotive-safety-security, automotive-software-development]
sources:
  - title: "ISO 26262-1:2018: Road vehicles, functional safety"
    url: https://www.iso.org/standard/68383.html
  - title: "AUTOSAR standards"
    url: https://www.autosar.org/standards
  - title: "ISO/SAE 21434:2021: Road vehicles, cybersecurity engineering"
    url: https://www.iso.org/standard/70918.html
---

## Why this matters

You've followed vehicle software from microcontroller control loops to the software-defined vehicle: domains and E/E architectures, real-time embedded code, CAN, automotive Ethernet and UDS, AUTOSAR, scheduling and model-based development, ISO 26262, SOTIF and cybersecurity, ADAS fusion, battery management, OTA updates, a complete ACC feature and the test levels that verify it all. This lesson ties them into a project plan and ends with the final quiz.

## The course in one page

| Module | Key ideas |
|---|---|
| 1. Foundations | Vehicle domains and the SDV; distributed, domain and zonal E/E architectures; real-time control, fixed point, saturation and anti-windup |
| 2. Communication | CAN frames, arbitration, signals and bus load; automotive Ethernet, SOME/IP and TSN; UDS services, NRCs, ISO-TP and secure access |
| 3. Platforms | AUTOSAR Classic and Adaptive; rate-monotonic scheduling and response-time analysis; model-based development and back-to-back testing |
| 4. Safety and security | HARA, ASILs, safety goals and hardware metrics; SOTIF triggering conditions and scenario validation; TARA, SecOC and UN R155 |
| 5. Vehicle systems | Sensor fusion and AEB; BMS state estimation and protection; signed A/B OTA updates, anti-rollback and UN R156 |
| 6. Practice | ACC from requirements to automated checks; MIL, SIL, PIL, HIL, traceability and MC/DC |

## Worked example: a project plan

**Situation:** a supplier must develop a "rear seat occupant alert" (warn the driver if a child or pet may have been left in the back seat) for a new vehicle platform with a zonal architecture.

1. **Requirements**: detect probable rear occupancy (door opening history, rear seat sensors or a radar sensor), alert at the end of a trip on the cluster and by horn or app if the car is locked with an occupant detected; regulatory and Euro NCAP child-presence-detection criteria.
2. **Architecture**: sensors on the rear zone controller; the function as a service on the central computer; alerts via cluster, body controller (horn, lights) and telematics (app).
3. **Communication**: zone-to-computer Ethernet with SOME/IP events; CAN FD to the body controller; SecOC on the horn/lights command path.
4. **Safety and SOTIF**: HARA (missed alert can be life-threatening; false alerts are a nuisance); triggering conditions (sleeping child under a blanket, heat, rear-facing seats); scenario tests.
5. **Security and privacy**: TARA for the app path; radar data processed on the vehicle; no images stored.
6. **Verification**: SIL with sensor models, HIL with residual bus simulation and fault injection, vehicle tests with dummies and real children's seats; traceability to requirements and NCAP protocols.
7. **Lifecycle**: OTA-updatable detection algorithm under the SUMS; field monitoring of alert rates.

## Common mistakes

- **Starting with code** before HARA, TARA and timing budgets.
- **Ignoring the network and other ECUs** until integration.
- **Treating OTA as optional** in a long-lived platform.
- **Testing only in vehicles.**
- **Mixing criticality levels** without isolation.

## Try it

In six lines, plan the software for an electric vehicle's charging-port controller (lock, unlock, communicate with the charger, control the charging flap and lights).

Possible answer: (1) requirements: lock during charging, unlock on request or fault, communicate with the charger (IEC 61851 / ISO 15118), report status, light ring; (2) architecture: a Classic AUTOSAR ECU or zone controller function with SWCs for lock control, charging communication and lighting, interfacing the BMS over CAN FD; (3) safety: HARA for unlocking under load (arcing) and failure to lock, ASILs and mechanisms such as current-dependent lock interlock; (4) security: TARA for the charger interface (ISO 15118 Plug & Charge certificates), gateway filtering; (5) timing: lock actuator control loop and charger communication deadlines analysed; (6) testing: SIL, HIL with charger emulators and fault injection, interoperability tests with real chargers, OTA path for protocol updates.

## Where to go next

- Courses here: Embedded Systems Programming, C Programming, C++ Programming, IoT Systems and Edge Computing, Robotics Fundamentals with ROS 2.
- Practice: use Linux SocketCAN with virtual CAN (vcan) and python-can, decode a public DBC file, run an open-source AUTOSAR-like stack or Eclipse SDV projects, build a small HIL-style test with a microcontroller board.
- Reading: ISO 26262 and ISO/SAE 21434 overviews, AUTOSAR specifications, *Automotive Embedded Systems Handbook*, Euro NCAP protocols.

## Summary

- Vehicle software spans real-time control, networks, platforms and services, under strict safety, security and lifetime requirements.
- AUTOSAR, timing analysis, model-based development and layered testing make large, multi-supplier software dependable.
- ISO 26262, SOTIF, ISO/SAE 21434 and UN R155/R156 frame how features are developed, secured, updated and approved.

## Key terms

- **Safety case:** The structured argument and evidence that a system is acceptably safe.
- **Zone controller:** An ECU connecting devices in one area of a vehicle.
- **Residual risk:** The risk remaining after safety measures.
- **Type approval:** Regulatory approval of a vehicle type before sale.
- **Lifecycle management:** Maintaining software, security and safety over a vehicle's life.
