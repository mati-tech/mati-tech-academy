---
title: MQTT telemetry and commands
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Run an MQTT broker (Mosquitto locally or in Docker) and simulate a small system.

1. Configure Mosquitto with authentication (no anonymous access), TLS, and an ACL so each simulated device can publish only to its own topics.
2. Write a device simulator (Python with paho-mqtt, or any language) for three devices that publish telemetry every few seconds, a retained `status` topic with a Last Will of `offline`, and subscribe to a `cmd/set_interval` topic.
3. Write a consumer that subscribes with wildcards, prints telemetry and sends a command that changes one device's interval.
4. Show what happens when you kill one device process (Last Will), and when a new subscriber connects (retained status).
5. Encode the telemetry both as JSON and in a compact binary format; compare sizes.

## What to hand in

A repository link with configuration and code, plus a text answer with outputs from steps 4 and 5.

## How it's graded

| Criterion | Points |
| --- | --- |
| Secure broker configuration with ACLs | 4 |
| Working simulator and consumer | 4 |
| Last Will and retained messages demonstrated | 4 |
| Payload comparison | 3 |
