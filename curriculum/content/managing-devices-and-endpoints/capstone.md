---
title: "Capstone: build and run a managed device fleet"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Build endpoint management for a realistic organisation of at least 300 users (real with permission, or a detailed fictional company) and demonstrate it on a lab fleet of at least five devices: Windows VMs plus at least one other platform (macOS, Linux, iOS or Android). Use a trial or developer tenant of Intune or another UEM, or a self-hosted alternative.

## Requirements

**Design (20 points)**

- Tool choice with reasons, ownership and enrolment model per platform, inventory sources and reconciliation, policy layering and naming, ring structure for policies, apps and updates, RBAC for the console.

**Provisioning and configuration (25 points)**

- Zero-touch or automated enrolment demonstrated, a baseline plus department policies with a resolved conflict, at least one detection/remediation script, at least five apps packaged (one with a dependency and one superseding an older version), company portal with available apps.

**Security and compliance (25 points)**

- Encryption with escrowed keys, LAPS, no standing local admin, ASR or equivalent rules rolled out from audit, EDR or antivirus with tamper protection, compliance policies and conditional access (or an equivalent access control) with report-only testing and a break-glass account.

**Operations (20 points)**

- A month of update rings simulated or run with a compliance report by ring; a fleet health report; one safe automation with dry-run and limits; troubleshooting of at least two real problems using logs; documented lost-device, leaver and disposal processes following NIST SP 800-88.

**Report (10 points)**

- Service metrics, lessons learned and a 12-month roadmap.

## What to hand in

A repository link with configuration exports, scripts and documentation (no secrets), screenshots or recordings of the lab, and a report (text or PDF).

## How it's graded

| Criterion | Points |
| --- | --- |
| Design | 20 |
| Provisioning and configuration | 25 |
| Security and compliance | 25 |
| Operations | 20 |
| Report | 10 |
