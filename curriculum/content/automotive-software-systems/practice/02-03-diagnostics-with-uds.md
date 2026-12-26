---
title: Vehicle networks and diagnostics
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. On Linux, set up a virtual CAN interface (vcan) and use python-can or can-utils to send and receive frames; write a small DBC-style decoder for three signals with scaling and byte order.
2. Compute the bus load of a message catalogue of at least 15 messages at 500 kbit/s, and show what happens if you move it to CAN FD.
3. Implement a minimal UDS server (sessions, ReadDataByIdentifier, a protected WriteDataByIdentifier, ReadDTCInformation) over ISO-TP on vcan and a tester script that exercises positive and negative responses.
4. Explain how you would protect diagnostic access in a production vehicle.

## What to hand in

A link to your code and captured traffic, and a text answer with results and your protection plan.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working CAN send, receive and decode | 4 |
| Bus load analysis | 3 |
| UDS server and tester | 6 |
| Protection plan | 2 |
