---
title: What IoT and edge computing are
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe IoT architecture layers
  - Explain where edge computing fits
  - Recognise typical IoT use cases
skills: [iot-architecture-connectivity]
sources:
  - title: "Wikipedia: Internet of things"
    url: https://en.wikipedia.org/wiki/Internet_of_things
  - title: "Wikipedia: Edge computing"
    url: https://en.wikipedia.org/wiki/Edge_computing
  - title: "ISO/IEC 30141: IoT reference architecture"
    url: https://www.iso.org/standard/88800.html
---

## Why this matters

Billions of connected devices measure and control the physical world: water meters, cold-chain trackers, factory machines, smart buildings, agricultural sensors, wearables. Building them well means combining embedded hardware, radio, networking, cloud software, data and security. Getting one layer wrong (a battery that lasts weeks instead of years, a protocol that floods a cellular plan, a default password) can sink the whole product.

## The layers of an IoT system

```text
 ┌───────────────────────────────────────────────────────────────────────────────┐
 │ Applications: dashboards, alerts, analytics, mobile apps, ERP/CRM integration │
 ├───────────────────────────────────────────────────────────────────────────────┤
 │ Platform / cloud: device registry, ingestion (MQTT/HTTP), rules, storage,      │
 │                  device management, OTA updates                               │
 ├───────────────────────────────────────────────────────────────────────────────┤
 │ Network: Wi-Fi, Ethernet, cellular (NB-IoT, LTE-M, 4G/5G), LoRaWAN, satellite  │
 ├───────────────────────────────────────────────────────────────────────────────┤
 │ Edge: gateways and edge servers that aggregate, filter, translate, decide     │
 ├───────────────────────────────────────────────────────────────────────────────┤
 │ Devices: sensors, actuators, microcontrollers, firmware, power                │
 └───────────────────────────────────────────────────────────────────────────────┘
          Security and management cut across every layer.
```

Data flows **up** (measurements, events, status); commands and configuration flow **down** (switch a valve, change a sampling rate, update firmware).

## Edge computing

**Edge computing** runs processing close to where data is produced: on the device itself, on a gateway in the building, or on servers in a factory or a mobile operator's network, instead of sending everything to a distant cloud. Reasons:

- **Latency**: a safety shutdown can't wait for a round trip to a data centre.
- **Bandwidth and cost**: a vibration sensor sampling at 10 kHz produces far more data than you want to send over cellular.
- **Resilience**: a farm or ship must keep working when the internet connection fails.
- **Privacy and sovereignty**: process video or personal data locally and send only results.

The cloud remains best for long-term storage, fleet-wide analytics, model training and integration. Most systems are **hybrid**: decide at the edge, learn in the cloud.

## Typical use cases

| Domain | Examples | Typical constraints |
|---|---|---|
| Utilities | Smart water, gas, electricity meters | 10+ year battery life, deep indoor coverage |
| Logistics | Cold-chain temperature, asset tracking | Mobility, roaming, long battery life |
| Buildings | Occupancy, HVAC, lighting, access | Many devices, retrofitting, integration with building systems |
| Industry (IIoT) | Machine monitoring, predictive maintenance | Reliability, legacy protocols, OT security |
| Agriculture | Soil moisture, weather, irrigation | Wide areas, no power, harsh environment |
| Health and wearables | Patient monitoring, fitness | Privacy, safety, regulation |
| Smart cities | Parking, waste bins, air quality | Scale, public procurement, long lifetimes |

## Constraints that shape design

- **Power**: battery devices must sleep most of the time (lesson 1.3).
- **Cost per unit**: a few cents matter when you ship 100,000 devices.
- **Lifetime**: devices stay in the field 10–15 years; protocols, certificates and clouds change during that time.
- **Physical environment**: temperature, moisture, vibration, theft and vandalism.
- **Scale**: provisioning, updating and monitoring thousands of devices needs automation.
- **Regulation**: radio certification, data protection, security laws (the EU Cyber Resilience Act and Radio Equipment Directive, national rules).

## Common mistakes

- **Prototype thinking**: a Raspberry Pi on Wi-Fi in the lab says little about a battery device in a basement.
- **Sending all raw data to the cloud** by default.
- **Security as an afterthought** (default passwords, no update mechanism).
- **Ignoring the device lifecycle**: installation, maintenance, replacement, decommissioning.
- **Vendor lock-in** without an exit plan for a 10-year deployment.

## Try it

A company wants to monitor temperature in 300 refrigerated trucks and alert drivers within a minute if it rises above 8 °C. Sketch the layers.

Possible answer: devices: temperature probes in each trailer connected to a telematics unit (powered by the truck, with backup battery); edge: the unit checks the threshold locally and alerts the driver's display immediately even without coverage, buffering readings; network: LTE-M/NB-IoT with roaming; platform: MQTT ingestion, device registry, rules raising alerts to the dispatch team, time-series storage; applications: a dashboard per truck, compliance reports (temperature logs for food safety), integration with the transport management system; security: unique device certificates and signed firmware updates.

## Summary

- IoT systems have device, edge, network, platform and application layers, with security and management across all of them.
- Edge computing processes data near its source for latency, bandwidth, resilience and privacy; the cloud handles fleet-wide storage and analytics.
- Power, cost, lifetime, environment, scale and regulation shape every design decision.

## Key terms

- **IoT (Internet of Things):** Physical devices with sensors, actuators and connectivity.
- **Edge computing:** Processing data near where it's produced.
- **Gateway:** A device that connects local devices to wider networks and often processes data.
- **Telemetry:** Measurements sent from devices.
- **IIoT:** Industrial Internet of Things.
