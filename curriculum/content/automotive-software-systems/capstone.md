---
title: "Capstone: a vehicle feature from requirements to verification"
kind: capstone
submit: [link, text]
points: 100
minutes: 3000
---

## The brief

Develop a complete vehicle software feature (for example adaptive cruise control, an electric parking brake, a battery thermal-management function, a digital key, or a child-presence alert) from requirements to verified software, at simulation level with real code, and optionally on a microcontroller board or with a CAN interface.

## Requirements

**Requirements and architecture (15 points)**

- Functional requirements with IDs, the E/E placement of the feature, interfaces (signals or services) and a message catalogue or service definition.

**Safety and security (25 points)**

- A HARA with ASILs and safety goals, a SOTIF analysis of triggering conditions where relevant, a TARA with cybersecurity goals, and the resulting safety and security mechanisms.

**Implementation (30 points)**

- Real-time code (C or C++, or generated from a model) following coding guidelines, communication (CAN, CAN FD or SOME/IP) with protection where needed, diagnostics (at least two UDS services and DTCs) and timing analysis of the tasks involved.

**Verification (20 points)**

- SIL tests traced to requirements with automated checks, fault-injection tests for safety mechanisms, coverage (including MC/DC for one safety-relevant decision) and a traceability report.

**Report and demo (10 points)**

- A 4–6 page report including an OTA update and lifecycle plan, and a video demonstration.

## What to hand in

A repository link with code, models, tests, analyses and the report, plus a video link and a short text summary.

## How it's graded

| Criterion | Points |
| --- | --- |
| Requirements and architecture | 15 |
| Safety and security | 25 |
| Implementation | 30 |
| Verification | 20 |
| Report and demo | 10 |
