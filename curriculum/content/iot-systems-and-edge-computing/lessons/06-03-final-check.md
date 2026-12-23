---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Design an end-to-end IoT system
  - Show the course outcomes in a final quiz
skills: [iot-architecture-connectivity, edge-data-processing, iot-security-operations]
sources:
  - title: "ETSI EN 303 645: Cyber Security for Consumer IoT"
    url: https://www.etsi.org/technologies/consumer-iot-security
  - title: "OASIS: MQTT Version 5.0"
    url: https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html
---

## You've reached the end

You can now design and run IoT systems from sensor to business action: choose sensors and calibrate them; budget energy for years of battery life; pick short-range, LPWAN or cellular connectivity and respect airtime limits; design MQTT topics, QoS and compact payloads; split work between device, gateway and cloud with offline store-and-forward; reduce data and detect anomalies at the edge; deploy small quantised ML models; use platforms with registries, shadows and provisioning; store and clean time series and build dashboards around decisions; model assets as digital twins and integrate with business systems; secure devices with unique certificates, mutual TLS, secure boot and signed staged updates; operate fleets with health metrics; and connect industrial systems safely. The final quiz checks the ideas; the capstone asks you to build a working system.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain IoT and edge layers, choose and calibrate sensors, calculate energy budgets |
| 2. Connectivity | Compare BLE, Thread, Wi-Fi, LoRaWAN, NB-IoT and LTE-M; design MQTT topics, QoS and payloads |
| 3. Edge computing | Place work at the edge or in the cloud, buffer offline, reduce data, detect anomalies, run TinyML |
| 4. Platforms and data | Use registries, shadows and provisioning; store and resample time series; build twins and integrations |
| 5. Security | Apply ETSI EN 303 645 and laws, issue device certificates, use mTLS, sign and stage firmware updates |
| 6. Operations | Deploy and monitor fleets, connect OT systems safely with the Purdue model and IEC 62443 |

## Design an end-to-end system

Before the quiz, sketch a cold-chain monitoring system for a food distributor with 40 warehouses and 300 trucks:

- **Devices**: calibrated temperature sensors (±0.3 °C) with door sensors; battery life target 5 years in warehouses (BLE or LoRaWAN to gateways), truck units on LTE-M with GNSS.
- **Edge**: warehouse gateways and truck units sample every minute, send 15-minute min/mean/max plus immediate excursion events; local alarms (siren, driver app) work offline; durable store-and-forward for 7 days.
- **Messaging**: MQTT over TLS with per-device certificates; topics `coldchain/{site}/{device}/telemetry|status|cmd/...`; retained status with Last Will; compact binary payloads on LPWAN.
- **Platform and data**: device registry with locations and assets, shadows for thresholds and intervals, TimescaleDB with 90-day raw retention and 2-year aggregates.
- **Integration**: excursion events to dispatch and the customer portal, shipment temperature reports to ERP, sensor faults to the CMMS; idempotent consumers.
- **Security**: no default passwords, secure elements, signed firmware with A/B slots and staged rollouts, vulnerability disclosure policy and a stated support period, personal data (driver locations) handled under 152-FZ/GDPR.
- **Operations**: pilot in 2 warehouses and 10 trucks; fleet health dashboard (offline, battery, signal, resets, firmware); calibration checks yearly.

## Where to go next

- **Courses here:** Embedded Systems Programming, Cloud Architecture and Design, Monitoring and Observability, Network Security and Monitoring, Deep Learning; coming later: Firmware Development, Computer Vision, Security Architecture, Robotics Fundamentals with ROS 2.
- **Certifications and programmes:** AWS Certified IoT topics within AWS specialty tracks, Microsoft Azure IoT Developer learning paths, ISA/IEC 62443 Cybersecurity Fundamentals Specialist, Edge Impulse and TinyML courses.
- **Practice:** build a home or classroom system with an ESP32, Mosquitto, TimescaleDB and Grafana, then add certificates and signed OTA updates.

## Key terms

- **Edge computing:** Processing data near where it's produced.
- **LPWAN:** Low-power wide-area network.
- **MQTT:** Publish/subscribe IoT messaging protocol.
- **Device shadow:** Desired and reported device state.
- **Secure boot:** Verifying firmware before running it.
