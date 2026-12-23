---
title: "Capstone: build an end-to-end IoT monitoring system"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Build a working IoT system that monitors something real or realistic: a greenhouse, a classroom's air quality, a cold room, a beehive, a home's energy use, or simulated industrial equipment. Use at least 5 devices (real hardware such as ESP32 boards, or simulators where hardware isn't available, with at least one real device recommended) and run it for at least one week.

## Requirements

**Devices and connectivity (20 points)**

- Sensors chosen and calibrated with evidence; an energy budget for battery devices; a justified connectivity choice; MQTT (or CoAP/LoRaWAN) with designed topics, QoS and payloads.

**Edge and data (25 points)**

- A gateway or device-side processing with data reduction, anomaly detection with hysteresis, and durable store-and-forward tested during a real or simulated outage; time-series storage with UTC timestamps, deduplication, aggregates and retention.

**Platform, dashboard and integration (20 points)**

- A device registry and desired/reported configuration (shadow or equivalent); a dashboard with status, thresholds and data quality; at least one integration that turns an event into an action (notification, ticket or work order) with idempotency.

**Security (25 points)**

- Unique per-device credentials (certificates preferred) with mutual TLS and broker ACLs; no default passwords or open debug services; signed firmware or software updates with version checks and a rollback path; a short threat model and a vulnerability disclosure statement with a support period.

**Operations report (10 points)**

- Fleet health metrics over the week (completeness, battery, signal, resets), incidents and what you learned, and a plan for scaling to 1,000 devices.

## What to hand in

A repository link with code, configuration and documentation (no real secrets committed), a dashboard link or screenshots, and a report (text or PDF) covering design decisions, the week of operation and the scaling plan.

## How it's graded

| Criterion | Points |
| --- | --- |
| Devices and connectivity | 20 |
| Edge and data | 25 |
| Platform, dashboard and integration | 20 |
| Security | 25 |
| Operations report | 10 |
