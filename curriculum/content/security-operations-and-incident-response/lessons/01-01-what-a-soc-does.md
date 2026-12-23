---
title: What a SOC does
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe SOC roles, tiers and shifts
  - Explain the detect–analyse–respond loop
  - Recognise SOC metrics such as MTTD and MTTR
skills: [security-monitoring-detection]
sources:
  - title: "NIST SP 800-61 Rev. 3: Incident response recommendations"
    url: https://csrc.nist.gov/pubs/sp/800/61/r3/final
  - title: "MITRE: 11 Strategies of a World-Class Cybersecurity Operations Center"
    url: https://www.mitre.org/news-insights/publication/11-strategies-world-class-cybersecurity-operations-center
---

## Why this matters

Every organisation will be attacked; what matters is how quickly the attack is noticed and stopped. A **security operations centre (SOC)** is the team, process and tooling that watches for attacks around the clock and responds. SOC analyst is one of the most common entry points into a cybersecurity career.

## What the SOC does

The SOC runs a continuous loop:

1. **Collect** telemetry: logs from endpoints, servers, network devices, cloud and identity systems.
2. **Detect**: rules, analytics and threat intelligence turn telemetry into **alerts**.
3. **Triage and analyse**: analysts decide whether an alert is a real threat, and how serious.
4. **Respond**: contain and remove the threat, working with IT and the business.
5. **Improve**: tune detections, fix gaps, learn from incidents.

Many SOCs also do **threat hunting** (looking for attackers no alert caught), **vulnerability triage** and **threat intelligence**.

## Roles and tiers

| Role | Typical work |
|---|---|
| **Tier 1 analyst** | Monitors queues, triages alerts, follows playbooks, escalates |
| **Tier 2 analyst / incident responder** | Deeper investigation, containment, coordinates incidents |
| **Tier 3 / threat hunter / detection engineer** | Hunts, writes and tunes detections, handles advanced attacks |
| **SOC manager** | Staffing, metrics, priorities, reporting to leadership |
| **DFIR specialist** | Digital forensics and complex incident response |

Modern SOCs blur the tiers: analysts write detections and automation, and "detection engineering" is a role in its own right. SOCs can be **in-house**, **outsourced** (an MSSP or MDR provider) or **hybrid**, and many work in shifts to cover 24/7.

## The technology stack

- **SIEM** (Splunk, Microsoft Sentinel, Elastic, Wazuh, QRadar, MaxPatrol SIEM in Russia): central log search, correlation and alerting.
- **EDR/XDR** (CrowdStrike, Microsoft Defender, SentinelOne, Kaspersky EDR): endpoint telemetry and response actions such as isolating a host.
- **Network monitoring**: IDS (Suricata, Snort), Zeek, NetFlow, firewall and proxy logs.
- **SOAR**: automation and case management.
- **Threat intelligence platform**: indicators and reports about attackers.

## Metrics

| Metric | Meaning |
|---|---|
| **MTTD** (mean time to detect) | From attack start to detection |
| **MTTR** (mean time to respond/contain) | From detection to containment |
| **Alert volume and false-positive rate** | How noisy detections are |
| **Dwell time** | How long attackers stay undetected |
| **ATT&CK coverage** | Which attack techniques you can detect |

Faster detection and containment directly reduce damage: ransomware operators often move from first access to encryption within days or even hours.

## Common mistakes

- **Collecting everything, detecting nothing**: logs without good detections.
- **Alert fatigue**: thousands of low-value alerts that hide real ones.
- **No playbooks**, so every analyst handles alerts differently.
- **SOC isolated from IT**, so containment actions take days.
- **Measuring only alert counts** instead of outcomes.

## Try it

An alert fires at 03:10 for a suspicious PowerShell command on a finance laptop. Trace the SOC loop: who does what?

Possible answer: the SIEM or EDR raises the alert from endpoint telemetry; a Tier 1 analyst on night shift triages it (checks the command, user, host, recent activity) and, finding encoded PowerShell downloading a file, escalates; a Tier 2 responder isolates the laptop through EDR, investigates scope, and opens an incident; afterwards a detection engineer reviews how the attack started and improves detections.

## Summary

- A SOC collects telemetry, detects, triages, responds and improves continuously.
- Roles range from Tier 1 triage to detection engineering, hunting and DFIR, supported by SIEM, EDR, network monitoring and SOAR.
- Measure MTTD, MTTR, noise, dwell time and coverage, not just alert counts.

## Key terms

- **SOC:** Security operations centre.
- **SIEM:** Security information and event management system.
- **EDR:** Endpoint detection and response.
- **Alert:** A notification that a detection rule matched.
- **MTTD / MTTR:** Mean time to detect / respond.
- **Dwell time:** Time an attacker stays undetected.
