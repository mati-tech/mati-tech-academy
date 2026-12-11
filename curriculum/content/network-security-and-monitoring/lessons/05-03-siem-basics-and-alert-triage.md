---
title: SIEM basics and alert triage
module: 5
position: 3
minutes: 25
objectives:
  - Explain what a SIEM does and name common SIEM tools
  - Describe correlation rules and use cases
  - Triage an alert step by step to a documented decision
  - Reduce alert fatigue
skills: [security-monitoring]
sources:
  - title: "MITRE ATT&CK"
    url: https://attack.mitre.org/
  - title: "Wazuh documentation"
    url: https://documentation.wazuh.com/current/index.html
  - title: "Elastic Security documentation"
    url: https://www.elastic.co/docs/solutions/security
---

## Why this matters

A company of 200 people can produce millions of log lines and thousands of IDS events a day. No one can read them. A **SIEM** (Security Information and Event Management) collects them in one place, turns them into a small number of meaningful alerts, and gives analysts the tools to investigate. Working through those alerts, **triage**, is the daily job of a SOC (security operations centre) analyst.

## What a SIEM does

1. **Collects** logs from hosts, firewalls, VPNs, DNS, IDS, cloud services and applications.
2. **Normalises** them into common fields (source IP, user, action, outcome), so a "failed login" from Windows and from a VPN can be compared.
3. **Enriches** events: asset owner and importance, user department, geolocation, threat intelligence ("this IP is a known scanner").
4. **Correlates** events with rules and raises **alerts**.
5. **Stores and searches** history for investigations, and builds dashboards and reports.

Examples: Splunk, Microsoft Sentinel, Elastic Security, IBM QRadar, Google Security Operations; open-source options include Wazuh, Security Onion and Graylog. The concepts are the same everywhere.

## Correlation rules and use cases

A **use case** is a threat you want to detect, written down with the data it needs and the response. Examples:

| Use case | Rule idea | Data needed |
| --- | --- | --- |
| Password guessing | More than 20 failed logins for one account or from one IP within 10 minutes | Windows 4625, SSH, VPN logs |
| Guessed password | Successful login after many failures from the same source | Same |
| Impossible travel | Same user logs in from two countries an hour apart | VPN, cloud login logs with geolocation |
| New admin | Account added to an admin group outside a change window | Windows 4732, directory logs |
| Data exfiltration | Host uploads more than 5 GB to a new external destination | Flow or firewall logs |
| Known-bad contact | Any connection or DNS lookup to a threat-intelligence indicator | DNS, proxy, firewall logs |

Map use cases to **MITRE ATT&CK** techniques to see which attacker behaviours you can and can't detect.

## Triage, step by step

When an alert arrives:

1. **Understand the alert:** which rule fired, what does it mean, what data triggered it?
2. **Gather context:** which host and user? How important is the asset? Is the source internal or external, known or new? Has this fired before?
3. **Look around:** other events from the same host, user or IP before and after (logins, DNS lookups, processes, connections).
4. **Decide:**
   - **True positive:** real malicious or policy-violating activity → escalate and start incident response (lesson 6.1).
   - **Benign true positive:** the rule worked, but the activity is authorised (an admin's planned test) → document, consider tuning.
   - **False positive:** the rule matched something it shouldn't → document and tune the rule.
5. **Document:** what you checked, what you found, the decision and why. Another analyst should be able to follow it.

Severity depends on impact and likelihood: a failed login burst against a test VM is low; a successful admin login from an unknown country on the domain controller is critical.

## Alert fatigue

When most alerts are noise, analysts start ignoring them, and the real one gets missed. Fight it by:

- **tuning** rules after every false positive;
- **enriching** alerts so the context is already there;
- **prioritising** by asset importance;
- **automating** repetitive enrichment and simple responses (SOAR tools), with a human deciding on serious actions;
- **measuring:** number of alerts, false-positive rate, time to triage.

## Common mistakes

- **Collecting everything, detecting nothing:** a SIEM without use cases is an expensive log archive.
- **Closing alerts without notes.**
- **Tuning by disabling** a noisy rule instead of fixing it.
- **Not knowing the assets:** without an inventory, you can't judge importance.

## Try it

Triage this alert: "Successful VPN login for user `a.karimova` from 203.0.113.77 (country: one where the company has no staff) at 02:14, after 6 failures in 3 minutes." What do you check, and what are the possible decisions?

Possible answer: check whether the user is travelling or uses a VPN service (ask her manager or the user through a known channel, not by replying to the login), whether MFA was used, what the session did (accessed systems, data transferred), and whether other accounts saw failures from that IP. If unexplained, treat it as a true positive: disable the session and account or reset credentials, and escalate to incident response. If she's travelling and MFA succeeded, it may be benign; document and consider adding travel information to the process.

## Summary

- A SIEM collects, normalises, enriches, correlates and stores security data.
- Use cases define what to detect, with which data and what response; map them to ATT&CK.
- Triage: understand, gather context, look around, decide (true positive, benign, false positive), document.
- Tune, enrich, prioritise and automate to avoid alert fatigue.

## Key terms

- **SIEM:** A system that centralises security events and detects threats from them.
- **SOC:** Security operations centre, the team that monitors and responds.
- **Correlation rule:** Logic that combines events into an alert.
- **Triage:** Assessing alerts to decide what they mean and what to do.
- **SOAR:** Security orchestration, automation and response tools.
- **Alert fatigue:** Missing real alerts because of too many false ones.
