---
title: "Capstone: run a mini SOC through a simulated intrusion"
kind: capstone
submit: [link, text]
points: 100
minutes: 1800
---

## The brief

Build a small SOC lab, attack it with a realistic simulated intrusion, and detect, investigate and respond to it as a SOC would. Use free tools: Wazuh or Elastic as SIEM, Sysmon, a Windows domain or at least one Windows and one Linux host, Atomic Red Team or MITRE Caldera for the attack, and optionally Zeek, Velociraptor and Shuffle or TheHive. Keep everything isolated from real networks.

## Requirements

**Monitoring (20 points)**

- Logs from endpoints, identity and network flowing into the SIEM, parsed and normalised.
- A dashboard including log source health.

**Detection (25 points)**

- At least eight detections (Sigma where possible) for an attack chain covering at least five ATT&CK tactics, each tested and documented, with tuning notes.
- An ATT&CK Navigator layer showing what's covered and tested.

**Incident handling (35 points)**

- Run the simulated intrusion (initial access through to impact simulation, such as mass file renames) without looking at your detections first; record which detections fired and when.
- Triage, investigate (process trees, network evidence, timeline) and respond following a written playbook: containment, eradication, recovery steps carried out in the lab.
- At least one automated enrichment or response step with guardrails.

**Reporting (20 points)**

- An incident report with executive summary, timeline, ATT&CK mapping, impact, response actions, root cause and recommendations.
- Metrics: time to detect and contain, detection gaps, and an improvement plan.

## What to hand in

A link to a repository with configurations, rules, scripts and the Navigator layer (no secrets), and a text submission with screenshots and the incident report.

## How it's graded

| Criterion | Points |
| --- | --- |
| Monitoring | 20 |
| Detection | 25 |
| Incident handling | 35 |
| Reporting | 20 |
