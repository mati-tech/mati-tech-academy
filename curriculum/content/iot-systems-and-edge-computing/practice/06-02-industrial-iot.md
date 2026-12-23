---
title: Industrial data integration
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Connect simulated industrial equipment to an IoT pipeline safely.

1. Run a Modbus TCP simulator (for example pymodbus's server, or a free simulator) with a register map for an energy meter or pump: at least six values of different types (float32, uint32, int16, scaled values).
2. Write a gateway that reads the registers, decodes them correctly (word order, scaling), and publishes them over MQTT with TLS; show what a word-order mistake looks like.
3. Draw the network architecture using the Purdue model: where the simulator, gateway, broker and cloud sit, and which connections are allowed (outbound only, read-only).
4. List the IEC 62443 zones and conduits for your design and three risks with mitigations.
5. Optional: read the same values via an OPC UA server and compare.

## What to hand in

A repository link, the architecture diagram and a text answer with the risk analysis.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct Modbus decoding | 5 |
| MQTT publishing with TLS | 3 |
| Purdue architecture and allowed flows | 4 |
| Zones, conduits and risks | 3 |
